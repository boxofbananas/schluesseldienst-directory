#!/usr/bin/env python3
"""Prüft, ob Betriebe mit Festpreis-Garantie das Garantie-Siegel noch eingebunden haben.

Voraussetzung 7 der Festpreis-Garantie (wiki/framework/siegel-programm.md, [[konventionen]]): Der
Betrieb bindet den Garantie-Nachweis — das verlinkte Siegel, das auf seine Eintragsseite führt —
sichtbar auf seiner eigenen Website ein. Die Seite, auf der es stehen soll, hält die Spalte
`garantie_siegel_url` fest (von scripts/garantie.py --erteilen gesetzt).

Dieses Skript ruft je Garantie-Betrieb mit gesetzter `garantie_siegel_url` genau diese Seite ab und
sieht nach, ob der Garantie-Nachweis dort steht. MASSGEBLICH ist der Link auf die Eintragsseite des
Betriebs (`…/firma/…/<slug>/`); das Siegel-Bild ist nur ein Hinweis. Steht der Link → „gefunden",
auch wenn unser zentrales Bild aus `/siegel/` nicht erkannt wird (der Betrieb darf es z. B. selbst
hosten); fehlt das Bild, wird das nur als Hinweis vermerkt (KV siegel:<slug> hat_bild=false). Die
empfohlene Einbindung ist
`<a href="…/firma/…/<slug>/"><picture><source srcset="https://<domain>/siegel/<slug>.webp"><img src="https://<domain>/siegel/<slug>.png"></picture></a>`.

    python3 scripts/siegel_pruefen.py                 # alle Garantie-Betriebe prüfen
    python3 scripts/siegel_pruefen.py --slug <slug>   # nur einen
    python3 scripts/siegel_pruefen.py --nur-fehler     # nur Betriebe mit Problem zeigen

Fehlt bei einem Betrieb der Link auf die Eintragsseite, gibt das Skript zusätzlich einen fertigen,
neutralen Hinweistext an den Betrieb aus (Sie-Form, Absender „Die Redaktion von <domain>") samt dem
vollständigen Siegel-Code zum Einbinden — ohne Link-/SEO-Wörter.

Es ENTZIEHT keine Garantie (der Entzug läuft von Hand über scripts/garantie.py --entziehen; ein
entfernter Link ist ein Entzugsgrund NACH Hinweis). Es schreibt listings.csv nie direkt, sondern
setzt die geschützte Spalte `garantie_siegel_status` (gefunden | fehlt | unerreichbar:<n>) über
scripts/garantie.py --siegel-status (durch die Sperre). Daran hängt seit 2026-12-18 die Sichtbarkeit
des Website-Links eines Garantie-Betriebs OHNE bezahlten Platz (wiki/framework/siegel-programm.md):
Während die Schonfrist (garantie_siegel_frist, 14 Tage) läuft, bleibt der Link IMMER sichtbar — auch
bei „fehlt"; erst nach Fristablauf entscheidet der Status („gefunden" sichtbar, „fehlt" aus,
„unerreichbar" erst ab 3 Tagen in Folge). „fehlt" heißt: der Link auf die Eintragsseite fehlt.
Ändert sich dadurch für
mindestens einen Betrieb die Link-Sichtbarkeit (auch nur durch Fristablauf), baut das Skript danach
GENAU EINMAL, liefert aus und prüft live; sonst nicht. Es läuft täglich per systemd-User-Timer.

Die vor der Siegel-Regel geführten eigenen Betriebe tragen keine `garantie_siegel_url`; sie sind
ausgenommen und werden als „ohne Siegel-URL (Ausnahme/Altbestand)" nur gezählt, nicht abgerufen.
"""
import argparse
import datetime as dt
import json
import os
import re
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
if HIER not in sys.path:
    sys.path.insert(0, HIER)

import subprocess
import urllib.parse

from verkauf import (truthy, ganzzahl, fehler, finde_verzeichnis, lade_csv,
                     baue, liefere_aus, pruefe_live, sitemap_zahl)
