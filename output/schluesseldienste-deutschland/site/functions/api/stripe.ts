// Stripe-Webhook für Buchungen bezahlter Plätze. Geschwister von functions/api/claim.ts:
// Signatur prüfen, bekannte Felder nach KV schreiben, dem Betreiber eine klare Handlungs-Mail
// senden, 200 zurückgeben. Keine automatische Freischaltung — das bleibt der Befehl
// scripts/verkauf.py.
//
// Bindungen (Daniels Cloudflare-Konto, wie bei claim.ts):
//   - KV-Namespace  EINSENDUNGEN   (dieselbe wie die Formulare; LeadHawk holt alles zusammen ab)
//   - Secret  STRIPE_WEBHOOK_SECRET  (Signing-Secret des Stripe-Webhooks; als Pages-Secret gesetzt,
//     nie im Repo). FEHLT das Secret, wird JEDE Anfrage mit 400 abgelehnt und nichts gespeichert.
//   - Service-Binding  MAILER  auf den notify-worker, plus Variablen NOTIFY_FROM und NOTIFY_TO.
//   - optionale Variable  OWNED_SLUGS  (kommagetrennt): Slugs der EIGENEN Betriebe. Ist ein gebuchter
//     Slug dabei, trägt die Mail den Footprint-Hinweis. Fehlt die Variable, entfällt nur der Hinweis;
//     die harte Grenze (höchstens ein eigener Betrieb je Stadt) zieht ohnehin scripts/verkauf.py.
//   - optionales Secret  STRIPE_API_KEY  (eingeschränkt, customers:read): nur um bei Kündigung/Änderung
//     die Kontakt-E-Mail (und den Namen als Firma-Rückfall) des Stripe-Kunden zu holen. Fehlt es,
//     bleibt die E-Mail bei Kündigungen leer (für NEUE Buchungen deckt die submap-Zuordnung sie ab).
//
// Kündigung/Änderung trägt dieselben Kernfelder wie eine Buchung: email, eintrag_slug, firma, stadt,
// stufe (eintrag_slug/firma/stadt/stufe über submap:<abo-id>, email über submap bzw. Stripe-Kunde).
// Fehlt die Zuordnung ganz, steht zuordnung="unbekannt" im Datensatz, damit LeadHawk das anzeigt.
//
// Ereignisse → KV-art:
//   checkout.session.completed                              → "buchung"
//   customer.subscription.deleted                           → "kuendigung" (sofort)
//   customer.subscription.updated (Übergang auf cancel_at_period_end) → "kuendigung" (zum Periodenende)
//   invoice.paid (billing_reason ≠ subscription_create)     → "verlaengerung"
//   invoice.paid (billing_reason = subscription_create)     → ignoriert (Erstzahlung, gehört zur Buchung)
//   alles andere                                            → 200, nichts gespeichert (Stripe erwartet 2xx)
//
// Die STUFE kommt aus dem PRODUKT, nie aus dem Betrag: zuerst metadata.tier (premium|stadt|top),
// das der Betreiber am Payment-Link und am Preis setzt; sonst der Preis-Spitzname; sonst das
// Abo-Intervall (Monat → Stadt-Premium, Jahr → Premium-Eintrag); sonst mode=payment → Top-Platzierung.
//
// Firma/Stadt und die genauen Seiten-URLs holt die Function aus der eigenen search-index.json
// (gleiche Herkunft) über den Slug. Bei Kündigung/Verlängerung trägt das Stripe-Objekt keinen Slug;
// er kommt aus der KV-Zuordnung submap:<abo-id>, die die Buchung anlegt.
//
// Keine Kartendaten: Stripe sendet in diesen Objekten ohnehin keine PAN; wir wählen zusätzlich nur
// unkritische Felder aus (client_reference_id, E-Mail, Betrag, Abo-ID …).

interface Env {
  EINSENDUNGEN: KVNamespace;
  STRIPE_WEBHOOK_SECRET?: string;
  MAILER?: Fetcher;
  NOTIFY_FROM?: string;
  NOTIFY_TO?: string;
  OWNED_SLUGS?: string;
  // Eingeschränkter Stripe-Schlüssel mit LESEzugriff auf Kunden (customers:read), als Pages-Secret.
  // Nur dafür: bei Kündigung/Änderung die Kontakt-E-Mail (und den Namen als Firma-Rückfall) des
  // Stripe-Kunden holen, damit LeadHawk einen Kontakt hat. Fehlt er, bleibt die E-Mail leer.
  STRIPE_API_KEY?: string;
}

