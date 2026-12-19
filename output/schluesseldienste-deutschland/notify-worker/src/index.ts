// Schlanker Benachrichtigungs-Worker für das Verzeichnis.
//
// Zwei Wege:
//   1) Interner Pfad (Service-Binding MAILER von Pages, Host "mailer.internal"): die Pages-Functions
//      functions/api/claim.ts und stripe.ts bauen die fertige MIME-Nachricht und rufen den Worker
//      mit {from, to, raw} auf. Unverändert, ohne Secret (nur über das Binding erreichbar).
//   2) Öffentliche Worker-Route /_freigabe-notify (auf der eigenen Domain): der Server
//      (scripts/freigabe_worker.py) meldet Betriebsfehler. Geschützt durch das Shared-Secret
//      NOTIFY_SHARED_SECRET (Header x-notify-secret). Body {betreff, text}; Absender NOTIFY_FROM,
//      Empfänger NOTIFY_TO (beides Worker-Konfig).
//
// Nur dieser eine Routen-Pfad erreicht den Worker öffentlich, und er verlangt das Secret; alles
// andere auf der Domain bleibt bei Cloudflare Pages. Es gibt also keinen offenen Sende-Endpunkt.
// send_email stellt ohnehin nur an im Konto verifizierte Zieladressen zu.
//
// Voraussetzungen im Cloudflare-Konto des Verzeichnisses:
//   1. Email Routing auf die-besten-schluesseldienste.de aktiv.
//   2. Daniels gewöhnliche Adresse als Destination verifiziert.
//   3. Pages: Service binding "MAILER" auf diesen Worker; Pages-Variable NOTIFY_TO.
//   4. Dieser Worker: Secret NOTIFY_SHARED_SECRET (für /notify) und Secret NOTIFY_TO
//      (Empfänger für /notify, Daniels verifizierte Adresse — NICHT im Repo). NOTIFY_FROM als vars.

import { EmailMessage } from "cloudflare:email";
import PostalMime from "postal-mime";

// Minimal-Typen, damit kein @cloudflare/workers-types nötig ist (esbuild löscht Typen ohnehin).
interface KVNamespace {
  put(key: string, value: string, options?: { expirationTtl?: number }): Promise<void>;
}
interface EingehendeMail {
  readonly from: string;
  readonly to: string;
  readonly headers: Headers;
  readonly raw: ReadableStream<Uint8Array>;
  forward(to: string, headers?: Headers): Promise<void>;
}

interface Env {
  EMAIL: { send(message: EmailMessage): Promise<void> };
  EINSENDUNGEN?: KVNamespace;      // KV-Namespace für Formular- und E-Mail-Einsendungen
  NOTIFY_FROM?: string;
  NOTIFY_TO?: string;              // Secret: verifizierte Zieladresse des Betreibers (für /notify UND Mail-Weiterleitung)
  NOTIFY_SHARED_SECRET?: string;   // Secret: schützt den öffentlichen /notify-Endpunkt
}

interface Payload { from: string; to: string; raw: string; }

function sicherGleich(a: string, b: string): boolean {
  if (a.length !== b.length) return false;
  let r = 0;
  for (let i = 0; i < a.length; i++) r |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return r === 0;
}

function zufall(): string {
  const a = "abcdefghijklmnopqrstuvwxyz0123456789";
  let s = "";
  for (const b of crypto.getRandomValues(new Uint8Array(4))) s += a[b % a.length];
  return s;
}

// true = nur weiterleiten, NICHT in KV ablegen (eigene Domain, Bounce/Daemon, Stripe, Healthchecks,
// automatische Mails und Listen-Mails). Entscheidet allein über die Ablage, nie über die Weiterleitung.
function nurWeiterleiten(from: string, h: Headers): boolean {
  const f = (from || "").toLowerCase().trim();
  if (f === "" || f === "<>") return true;                                  // leerer Bounce-Absender
  const domain = f.split("@").pop() || "";
  const local = f.split("@")[0] || "";
  if (domain === "die-besten-schluesseldienste.de") return true;            // formular@, redaktion@, …
  if (local === "mailer-daemon" || local === "postmaster") return true;
  if (domain === "stripe.com" || domain.endsWith(".stripe.com")) return true;
  if (domain.includes("healthchecks")) return true;                         // healthchecks.io
  const auto = (h.get("auto-submitted") || "").toLowerCase().trim();
  if (auto !== "" && auto !== "no") return true;                            // automatische Mails
  if (h.get("list-id")) return true;                                        // Listen-/Newsletter-Mails
  return false;
}

function alsText(parsed: any): string {
  let t = parsed?.text || "";
  if (!t && parsed?.html) {
    t = String(parsed.html)
      .replace(/<style[\s\S]*?<\/style>/gi, " ")
      .replace(/<script[\s\S]*?<\/script>/gi, " ")
      .replace(/<[^>]+>/g, " ")
      .replace(/&nbsp;/gi, " ")
      .replace(/[ \t]+/g, " ")
      .replace(/\n{3,}/g, "\n\n")
      .trim();
  }
  return String(t).slice(0, 50 * 1024);
}