from impressum import hole  # höflicher Abruf mit generischem User-Agent
from garantie import siegel_embed, begleittext_erinnerung, _eintrag_via_node, siegel_anrede
# KV (siegel:<slug>), Cloudflare-Deploy-Token und die Fehlermail teilt sich das Skript mit dem
# Freigabe-Worker: CF_TOKEN aus cloudflare.txt (nie ausgegeben), notify_mail -> Pages-Function
# /api/notify. Ohne Token bleibt die KV stumm und es wird nicht ausgeliefert.
try:
    from freigabe_worker import kv_put, jetzt, redact as redact_safe, CF_TOKEN, notify_mail, setze_signal
except Exception:  # pragma: no cover
    kv_put = None
    CF_TOKEN = ""
    def jetzt():
        return dt.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
    def redact_safe(s):
        return s or ""
    def notify_mail(betreff, text):
        return False
    def setze_signal(name):
        return None

REPO = os.path.dirname(HIER)
GARANTIE_PY = os.path.join(HIER, "garantie.py")
G_FLAG = "geprueft"
G_JAHR = "geprueft_jahr"
G_SIEGEL = "garantie_siegel_url"
G_FRIST = "garantie_siegel_frist"
G_STATUS = "garantie_siegel_status"


def _hinweis_block(verzeichnis, domain, row, jahr):
    """Fertiger neutraler Hinweistext an den Betrieb plus Siegel-Code, eingerückt zum Kopieren.
    Anrede wie im Versand-Export (siegel_anrede): „Hallo Herr/Frau <Nachname>," bzw. „Hallo zusammen,"."""
    slug = row.get("slug", "")
    eintrag_url, _name = _eintrag_via_node(verzeichnis, slug)
    code = siegel_embed(domain, slug, eintrag_url, jahr)
    text = begleittext_erinnerung(domain, siegel_anrede(verzeichnis, row))
    zeilen = ["", "    Hinweistext an den Betrieb (zum Kopieren):", ""]
    zeilen += ["    " + z if z else "" for z in text.splitlines()]
    zeilen += ["", "    Siegel-Code (anbei):", "    " + code, ""]
    return "\n".join(zeilen)


def siegel_marker(roh_html, domain, slug):
    """(hat_link, hat_bild) der amtlichen Siegel-Einbindung dieses Betriebs.

      - hat_link: ein href auf unsere Domain, dessen Pfad den Slug enthält (…/firma/…/<slug>/)
      - hat_bild: ein Siegelbild aus unserem /siegel/<slug>.webp bzw. /siegel/<slug>.png
    Maßgeblich für den Status ist seit 2026-12-20 allein hat_link; hat_bild ist nur ein Hinweis
    (der Betrieb darf das Bild auch selbst hosten, dann ist hat_bild false, der Link zählt trotzdem).
    """
    if not roh_html:
        return (False, False)
    dom = re.escape(domain)
    sl = re.escape(slug)
    href_auf_eintrag = re.compile(
        r"""href\s*=\s*["']https?://(?:www\.)?""" + dom + r"""[^"']*""" + sl + r"""[^"']*["']""",
        re.I)
    bild = re.compile(r"/siegel/" + sl + r"\.(?:webp|png)", re.I)
    return (bool(href_auf_eintrag.search(roh_html)), bool(bild.search(roh_html)))


