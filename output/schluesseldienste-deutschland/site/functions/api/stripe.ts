// Stripe-Webhook für Buchungen bezahlter Plätze. Geschwister von functions/api/claim.ts und
// bewusst genauso „dumm": Signatur prüfen, bekannte Felder nach KV schreiben, dem Betreiber mailen,
// 200 zurückgeben. Keine automatische Freischaltung — das bleibt der Befehl scripts/verkauf.py.
//
// Bindungen (Daniels Cloudflare-Konto, wie bei claim.ts):
//   - KV-Namespace  EINSENDUNGEN   (dieselbe wie die Formulare; LeadHawk holt alles zusammen ab)
//   - Secret  STRIPE_WEBHOOK_SECRET  (Signing-Secret des Stripe-Webhooks; als Pages-Secret gesetzt,
//     nie im Repo). FEHLT das Secret, wird JEDE Anfrage mit 400 abgelehnt und nichts gespeichert.
//   - Service-Binding  MAILER  auf den notify-worker (sendet die Benachrichtigung), plus
//     Variablen NOTIFY_FROM und NOTIFY_TO — genau wie bei claim.ts.
//
// Ereignisse → KV-art:
//   checkout.session.completed                         → "buchung"
//   customer.subscription.deleted                      → "kuendigung"
//   customer.subscription.updated (cancel_at_period_end) → "kuendigung"
//   invoice.paid                                       → "verlaengerung"
//   alles andere                                       → 200, nichts gespeichert (Stripe erwartet 2xx)
//
// Keine Kartendaten: Stripe sendet in diesen Objekten ohnehin keine PAN; wir wählen zusätzlich nur
// die unten gelisteten, unkritischen Felder aus (client_reference_id, E-Mail, Betrag, Abo-ID …).

interface Env {
  EINSENDUNGEN: KVNamespace;
  STRIPE_WEBHOOK_SECRET?: string;
  MAILER?: Fetcher;
  NOTIFY_FROM?: string;
  NOTIFY_TO?: string;
}

const TOLERANZ = 300; // Sekunden: Signatur-Zeitstempel darf höchstens 5 min abweichen (Replay-Schutz)

function zeitstempel(now: number): string {
  return new Date(now).toISOString().slice(0, 19).replace(/:/g, "-");
}
function zufall(): string {
  const a = "abcdefghijklmnopqrstuvwxyz0123456789";
  let s = "";
  for (const b of crypto.getRandomValues(new Uint8Array(4))) s += a[b % a.length];
  return s;
}

