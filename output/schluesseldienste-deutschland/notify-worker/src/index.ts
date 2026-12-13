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

interface Env {
  EMAIL: { send(message: EmailMessage): Promise<void> };
  NOTIFY_FROM?: string;
  NOTIFY_TO?: string;              // Secret: verifizierte Zieladresse des Betreibers (für /notify)
  NOTIFY_SHARED_SECRET?: string;   // Secret: schützt den öffentlichen /notify-Endpunkt
}

interface Payload { from: string; to: string; raw: string; }

function sicherGleich(a: string, b: string): boolean {
  if (a.length !== b.length) return false;
  let r = 0;
  for (let i = 0; i < a.length; i++) r |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return r === 0;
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
};