def crawl_siegel(start, dir_domain, slug, max_fetch, pause):
    """Durchsucht die Website des Betriebs (Startseite + verlinkte Unterseiten derselben Domain,
    höchstens max_fetch Abrufe) nach einem Link auf die Eintragsseite (hat_link).

    Gibt (gefunden, seite_url, hat_bild, abrufe). seite_url ist die Seite, auf der der Link steht."""
    start = start.strip()
    if start and not start.startswith("http"):
        start = "https://" + start
    pu0 = urllib.parse.urlparse(start)
    biz_host = pu0.netloc.replace("www.", "")
    if not biz_host:
        return (False, "", False, 0)
    seen, queue, abrufe = set(), [start], 0
    while queue and abrufe < max_fetch:
        u = queue.pop(0)
        if u in seen:
            continue
        seen.add(u)
        roh, final = hole(u, pause)
        abrufe += 1
        if roh is None:
            continue
        hat_link, hat_bild = siegel_marker(roh, dir_domain, slug)
        if hat_link:
            return (True, final or u, hat_bild, abrufe)
        # weitere Unterseiten DERSELBEN Domain einreihen (BFS, bis max_fetch)
        for m in re.finditer(r"""href\s*=\s*["']([^"'#]+)""", roh, re.I):
            v = urllib.parse.urljoin(u, m.group(1))
            pv = urllib.parse.urlparse(v)
            if pv.scheme in ("http", "https") and pv.netloc.replace("www.", "") == biz_host \
                    and v not in seen and v not in queue:
                queue.append(v)
    return (False, "", False, abrufe)


def frist_status(frist_iso, heute):
    """'offen' (vor der Frist) | 'erinnerung' (ab 14 Tagen = Fristdatum) | 'entzug_vorschlag'
    (ab 21 Tagen = Fristdatum + 7). None, wenn das Datum nicht lesbar ist."""
    try:
        frist = dt.date.fromisoformat(str(frist_iso).strip()[:10])
    except Exception:
        return None
    if heute >= frist + dt.timedelta(days=7):
        return "entzug_vorschlag"
    if heute >= frist:
        return "erinnerung"
    return "offen"


def kv_siegel(slug, status, **extra):
    """Schreibt siegel:<slug> in KV (nur wenn Token vorhanden); nie ein Fehler, der den Lauf stoppt."""
    if not kv_put:
        return
    try:
        kv_put("siegel:" + slug, json.dumps({"slug": slug, "status": status, "zeit": jetzt(), **extra},
                                            ensure_ascii=False))
        setze_signal("ergebnis")  # dieser Server hat ein siegel:-Ergebnis geschrieben
    except Exception as e:
        print(f"  (KV siegel:{slug} nicht geschrieben: {e})")


def setze_siegel_url(slug, seite):
    """Setzt garantie_siegel_url per garantie.py --aendern OHNE Neubau (ändert nur die CSV-Spalte)."""
    r = subprocess.run([sys.executable, GARANTIE_PY, "--slug", slug, "--aendern",
                        "--siegel-url", seite, "--kein-bauen"],
                       cwd=REPO, capture_output=True, text=True)
    return r.returncode == 0, (r.stdout + r.stderr)


def setze_status(slug, wert):
    """Setzt garantie_siegel_status per garantie.py --siegel-status OHNE Neubau (einziger erlaubter
    Weg, die Spalte zu schreiben — über die Sperre, nicht direkt in die CSV)."""
    r = subprocess.run([sys.executable, GARANTIE_PY, "--slug", slug, "--siegel-status", wert, "--kein-bauen"],
                       cwd=REPO, capture_output=True, text=True)
    return r.returncode == 0, (r.stdout + r.stderr)


def naechster_unerreichbar(alt_status):
    """Zählt den Tage-in-Folge-Zähler hoch: 'unerreichbar:<n>' -> 'unerreichbar:<n+1>', sonst
    'unerreichbar:1'. So wird erst ab 3 Tagen in Folge ausgeblendet (load.mjs)."""
    m = re.match(r"^unerreichbar:(\d+)$", (alt_status or "").strip())
    n = int(m.group(1)) + 1 if m else 1
    return f"unerreichbar:{n}"


