// Öffentlicher Meldeweg /api/notify: scripts/freigabe_worker.py meldet hierüber Betriebsfehler
// per Mail. Bewusst als Pages-Function (NICHT als Worker-Route): Cloudflare Pages bedient die
// Custom-Domain, und eine Worker-Route auf derselben Domain wird von Pages nicht übernommen
// (Pages/Worker-Routes gehören auf getrennte Hostnamen). Der Versand läuft wie bei claim.ts über
// das Service-Binding MAILER (notify-worker/, Cloudflare Email Routing) — Pages-Functions können
// das send_email-Binding nicht selbst nutzen. Geschützt durch das Shared-Secret
// NOTIFY_SHARED_SECRET (Header x-notify-secret, als Pages-Secret gesetzt). Empfänger NOTIFY_TO,
// Absender NOTIFY_FROM (beide schon als Pages-Variablen für claim.ts vorhanden).
//
// Nur POST mit gültigem Secret sendet; jede andere Methode → 405, fehlendes/falsches Secret → 401.

interface Env {
  MAILER?: Fetcher;
  NOTIFY_FROM?: string;
  NOTIFY_TO?: string;              // Empfänger (Pages-Variable, Daniels verifizierte Adresse)
  NOTIFY_SHARED_SECRET?: string;   // Pages-Secret, schützt diesen Endpunkt
}

function sicherGleich(a: string, b: string): boolean {
  if (a.length !== b.length) return false;
  let r = 0;
  for (let i = 0; i < a.length; i++) r |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return r === 0;
}

export const onRequestPost: PagesFunction<Env> = async ({ request, env }) => {
  const sec = request.headers.get("x-notify-secret") || "";
  if (!env.NOTIFY_SHARED_SECRET || !sicherGleich(sec, env.NOTIFY_SHARED_SECRET)) {
    return new Response("Nicht berechtigt.", { status: 401 });
  }
  let n: { betreff?: string; text?: string };
  try { n = await request.json(); } catch { return new Response("Ungültige Anfrage.", { status: 400 }); }
  const betreff = (String(n?.betreff || "").slice(0, 300)) || "Verzeichnis: Meldung";
  const text = String(n?.text || "").slice(0, 20000);
  const from = env.NOTIFY_FROM || "formular@die-besten-schluesseldienste.de";
  const to = env.NOTIFY_TO || "";
  if (!env.MAILER || !to) return new Response("Meldeweg nicht konfiguriert (MAILER/NOTIFY_TO).", { status: 503 });
  const raw =
    `From: ${from}\r\nTo: ${to}\r\nSubject: =?UTF-8?B?${btoa(unescape(encodeURIComponent(betreff)))}?=\r\n` +
    `Date: ${new Date().toUTCString()}\r\nMIME-Version: 1.0\r\nContent-Type: text/plain; charset="UTF-8"\r\n` +
    `Content-Transfer-Encoding: base64\r\n\r\n` +
    btoa(unescape(encodeURIComponent(text))).replace(/(.{76})/g, "$1\r\n");
  try {
    const req = new Request("https://mailer.internal/send", {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify({ from, to, raw }),
    });
    const r = await env.MAILER.fetch(req);
    if (!r.ok) return new Response("Versand fehlgeschlagen (" + r.status + ").", { status: 502 });
    return new Response("gesendet", { status: 200 });
  } catch (e) {
    return new Response("Versand fehlgeschlagen: " + (e as Error).message, { status: 502 });
  }
};
