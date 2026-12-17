#!/usr/bin/env python3
"""Prüft, ob Betriebe mit Festpreis-Garantie das Garantie-Siegel noch eingebunden haben.

Voraussetzung 7 der Festpreis-Garantie (wiki/framework/siegel-programm.md, [[konventionen]]): Der
Betrieb bindet den Garantie-Nachweis — das verlinkte Siegel, das auf seine Eintragsseite führt —
sichtbar auf seiner eigenen Website ein. Die Seite, auf der es stehen soll, hält die Spalte
`garantie_siegel_url` fest (von scripts/garantie.py --erteilen gesetzt).

Dieses Skript ruft je Garantie-Betrieb mit gesetzter `garantie_siegel_url` genau diese Seite ab und
sieht nach, ob die amtliche Einbindung dort steht: BEIDES, ein Link auf die Eintragsseite des Betriebs
UND ein Siegelbild aus `/siegel/` (der zentral ausgelieferten Adresse). Die Einbindung ist
`<a href="…/firma/…/<slug>/"><picture><source srcset="https://<domain>/siegel/<slug>.webp"><img src="https://<domain>/siegel/<slug>.png"></picture></a>`.

    python3 scripts/siegel_pruefen.py                 # alle Garantie-Betriebe prüfen
    python3 scripts/siegel_pruefen.py --slug <slug>   # nur einen
    python3 scripts/siegel_pruefen.py --nur-fehler     # nur Betriebe mit Problem zeigen

Fehlt bei einem Betrieb der Link oder das Bild, gibt das Skript zusätzlich einen fertigen, neutralen
Hinweistext an den Betrieb aus (Sie-Form, Absender „Die Redaktion von <domain>") samt dem
vollständigen Siegel-Code zum erneuten Einbinden — ohne Link-/SEO-Wörter.

Es MELDET NUR. Es entzieht keine Garantie, schreibt listings.csv nicht, baut und liefert nichts aus.
Ein entferntes Siegel ist ein Entzugsgrund nach Hinweis (siegel-programm.md, Abschnitt Entzug) —
der Entzug selbst läuft von Hand über scripts/garantie.py --entziehen.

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

from verkauf import truthy, fehler, finde_verzeichnis, lade_csv
from impressum import hole  # höflicher Abruf mit generischem User-Agent
from garantie import siegel_embed, begleittext_erinnerung, _eintrag_via_node, siegel_anrede
# KV (siegel:<slug>) teilt sich das Skript mit dem Freigabe-Worker; ohne Token bleibt es stumm.
try:
    from freigabe_worker import kv_put, jetzt, redact as redact_safe
except Exception:  # pragma: no cover
    kv_put = None
    def jetzt():
        return dt.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
    def redact_safe(s):
        return s or ""

REPO = os.path.dirname(HIER)
GARANTIE_PY = os.path.join(HIER, "garantie.py")
G_FLAG = "geprueft"
G_JAHR = "geprueft_jahr"
G_SIEGEL = "garantie_siegel_url"
G_FRIST = "garantie_siegel_frist"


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
      - hat_bild: ein Siegelbild aus /siegel/<slug>.webp bzw. /siegel/<slug>.png
    Beides muss stehen; ein Link ohne Bild (oder umgekehrt) ist keine vollständige Einbindung.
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
    except Exception as e:
        print(f"  (KV siegel:{slug} nicht geschrieben: {e})")


def setze_siegel_url(slug, seite):
    """Setzt garantie_siegel_url per garantie.py --aendern OHNE Neubau (ändert nur die CSV-Spalte)."""
    r = subprocess.run([sys.executable, GARANTIE_PY, "--slug", slug, "--aendern",
                        "--siegel-url", seite, "--kein-bauen"],
                       cwd=REPO, capture_output=True, text=True)
    return r.returncode == 0, (r.stdout + r.stderr)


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
            roh, final = hole(url, a.pause)
            if roh is None:
                status = "SEITE NICHT ERREICHBAR"
                unerreichbar += 1
                kv_siegel(slug, "unerreichbar", seite=url)
            else:
                hat_link, hat_bild = siegel_marker(roh, domain, slug)
                if hat_link and hat_bild:
                    status = "Siegel gefunden"
                    gefunden += 1
                    kv_siegel(slug, "gefunden", seite=url)
                else:
                    fehlend = " + ".join(
                        ([] if hat_link else ["LINK"]) + ([] if hat_bild else ["BILD"]))
                    status = f"{fehlend} FEHLT"
                    fehlt += 1
                    kv_siegel(slug, "fehlt", seite=url)
            if a.nur_fehler and status == "Siegel gefunden":
                continue
            print(f"  {status:<22} {slug:<40} {url}")
            # Bei unvollständiger Einbindung (Link oder Bild fehlt, Seite war aber erreichbar) den
            # fertigen Hinweistext samt Siegel-Code mit ausgeben, damit der Betrieb ihn direkt bekommt.
            if roh is not None and not (hat_link and hat_bild):
                jahr = (r.get(G_JAHR) or "").strip() or str(dt.date.today().year)
                print(_hinweis_block(verzeichnis, domain, r, jahr))
        print(f"\nErgebnis (mit Siegel-URL): {gefunden} mit Siegel (Link und Bild), {fehlt} unvollständig, "
              f"{unerreichbar} nicht erreichbar (von {len(ziel)} geprüft).")
        if fehlt or unerreichbar:
            print("Fehlt der Link oder das Bild, oder ist die Seite dauerhaft weg, ist das ein Entzugsgrund NACH "
                  "Hinweis an den Betrieb (wiki/framework/siegel-programm.md). Dieses Skript entzieht "
                  "nichts; der Entzug läuft von Hand über: python3 scripts/garantie.py --slug <slug> "
                  "--entziehen")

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
                vermerk = "garantie_siegel_url gesetzt" if ok else "SETZEN FEHLGESCHLAGEN (von Hand prüfen)"
                kv_siegel(slug, "gefunden", seite=seite, hat_bild=bild)
                print(f"  SIEGEL GEFUNDEN  {slug:<40} {seite}")
                print(f"      {vermerk}" + ("" if bild else "; Hinweis: Link da, Bild noch nicht erkannt")
                      + f" ({abrufe} Abrufe)")
                if not ok:
                    print("      " + redact_safe(ausgabe)[-400:])
            else:
                # Noch kein Siegel gefunden: Frist-Status in KV, nie selbst entziehen.
                kv_siegel(slug, fstatus, frist=frist, abrufe=abrufe,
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


if __name__ == "__main__":
    main()