def link_sichtbar_garantie(row, status, heute_iso):
    """DIESELBE Regel wie garantieLinkSichtbar() in site/src/lib/load.mjs (beide müssen übereinstimmen,
    seit 2026-12-20): Maßgeblich ist der Link auf die Eintragsseite. Während die Schonfrist läuft, ist
    der Link IMMER sichtbar — auch bei 'fehlt'. Erst nach Fristablauf entscheidet der Status: 'gefunden'
    (Link steht) sichtbar, 'fehlt' (Link fehlt) aus, 'unerreichbar:<n>' erst ab n>=3 aus. Altbestand
    (ohne URL und Frist) ist ausgenommen."""
    url = (row.get(G_SIEGEL) or "").strip()
    frist = (row.get(G_FRIST) or "").strip()
    if not url and not frist:
        return True
    frist_aktiv = bool(frist) and heute_iso < frist
    if frist_aktiv:
        return True                       # Schonfrist läuft -> immer sichtbar, auch bei 'fehlt'
    status = (status or "").strip()
    if status == "gefunden":
        return True
    if status == "fehlt":
        return False
    if status.startswith("unerreichbar"):
        try:
            n = int(status.split(":")[1])
        except (IndexError, ValueError):
            n = 0
        return n < 3
    return False


def link_sichtbar_voll(row, status, heute_iso):
    """Ob der Website-Link insgesamt sichtbar ist (für KV link_sichtbar und den Snapshot): link_follow
    oder ein sichtbarer Garantie-Link oder ein bezahlter Platz. Spiegelt websiteRel in load.mjs."""
    if truthy(row.get("link_follow")):
        return True
    if truthy(row.get(G_FLAG)) and link_sichtbar_garantie(row, status, heute_iso):
        return True
    paid = truthy(row.get("premium")) or bool((row.get("featured") or "").strip()) or ganzzahl(row.get("best_of_rank")) > 0
    return bool(paid)