// HMAC-SHA256 als Hex (Web Crypto, in Workers verfügbar).
async function hmacHex(secret: string, msg: string): Promise<string> {
  const key = await crypto.subtle.importKey(
    "raw", new TextEncoder().encode(secret), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  const sig = await crypto.subtle.sign("HMAC", key, new TextEncoder().encode(msg));
  return [...new Uint8Array(sig)].map((x) => x.toString(16).padStart(2, "0")).join("");
}
// Konstante Zeit, gleiche Länge vorausgesetzt.
function sicherGleich(a: string, b: string): boolean {
  if (a.length !== b.length) return false;
  let r = 0;
  for (let i = 0; i < a.length; i++) r |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return r === 0;
}

// Stripe-Signature: "t=1699999999,v1=abc...,v1=def...". Prüft Zeitfenster und mindestens eine v1.
async function signaturOk(secret: string, header: string, payload: string, now: number): Promise<boolean> {
  const teile = header.split(",").map((s) => s.trim());
  let t = "";
  const v1: string[] = [];
  for (const p of teile) {
    const i = p.indexOf("=");
    if (i < 0) continue;
    const k = p.slice(0, i), v = p.slice(i + 1);
    if (k === "t") t = v;
    else if (k === "v1") v1.push(v);
  }
  if (!t || v1.length === 0) return false;
  const ts = parseInt(t, 10);
  if (!Number.isFinite(ts) || Math.abs(Math.floor(now / 1000) - ts) > TOLERANZ) return false;
  const erwartet = await hmacHex(secret, `${t}.${payload}`);
  return v1.some((v) => sicherGleich(v, erwartet));
}

function fmtBetrag(cents: unknown, currency: unknown): string {
  const n = typeof cents === "number" ? cents : NaN;
  if (!Number.isFinite(n)) return "";
  const eur = (n / 100).toFixed(2).replace(".", ",");
  return `${eur} ${String(currency || "eur").toUpperCase()}`;
}
function s(v: unknown): string {
  if (v == null) return "";
  if (typeof v === "string") return v.slice(0, 2048);
  if (typeof v === "number" || typeof v === "boolean") return String(v);
  return "";
}

// Aus dem Stripe-Objekt NUR unkritische Felder ziehen (keine Zahlungsmittel-Details).
function felderAus(art: string, obj: any): Record<string, string> {
  const d: Record<string, string> = {};
  const set = (k: string, v: string) => { if (v !== "") d[k] = v; };
  if (art === "buchung") {
    set("eintrag_slug", s(obj.client_reference_id));
    set("email", s(obj.customer_email || obj.customer_details?.email));
    set("name", s(obj.customer_details?.name));
    set("betrag", fmtBetrag(obj.amount_total, obj.currency));
    set("modus", s(obj.mode)); // payment | subscription
    set("abo", s(obj.subscription));
    set("kunde", s(obj.customer));
    set("zahlstatus", s(obj.payment_status));
    const felder = Array.isArray(obj.custom_fields) ? obj.custom_fields : [];
    const antworten = felder
      .map((f: any) => `${s(f.label?.custom || f.key)}: ${s(f.text?.value ?? f.numeric?.value ?? f.dropdown?.value)}`)
      .filter((x: string) => x.trim() && !x.endsWith(": "));
    if (antworten.length) set("eigene_felder", antworten.join(" | "));
  } else if (art === "kuendigung") {
    set("abo", s(obj.id));
    set("kunde", s(obj.customer));
    set("status", s(obj.status));
    set("zum_periodenende", s(obj.cancel_at_period_end));
    const ende = typeof obj.current_period_end === "number" ? new Date(obj.current_period_end * 1000).toISOString() : "";
    set("laeuft_bis", ende);
    const preis = obj.items?.data?.[0]?.price;
    set("preis", s(preis?.nickname || preis?.id));
    set("eintrag_slug", s(obj.metadata?.eintrag_slug || obj.metadata?.client_reference_id));
  } else if (art === "verlaengerung") {
    set("rechnung", s(obj.number));
    set("email", s(obj.customer_email));
    set("kunde", s(obj.customer));
    set("betrag", fmtBetrag(obj.amount_paid, obj.currency));
    set("abo", s(obj.subscription));
    set("beleg_url", s(obj.hosted_invoice_url));
    const preis = obj.lines?.data?.[0]?.price;
    set("preis", s(preis?.nickname || preis?.id));
  }
  return d;
}

function mailBody(art: string, event_type: string, key: string, eingegangen: string, daten: Record<string, string>): string {
  const z = [`Art: ${art}`, `Stripe-Ereignis: ${event_type}`, `KV-Schlüssel: ${key}`, `Eingegangen: ${eingegangen}`, ""];
  for (const [k, v] of Object.entries(daten)) z.push(`${k}: ${v}`);
  return z.join("\r\n");
}

export const onRequestPost: PagesFunction<Env> = async ({ request, env, waitUntil }) => {
  // Ohne Secret: alles ablehnen, nichts speichern.
  const secret = env.STRIPE_WEBHOOK_SECRET;
  if (!secret) return new Response("Webhook nicht konfiguriert.", { status: 400 });

  const sig = request.headers.get("stripe-signature") || "";
  const payload = await request.text();
  const now = Date.now();

  if (!sig || !(await signaturOk(secret, sig, payload, now))) {
    return new Response("Signatur ungültig.", { status: 400 });
  }

  let event: any;
  try { event = JSON.parse(payload); } catch { return new Response("Ungültiges JSON.", { status: 400 }); }

  const typ = String(event?.type || "");
  const obj = event?.data?.object || {};
  let art = "";
  if (typ === "checkout.session.completed") art = "buchung";
  else if (typ === "customer.subscription.deleted") art = "kuendigung";
  else if (typ === "customer.subscription.updated" && obj.cancel_at_period_end === true) art = "kuendigung";
  else if (typ === "invoice.paid") art = "verlaengerung";
  else return new Response("ignoriert", { status: 200 }); // 2xx, sonst wiederholt Stripe

  const daten = felderAus(art, obj);
  const key = `${art}:${zeitstempel(now)}:${zufall()}`;
  const satz = { art, eingegangen: new Date(now).toISOString(), stripe_event: typ, felder: daten };

  try {
    // Kein TTL: Geldereignisse bleiben, bis der Betreiber sie verarbeitet (anders als Formulare).
    await env.EINSENDUNGEN.put(key, JSON.stringify(satz));
  } catch {
    // 500 → Stripe stellt erneut zu, nichts geht verloren.
    return new Response("KV-Fehler.", { status: 500 });
  }

  const from = env.NOTIFY_FROM || "formular@die-besten-schluesseldienste.de";
  const to = env.NOTIFY_TO || "";
  if (env.MAILER && to) {
    const wer = daten.eintrag_slug || daten.email || daten.abo || "ohne Kennung";
    const betreff = `${art[0].toUpperCase()}${art.slice(1)}: ${wer}`;
    const body = mailBody(art, typ, key, satz.eingegangen, daten);
    const raw =
      `From: ${from}\r\nTo: ${to}\r\nSubject: =?UTF-8?B?${btoa(unescape(encodeURIComponent(betreff)))}?=\r\n` +
      `Date: ${new Date(now).toUTCString()}\r\nMIME-Version: 1.0\r\nContent-Type: text/plain; charset="UTF-8"\r\n` +
      `Content-Transfer-Encoding: base64\r\n\r\n` +
      btoa(unescape(encodeURIComponent(body))).replace(/(.{76})/g, "$1\r\n");
    const req = new Request("https://mailer.internal/send", {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify({ from, to, raw }),
    });
    waitUntil(env.MAILER.fetch(req).catch(() => {}));
  }

  return new Response("ok", { status: 200 });
};