const TOLERANZ = 300; // Sekunden: Signatur-Zeitstempel darf höchstens 5 min abweichen (Replay-Schutz)
const LEADHAWK = "https://app.leadhawk.de/antworten";
const ABO_TTL = 1100 * 24 * 3600; // ~3 Jahre: deckt die Laufzeit eines Abos, dann räumt KV die Zuordnung ab

// Stufen: metadata.tier-Wert → Anzeigename und --stufe-Wert für scripts/verkauf.py.
const STUFEN: Record<string, { name: string; cli: string }> = {
  premium: { name: "Premium-Eintrag", cli: "premium" },
  stadt: { name: "Stadt-Premium", cli: "stadt" },
  top: { name: "Top-Platzierung", cli: "top" },
};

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
function fmtDatum(sec: unknown): string {
  const n = typeof sec === "number" ? sec : parseInt(String(sec), 10);
  if (!Number.isFinite(n) || n <= 0) return "";
  const d = new Date(n * 1000);
  const p = (x: number) => String(x).padStart(2, "0");
  return `${p(d.getUTCDate())}.${p(d.getUTCMonth() + 1)}.${d.getUTCFullYear()}`;
}
function s(v: unknown): string {
  if (v == null) return "";
  if (typeof v === "string") return v.slice(0, 2048);
  if (typeof v === "number" || typeof v === "boolean") return String(v);
  return "";
}

// Stufe AUS DEM PRODUKT ableiten (nie aus dem Betrag). Reihenfolge: metadata.tier, Preis-Spitzname,
// Abo-Intervall, mode. Gibt den Stufen-Schlüssel (premium|stadt|top) oder "" zurück.
export function stufeAus(obj: any, art: string): string {
  const preis = obj?.items?.data?.[0]?.price || obj?.lines?.data?.[0]?.price || obj?.plan || null;
  const tierKandidaten = [
    obj?.metadata?.tier,
    obj?.subscription_details?.metadata?.tier,
    obj?.items?.data?.[0]?.price?.metadata?.tier,
    obj?.lines?.data?.[0]?.price?.metadata?.tier,
    preis?.metadata?.tier,
  ].map((x) => String(x || "").toLowerCase().trim());
  for (const c of tierKandidaten) if (STUFEN[c]) return c;

  const nick = String(preis?.nickname || "").toLowerCase();
  if (nick.includes("stadt")) return "stadt";
  if (nick.includes("top")) return "top";
  if (nick.includes("premium")) return "premium"; // Premium-Eintrag

  const intervall = String(preis?.recurring?.interval || preis?.interval || "").toLowerCase();
  if (intervall === "month") return "stadt";
  if (intervall === "year") return "premium";

  if (art === "buchung" && String(obj?.mode || "") === "payment") return "top"; // einmalig = Top-Platzierung

  return "";
}

// Stripe-Kunde holen – NUR E-Mail und Name – um einer Kündigung eine Kontaktadresse zu geben.
// Best effort: ohne Schlüssel oder bei Fehler null, nie werfen. Keine Kartendaten.
async function holeKunde(apiKey: string, kundeId: string): Promise<{ email: string; name: string } | null> {
  if (!apiKey || !kundeId) return null;
  try {
    const r = await fetch(`https://api.stripe.com/v1/customers/${encodeURIComponent(kundeId)}`, {
      headers: { Authorization: `Bearer ${apiKey}` },
    });
    if (!r.ok) return null;
    const j: any = await r.json();
    if (j?.deleted) return null;
    return { email: s(j?.email), name: s(j?.name) };
  } catch { return null; }
}

interface Eintrag { slug: string; firma: string; stadt: string; path: string; stadtPath: string; }

// Eintrag über die eigene search-index.json (gleiche Herkunft) nachschlagen: Firma, Stadt, Seiten-URLs.
async function lookupEintrag(origin: string, slug: string): Promise<Eintrag | null> {
  if (!slug) return null;
  const r = await fetch(`${origin}/search-index.json`, { cf: { cacheTtl: 300, cacheEverything: true } } as any);
  if (!r.ok) return null;
  const j: any = await r.json();
  const liste: any[] = Array.isArray(j) ? j : (j?.listings || j?.items || []);
  for (const it of liste) {
    const p = String(it?.p || it?.url || "");
    const teile = p.split("/").filter(Boolean); // ["firma","<region>","<stadt>","<slug>"]
    if (teile[teile.length - 1] !== slug) continue;
    const region = teile[1] || "", stadt = teile[2] || "";
    return {
      slug,
      firma: String(it?.n || it?.name || ""),
      stadt: String(it?.c || it?.city || stadt),
      path: p,
      stadtPath: region && stadt ? `/verzeichnis/${region}/${stadt}/` : "",
    };
  }
  return null;
}