def main():
    ap = argparse.ArgumentParser(
        description="Festpreis-Garantie: Siegel-Einbindung auf den Websites prüfen (nur melden).\n"
                    "Fehlt Link oder Bild, wird zusätzlich ein fertiger neutraler Hinweistext an den "
                    "Betrieb samt vollständigem Siegel-Code ausgegeben (ohne Link-/SEO-Wörter).",
        formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--slug", help="nur diesen Eintrag prüfen (exakt oder eindeutiger Teil)")
    ap.add_argument("--nur-fehler", dest="nur_fehler", action="store_true",
                    help="nur Betriebe mit Problem zeigen (Link fehlt oder Seite nicht erreichbar)")
    ap.add_argument("--limit", type=int, help="höchstens so viele abrufen (Probelauf)")
    ap.add_argument("--pause", type=float, default=2.0, help="Pause je Abruf in Sekunden (Vorgabe 2)")
    ap.add_argument("--kein-crawl", dest="kein_crawl", action="store_true",
                    help="die Frist-Betriebe (ohne Siegel-URL, mit Frist) NICHT auf der Website suchen")
    ap.add_argument("--max-crawl", dest="max_crawl", type=int, default=20,
                    help="höchstens so viele Abrufe je Betrieb beim Durchsuchen der Website (Vorgabe 20)")
    ap.add_argument("--kein-bauen", dest="kein_bauen", action="store_true",
                    help="am Ende NICHT bauen/ausliefern, auch wenn sich die Link-Sichtbarkeit ändert (Test)")
    ap.add_argument("--verzeichnis", help="Build-Verzeichnis (Vorgabe: einziges unter output/*/site/)")
    a = ap.parse_args()

    verzeichnis = finde_verzeichnis(a.verzeichnis)
    csv_pfad = os.path.join(verzeichnis, "site", "src", "data", "listings.csv")
    site_json = json.load(open(os.path.join(verzeichnis, "site", "src", "data", "site.json"), encoding="utf-8"))
    domain = site_json.get("domain", "")
    if not domain:
        fehler("Keine Domain in site.json — ohne sie lässt sich der Eintrags-Link nicht erkennen.")

    _, rows = lade_csv(csv_pfad)
    garantie = [r for r in rows if truthy(r.get(G_FLAG))]
    if a.slug:
        garantie = [r for r in garantie if a.slug in r.get("slug", "")]
        if not garantie:
            fehler(f"Kein Betrieb mit Festpreis-Garantie passt auf --slug '{a.slug}'.")

    mit_url = [r for r in garantie if (r.get(G_SIEGEL) or "").strip()]
    ohne_url = [r for r in garantie if not (r.get(G_SIEGEL) or "").strip()]

    heute_iso = dt.date.today().isoformat()
    # Effektiver Siegel-Status je Betrieb NACH diesem Lauf (Ausgang: der gespeicherte Spaltenwert).
    # Daraus leiten wir die Link-Sichtbarkeit ab; ändert sie sich für irgendeinen Betrieb (auch nur
    # durch Fristablauf), bauen wir am Ende genau einmal.
    status_neu = {r.get("slug", ""): (r.get(G_STATUS) or "").strip() for r in garantie}

    print(f"Festpreis-Garantie gesamt: {len(garantie)}  |  mit Siegel-URL: {len(mit_url)}  |  "
          f"ohne Siegel-URL (Ausnahme/Altbestand): {len(ohne_url)}")
    # ---- 1) Betriebe MIT gesetzter Siegel-URL: genau diese Seite prüfen (Link + Bild) ----
    gefunden = fehlt = unerreichbar = 0
    if mit_url:
        ziel = mit_url[: a.limit] if a.limit else mit_url
        print(f"\nRufe {len(ziel)} Siegel-Seite(n) ab (Pause {a.pause}s) — es wird nur gemeldet, nichts "
              f"geändert:\n")
        for r in ziel:
            slug = r.get("slug", "")
            url = (r.get(G_SIEGEL) or "").strip()
            alt_status = (r.get(G_STATUS) or "").strip()
            roh, final = hole(url, a.pause)
            hat_link = hat_bild = None
            if roh is None:
                neu = naechster_unerreichbar(alt_status)   # Zähler Tage-in-Folge hoch
                status = f"SEITE NICHT ERREICHBAR ({neu.split(':')[1]}. Tag)"
                unerreichbar += 1
            else:
                # Maßgeblich ist der LINK auf die Eintragsseite. Das Bild ist nur ein Hinweis
                # (fehlt es, hat_bild=false in KV); es ändert den Status nicht (seit 2026-12-20).
                hat_link, hat_bild = siegel_marker(roh, domain, slug)
                if hat_link:
                    neu = "gefunden"
                    status = "Siegel-Link gefunden" + ("" if hat_bild else " (Bild nicht erkannt)")
                    gefunden += 1
                else:
                    neu = "fehlt"
                    status = "LINK FEHLT"
                    fehlt += 1
            # Status über die Sperre setzen (nur wenn geändert), in-memory für den Snapshot übernehmen.
            if neu != alt_status:
                ok, ausg = setze_status(slug, neu)
                if not ok:
                    print(f"  (Status-Spalte für {slug} nicht gesetzt: {redact_safe(ausg)[-200:]})")
            r[G_STATUS] = neu
            status_neu[slug] = neu
            sichtbar = link_sichtbar_voll(r, neu, heute_iso)
            extra = {} if hat_bild is None else {"hat_bild": bool(hat_bild)}
            kv_siegel(slug, neu.split(":")[0], seite=url, link_sichtbar=sichtbar, **extra)
            if a.nur_fehler and neu == "gefunden":
                continue
            print(f"  {status:<30} {slug:<40} Link {'sichtbar' if sichtbar else 'PAUSIERT'}")
            # Fehlt der LINK (Seite war erreichbar), den fertigen neutralen Hinweistext samt Siegel-Code
            # mit ausgeben, damit der Betrieb den Link direkt einbinden kann. Fehlt nur das Bild, genügt
            # der kurze Hinweis oben (Status bleibt „gefunden").
            if roh is not None and not hat_link:
                jahr = (r.get(G_JAHR) or "").strip() or str(dt.date.today().year)
                print(_hinweis_block(verzeichnis, domain, r, jahr))
        print(f"\nErgebnis (mit Siegel-URL): {gefunden} mit Eintrags-Link, {fehlt} ohne Link, "
              f"{unerreichbar} nicht erreichbar (von {len(ziel)} geprüft).")
        if fehlt or unerreichbar:
            print("Fehlt der Link auf die Eintragsseite, oder ist die Seite dauerhaft weg, ist das ein "
                  "Entzugsgrund NACH Hinweis an den Betrieb (wiki/framework/siegel-programm.md). Dieses "
                  "Skript entzieht nichts; der Entzug läuft von Hand über: python3 scripts/garantie.py "
                  "--slug <slug> --entziehen")

    # ---- 2) Betriebe OHNE Siegel-URL, aber mit Frist: Website durchsuchen, Frist überwachen ----
    frist_rows = [r for r in ohne_url if (r.get(G_FRIST) or "").strip()]
    alt_rows = [r for r in ohne_url if not (r.get(G_FRIST) or "").strip()]
    heute = dt.date.today()
    if frist_rows:
        ziel2 = frist_rows[: a.limit] if a.limit else frist_rows
        print(f"\n{len(ziel2)} Betrieb(e) mit Siegel-Frist (noch ohne Siegel-URL):"
              + (" — Website wird NICHT durchsucht (--kein-crawl)" if a.kein_crawl else
                 f" Website durchsuchen (höchstens {a.max_crawl} Abrufe je Betrieb)") + "\n")
        for r in ziel2:
            slug = r.get("slug", "")
            frist = (r.get(G_FRIST) or "").strip()
            website = (r.get("website") or "").strip()
            fstatus = frist_status(frist, heute) or "offen"
            seite, bild, abrufe = "", False, 0
            found = False
            if not a.kein_crawl and website:
                found, seite, bild, abrufe = crawl_siegel(website, domain, slug, a.max_crawl, a.pause)
            if found:
                ok, ausgabe = setze_siegel_url(slug, seite)
                r[G_SIEGEL] = seite
                ok2, _ = setze_status(slug, "gefunden")   # ab jetzt zählt die Prüfung, nicht mehr die Frist
                r[G_STATUS] = "gefunden"
                status_neu[slug] = "gefunden"
                vermerk = "garantie_siegel_url gesetzt" if ok else "SETZEN FEHLGESCHLAGEN (von Hand prüfen)"
                sichtbar = link_sichtbar_voll(r, "gefunden", heute_iso)
                kv_siegel(slug, "gefunden", seite=seite, hat_bild=bild, link_sichtbar=sichtbar)
                print(f"  SIEGEL GEFUNDEN  {slug:<40} {seite}")
                print(f"      {vermerk}" + ("" if bild else "; Hinweis: Link da, Bild noch nicht erkannt")
                      + f" ({abrufe} Abrufe)")
                if not ok:
                    print("      " + redact_safe(ausgabe)[-400:])
            else:
                # Noch kein Siegel gefunden: Sichtbarkeit hängt an der Schonfrist. Frist-Status in KV,
                # nie selbst entziehen.
                sichtbar = link_sichtbar_voll(r, status_neu.get(slug, ""), heute_iso)
                kv_siegel(slug, fstatus, frist=frist, abrufe=abrufe, link_sichtbar=sichtbar,
                          website=website or "", gecrawlt=bool(website and not a.kein_crawl))
                label = {"offen": "Frist läuft", "erinnerung": "FRIST ERREICHT → Erinnerung",
                         "entzug_vorschlag": "FRIST+7 → Entzug VORGESCHLAGEN (nie automatisch)"}[fstatus]
                print(f"  {label:<42} {slug:<34} Frist {frist}"
                      + ("" if website else "  (keine Website im Eintrag)"))
                if fstatus == "entzug_vorschlag":
                    print("      Entzug läuft von Hand: python3 scripts/garantie.py --slug "
                          f"{slug} --entziehen")
        print(f"\nFrist-Betriebe: {len(ziel2)} geprüft. Siegel gefunden → URL gesetzt; sonst Frist-Status in "
              "KV (siegel:<slug> = offen | erinnerung | entzug_vorschlag). Entzogen wird NICHTS automatisch.")
    if alt_rows and not a.nur_fehler:
        print(f"\n{len(alt_rows)} Betrieb(e) ohne Siegel-URL und ohne Frist (Ausnahme/Altbestand, ausgenommen):")
        for r in alt_rows:
            print(f"  — {r.get('slug')}")

    # ---- 3) Hat sich für irgendeinen Betrieb die Link-Sichtbarkeit geändert? Dann GENAU EINMAL
    #         bauen, ausliefern, prüfen. Sonst kein Neubau. Vollläufe nur (kein --slug/--limit). ----
    if a.slug or a.limit:
        print("\n(Teillauf mit --slug/--limit: kein Neubau, kein Snapshot-Vergleich.)")
        return

    neu_map = {r.get("slug", ""): link_sichtbar_voll(r, status_neu.get(r.get("slug", ""), ""), heute_iso)
               for r in garantie}
    stand_pfad = os.path.join(verzeichnis, "siegel-link-stand.json")
    try:
        alt_map = json.load(open(stand_pfad, encoding="utf-8"))
    except Exception:
        alt_map = {}

    geaendert = sorted(s for s in set(neu_map) | set(alt_map)
                       if neu_map.get(s) != alt_map.get(s))
    if not geaendert:
        print("\nLink-Sichtbarkeit unverändert — kein Neubau.")
        return

    print(f"\nLink-Sichtbarkeit geändert bei {len(geaendert)} Betrieb(en):")
    for s in geaendert:
        print(f"  {s}: {alt_map.get(s)} → {neu_map.get(s)}")
    if a.kein_bauen:
        print("--kein-bauen gesetzt: NICHT gebaut/ausgeliefert, Snapshot NICHT fortgeschrieben.")
        return

    projekt = os.path.basename(verzeichnis)
    # Deploy-Token wie beim Freigabe-Worker aus cloudflare.txt in die Umgebung legen, damit wrangler
    # (von verkauf.liefere_aus aufgerufen) ihn findet — auch im systemd-Timer ohne Login-Shell.
    if CF_TOKEN:
        os.environ.setdefault("CLOUDFLARE_API_TOKEN", CF_TOKEN)
    if not os.environ.get("CLOUDFLARE_API_TOKEN"):
        grund = "Kein CLOUDFLARE_API_TOKEN (cloudflare.txt) — Auslieferung nicht möglich."
        print("FEHLER:", grund)
        notify_mail("Siegel-Prüfung: Auslieferung nicht möglich",
                    f"{grund}\n\nGeänderte Link-Sichtbarkeit bei: {', '.join(geaendert)}\n")
        sys.exit(1)
    print("\nBaue, liefere aus und prüfe live (genau einmal) ...")
    try:
        baue(verzeichnis)
        liefere_aus(verzeichnis, projekt)
        pruefe_live(verzeichnis, domain, sitemap_zahl(verzeichnis))
    except SystemExit as e:
        # verkauf.baue/liefere_aus/pruefe_live rufen bei Fehler fehler() -> sys.exit(1). Nie still:
        # Fehlermail über /api/notify (wie der Freigabe-Worker), dann weiterreichen.
        notify_mail("Siegel-Prüfung fehlgeschlagen (Build/Deploy/Live-Prüfung)",
                    "Der tägliche siegel_pruefen.py-Lauf konnte den Neubau nach einer Änderung der "
                    "Link-Sichtbarkeit nicht abschließen.\n\n"
                    f"Betroffene Betriebe: {', '.join(geaendert)}\n\n"
                    "Der Snapshot wurde NICHT fortgeschrieben; der nächste Lauf versucht es erneut. "
                    "Details im Log output/<slug>/siegel-pruefen.log.")
        raise
    with open(stand_pfad, "w", encoding="utf-8") as f:
        json.dump(neu_map, f, ensure_ascii=False, indent=0, sort_keys=True)
    print(f"Fertig. Snapshot fortgeschrieben ({stand_pfad}).")


if __name__ == "__main__":
    main()