function rawMime(from: string, to: string, betreff: string, text: string): string {
  const b64 = (s: string) => btoa(unescape(encodeURIComponent(s)));
  return `From: ${from}\r\nTo: ${to}\r\nSubject: =?UTF-8?B?${b64(betreff)}?=\r\n` +
    `Date: ${new Date().toUTCString()}\r\nMIME-Version: 1.0\r\nContent-Type: text/plain; charset="UTF-8"\r\n` +
    `Content-Transfer-Encoding: base64\r\n\r\n` + b64(text).replace(/(.{76})/g, "$1\r\n");
}

export default {
  async fetch(request: Request, env: Env): Promise<Response> {
    if (request.method !== "POST") return new Response("Nur POST.", { status: 405 });
    const url = new URL(request.url);
    const intern = url.hostname === "mailer.internal"; // Service-Binding von Pages (claim.ts/stripe.ts)

    // Öffentliche Fläche (Worker-Route /_freigabe-notify): immer mit Shared-Secret geschützt.
    if (!intern) {
      const sec = request.headers.get("x-notify-secret") || "";
      if (!env.NOTIFY_SHARED_SECRET || !sicherGleich(sec, env.NOTIFY_SHARED_SECRET)) {
        return new Response("Nicht berechtigt.", { status: 401 });
      }
      let n: { betreff?: string; text?: string };
      try { n = (await request.json()) as any; } catch { return new Response("Ungültige Anfrage.", { status: 400 }); }
      const betreff = (String(n?.betreff || "").slice(0, 300)) || "Verzeichnis: Meldung";
      const text = String(n?.text || "").slice(0, 20000);
      const from = env.NOTIFY_FROM || "formular@die-besten-schluesseldienste.de";
      const to = env.NOTIFY_TO || "";
      if (!to) return new Response("NOTIFY_TO nicht gesetzt.", { status: 503 });
      try {
        await env.EMAIL.send(new EmailMessage(from, to, rawMime(from, to, betreff, text)));
        console.log("notify: /notify EMAIL.send ok");
        return new Response("gesendet", { status: 200 });
      } catch (e) {
        console.error("notify: /notify EMAIL.send failed: " + (e as Error).message);
        return new Response("Versand fehlgeschlagen: " + (e as Error).message, { status: 502 });
      }
    }

    // Interner Pfad (Service-Binding): unveränderte {from,to,raw}-Zustellung.
    let p: Payload;
    try { p = (await request.json()) as Payload; } catch { return new Response("Ungültige Anfrage.", { status: 400 }); }
    if (!p || !p.from || !p.to || !p.raw) return new Response("from, to und raw sind nötig.", { status: 400 });
    try {
      await env.EMAIL.send(new EmailMessage(p.from, p.to, p.raw));
      console.log("notify: EMAIL.send ok");
      return new Response("gesendet", { status: 200 });
    } catch (e) {
      console.error("notify: EMAIL.send failed: " + (e as Error).message);
      return new Response("Versand fehlgeschlagen: " + (e as Error).message, { status: 502 });
    }
  },

  // Eingehende Mails an info@die-besten-schluesseldienste.de (Email-Routing-Regel -> dieser Worker).
  // Reihenfolge ist entscheidend: ZUERST an die bestätigte Routing-Zieladresse weiterleiten, damit
  // der Betreiber die Mail immer bekommt; DANACH – nie blockierend – die Mail in KV ablegen, damit
  // LeadHawk sie wie eine Formular-Einsendung abholt. Logs enthalten nie Adressen oder Inhalte.
  async email(message: EingehendeMail, env: Env): Promise<void> {
    // 1. Immer zuerst weiterleiten (verifizierte Zieladresse = NOTIFY_TO).
    try {
      if (env.NOTIFY_TO) await message.forward(env.NOTIFY_TO);
    } catch (e) {
      console.error("email: Weiterleitung fehlgeschlagen: " + (e as Error).message);
    }

    // 2. Ablegen in KV – Fehler nur als console.error, nie die Weiterleitung/den Handler stören.
    try {
      if (!env.EINSENDUNGEN) return;
      if (nurWeiterleiten(message.from, message.headers)) return;

      const parsed: any = await new PostalMime().parse(message.raw);  // Anhänge werden nicht gelesen
      const refs = parsed?.references;
      const wert = {
        from_name: (parsed?.from?.name || "").slice(0, 200),
        from_email: parsed?.from?.address || message.from || "",
        to: message.to || "",
        subject: (parsed?.subject || "").slice(0, 500),
        text: alsText(parsed),
        date: parsed?.date || message.headers.get("date") || "",
        message_id: parsed?.messageId || message.headers.get("message-id") || "",
        references: (Array.isArray(refs) ? refs.join(" ") : (refs || message.headers.get("references") || "")),
      };
      const key = "email:" + new Date().toISOString().slice(0, 19).replace(/:/g, "-") + ":" + zufall();
      await env.EINSENDUNGEN.put(key, JSON.stringify(wert), { expirationTtl: 90 * 24 * 3600 });
      // Signal-Schlüssel für die Zeitpläne: ein neuer Eingang (eingehende Mail). Scheitert das,
      // greift der umgebende catch (nur console.error); der Handler läuft weiter.
      await env.EINSENDUNGEN.put("signal:eingang", new Date().toISOString());
    } catch (e) {
      console.error("email: KV-Ablage fehlgeschlagen: " + (e as Error).message);
    }
  },
};