interface MailOpts {
  art: string;
  stufeKey: string;
  eintrag: Eintrag | null;
  slug: string;
  origin: string;
  owned: boolean;
  zahlungUrl: string;
  endeDatum: string;
  sofort: boolean;
}

// Reine Funktion (kein Netz, kein Crypto) → lokal testbar. Liefert Betreff und Fließtext der Mail.
export function baueBenachrichtigung(o: MailOpts): { betreff: string; body: string } {
  const st = STUFEN[o.stufeKey];
  const stufeName = st ? st.name : "Stufe unklar (metadata.tier am Produkt setzen)";
  const cli = st ? st.cli : "<premium|stadt|top>";
  const firma = (o.eintrag?.firma || "").trim();
  const stadt = (o.eintrag?.stadt || "").trim();
  const bekannt = Boolean(o.slug);
  const ident = firma ? (stadt ? `${firma} (${stadt})` : firma) : "Eintrag unbekannt";
  const identKurz = firma || (bekannt ? o.slug : "Eintrag unbekannt");

  const eintragUrl = o.eintrag?.path
    ? `${o.origin}${o.eintrag.path}`
    : `${o.origin}/suche/?q=${encodeURIComponent(firma || o.slug)}`;
  const stadtUrl = o.eintrag?.stadtPath ? `${o.origin}${o.eintrag.stadtPath}` : "";

  const L: string[] = [];
  let betreff = "";

  if (o.art === "buchung") {
    betreff = `Neue Buchung: ${stufeName} – ${ident} – bitte freischalten`;
    L.push("Das ist zu tun:");
    L.push(`  1. Prüfen, ob in ${stadt || "der Stadt"} noch ein ${stufeName}-Platz frei ist (max. 3).`);
    L.push("     Falls nicht: Betrag erstatten und Kunde informieren.");
    L.push("  2. Freischalten im Verzeichnis-Chat:");
    L.push(`       python3 scripts/verkauf.py --slug ${o.slug || "<slug>"} --stufe ${cli}`);
    L.push("  3. In LeadHawk die Bestätigungsmail senden (liegt dort als Entwurf).");
  } else if (o.art === "kuendigung") {
    const wann = o.sofort ? "sofort" : `zum ${o.endeDatum || "Laufzeitende"}`;
    betreff = `Kündigung: ${stufeName} – ${identKurz} – Platz entfernen ${wann}`;
    L.push("Das ist zu tun:");
    if (o.sofort) {
      L.push("  Die Kündigung gilt sofort. Platz jetzt entfernen:");
    } else {
      L.push(`  Der Platz läuft bis ${o.endeDatum || "zum Laufzeitende"}. Zu diesem Datum entfernen:`);
    }
    L.push(`       python3 scripts/verkauf.py --slug ${o.slug || "<slug>"} --entfernen`);
  } else {
    // verlaengerung
    betreff = `Verlängerung bezahlt: ${stufeName} – ${identKurz} – nichts zu tun`;
    L.push("Nichts zu tun. Die laufende Buchung wurde verlängert und bezahlt.");
    L.push("Der Platz bleibt, wie er ist.");
  }

  if (!bekannt) {
    L.push("");
    L.push("ACHTUNG: Eintrag unbekannt – Zuordnung über Firma und Stadt nötig (siehe Zahlung im Stripe-Dashboard).");
  }
  if (o.owned) {
    L.push("");
    L.push("FOOTPRINT-HINWEIS: Das ist ein EIGENER Betrieb. Höchstens ein eigener Betrieb je Stadt darf");
    L.push("einen bezahlten Platz haben; verkauf.py bricht sonst ab.");
  }

  L.push("");
  L.push("Links:");
  L.push(`  Eintrag:    ${eintragUrl}`);
  if (stadtUrl) L.push(`  Stadtseite: ${stadtUrl}`);
  L.push(`  Zahlung:    ${o.zahlungUrl || "https://dashboard.stripe.com/payments"}`);
  L.push(`  LeadHawk:   ${LEADHAWK}`);

  return { betreff, body: L.join("\r\n") };
}

// Aus dem Stripe-Objekt NUR unkritische Felder für den KV-Datensatz ziehen (keine Zahlungsmittel-Details).
function felderAus(art: string, obj: any): Record<string, string> {
  const d: Record<string, string> = {};
  const set = (k: string, v: string) => { if (v !== "") d[k] = v; };
  if (art === "buchung") {
    set("eintrag_slug", s(obj.client_reference_id));
    set("email", s(obj.customer_email || obj.customer_details?.email));
    set("name", s(obj.customer_details?.name));
    set("betrag", fmtBetrag(obj.amount_total, obj.currency));
    set("modus", s(obj.mode));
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
    set("laeuft_bis", typeof obj.current_period_end === "number" ? new Date(obj.current_period_end * 1000).toISOString() : "");
    const preis = obj.items?.data?.[0]?.price;
    set("preis", s(preis?.nickname || preis?.id));
  } else if (art === "verlaengerung") {
    set("rechnung", s(obj.number));
    set("email", s(obj.customer_email));
    set("kunde", s(obj.customer));
    set("betrag", fmtBetrag(obj.amount_paid, obj.currency));
    set("abo", s(obj.subscription));
    set("billing_reason", s(obj.billing_reason));
    set("beleg_url", s(obj.hosted_invoice_url));
    const preis = obj.lines?.data?.[0]?.price;
    set("preis", s(preis?.nickname || preis?.id));
  }
  return d;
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
  const vorher = event?.data?.previous_attributes || null;

  let art = "";
  if (typ === "checkout.session.completed") {
    art = "buchung";
  } else if (typ === "customer.subscription.deleted") {
    art = "kuendigung";
  } else if (
    typ === "customer.subscription.updated" &&
    obj.cancel_at_period_end === true &&
    vorher && Object.prototype.hasOwnProperty.call(vorher, "cancel_at_period_end")
  ) {
    // Nur der Übergang auf "zum Periodenende kündigen" ist eine Kündigung, nicht jede Aktualisierung.
    art = "kuendigung";
  } else if (typ === "invoice.paid") {
    // Die Erstzahlung gehört zur Buchung (die checkout.session meldet sie schon) → nicht melden.
    if (String(obj.billing_reason || "") === "subscription_create") {
      return new Response("ignoriert (Erstzahlung)", { status: 200 });
    }
    art = "verlaengerung";
  } else {
    return new Response("ignoriert", { status: 200 }); // 2xx, sonst wiederholt Stripe
  }

  const origin = new URL(request.url).origin;

  // Slug ermitteln. Buchung: direkt aus client_reference_id. Kündigung/Verlängerung: über die
  // beim Buchen angelegte Zuordnung submap:<abo-id> (das Stripe-Objekt trägt dort keinen Slug).
  let slug = "";
  let aboId = "";
  if (art === "buchung") { slug = s(obj.client_reference_id); aboId = s(obj.subscription); }
  else if (art === "kuendigung") { aboId = s(obj.id); }
  else if (art === "verlaengerung") { aboId = s(obj.subscription); }

  let mapFirma = "", mapStadt = "", mapPath = "", mapStadtPath = "", mapStufe = "", mapEmail = "";
  if (!slug && aboId) {
    try {
      const m = await env.EINSENDUNGEN.get("submap:" + aboId);
      if (m) {
        const j = JSON.parse(m);
        slug = s(j.slug); mapFirma = s(j.firma); mapStadt = s(j.stadt);
        mapPath = s(j.path); mapStadtPath = s(j.stadtPath); mapStufe = s(j.stufe); mapEmail = s(j.email);
      }
    } catch { /* ignoriert: ohne Zuordnung bleibt der Slug leer, die Mail sagt "Eintrag unbekannt" */ }
  }

  // Eintrag (Firma, Stadt, Seiten-URLs) nachschlagen. Vorrang: search-index.json; sonst die Zuordnung.
  let eintrag: Eintrag | null = null;
  if (slug) {
    const found = await lookupEintrag(origin, slug).catch(() => null);
    eintrag = found || { slug, firma: mapFirma, stadt: mapStadt, path: mapPath, stadtPath: mapStadtPath };
    // Buchung ohne Treffer in der search-index: das Custom-Field "Ihr Eintrag" als Firma-Rückfall.
    if (!eintrag.firma && art === "buchung") {
      const cf = (Array.isArray(obj.custom_fields) ? obj.custom_fields : [])
        .map((f: any) => s(f.text?.value)).filter(Boolean)[0] || "";
      if (cf) eintrag.firma = cf;
    }
  } else if (art === "buchung") {
    const cf = (Array.isArray(obj.custom_fields) ? obj.custom_fields : [])
      .map((f: any) => s(f.text?.value)).filter(Boolean)[0] || "";
    if (cf) eintrag = { slug: "", firma: cf, stadt: "", path: "", stadtPath: "" };
  }

  const stufeKey = stufeAus(obj, art) || mapStufe;

  const ownedListe = String(env.OWNED_SLUGS || "").split(",").map((x) => x.trim()).filter(Boolean);
  const owned = slug ? ownedListe.includes(slug) : false;

  // Zahlung/Datum. Zahlung-ID: Buchung → PaymentIntent (oder Abo/Rechnung); Verlängerung → PaymentIntent;
  // Kündigung → das Abo (kein Zahlvorgang) → Link auf die Subscription-Seite.
  let zahlungUrl = "https://dashboard.stripe.com/payments";
  let endeDatum = "", sofort = false;
  if (art === "buchung") {
    const pid = s(obj.payment_intent) || s(obj.invoice) || s(obj.subscription);
    zahlungUrl = pid ? `https://dashboard.stripe.com/payments/${pid}` : zahlungUrl;
  } else if (art === "kuendigung") {
    zahlungUrl = aboId ? `https://dashboard.stripe.com/subscriptions/${aboId}` : zahlungUrl;
    endeDatum = fmtDatum(obj.current_period_end);
    sofort = typ === "customer.subscription.deleted";
  } else if (art === "verlaengerung") {
    const pid = s(obj.payment_intent) || s(obj.charge) || aboId;
    zahlungUrl = pid ? `https://dashboard.stripe.com/payments/${pid}` : zahlungUrl;
  }

  const { betreff, body } = baueBenachrichtigung({
    art, stufeKey, eintrag, slug, origin, owned, zahlungUrl, endeDatum, sofort,
  });

  // KV-Datensatz (mit Firma/Stadt/Stufe angereichert).
  const daten = felderAus(art, obj);
  if (slug) daten.eintrag_slug = slug;
  if (eintrag?.firma) daten.firma = eintrag.firma;
  if (eintrag?.stadt) daten.stadt = eintrag.stadt;
  if (stufeKey) daten.stufe = STUFEN[stufeKey].name;

  // Kündigung/Änderung soll dieselben Kernfelder wie eine Buchung tragen (email, eintrag_slug, firma,
  // stadt, stufe), damit LeadHawk Kontakt UND Entfernen-Knopf hat. eintrag_slug/firma/stadt/stufe
  // stehen schon (über submap:<abo-id>). Es fehlt die E-Mail: zuerst aus der Zuordnung, sonst über den
  // Stripe-Kunden (Name dient als Firma-Rückfall). Fehlt die Zuordnung ganz, markiert zuordnung das.
  if (art === "kuendigung") {
    if (!daten.email && mapEmail) daten.email = mapEmail;
    if ((!daten.email || !daten.firma) && env.STRIPE_API_KEY) {
      const k = await holeKunde(env.STRIPE_API_KEY, s(obj.customer));
      if (k) {
        if (!daten.email && k.email) daten.email = k.email;
        if (!daten.firma && k.name) daten.firma = k.name;
      }
    }
    if (!slug) daten.zuordnung = "unbekannt";
  }

  const key = `${art}:${zeitstempel(now)}:${zufall()}`;
  const satz = { art, eingegangen: new Date(now).toISOString(), stripe_event: typ, betreff, felder: daten };

  try {
    // Kein TTL: Geldereignisse bleiben, bis der Betreiber sie verarbeitet (anders als Formulare).
    await env.EINSENDUNGEN.put(key, JSON.stringify(satz));
  } catch {
    return new Response("KV-Fehler.", { status: 500 }); // 500 → Stripe stellt erneut zu
  }

  // Signal-Schlüssel für die Zeitpläne: ein neuer Eingang (Geldereignis). Best effort, nie den
  // Webhook scheitern lassen — das Ereignis steht in KV, das Sicherheitsnetz listet es sonst.
  try { await env.EINSENDUNGEN.put("signal:eingang", new Date(now).toISOString()); } catch { /* best effort */ }

  // Bei einer Buchung mit Abo die Zuordnung abo-id → Eintrag anlegen, damit spätere Kündigung/
  // Verlängerung den Betrieb benennen können.
  if (art === "buchung" && aboId && slug) {
    const map = JSON.stringify({
      slug, firma: eintrag?.firma || "", stadt: eintrag?.stadt || "",
      path: eintrag?.path || "", stadtPath: eintrag?.stadtPath || "", stufe: stufeKey,
      email: daten.email || "", // damit eine spätere Kündigung auch ohne STRIPE_API_KEY eine Adresse hat
    });
    try { await env.EINSENDUNGEN.put("submap:" + aboId, map, { expirationTtl: ABO_TTL }); } catch { /* best effort */ }
  }

  const from = env.NOTIFY_FROM || "formular@die-besten-schluesseldienste.de";
  const to = env.NOTIFY_TO || "";
  if (env.MAILER && to) {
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
