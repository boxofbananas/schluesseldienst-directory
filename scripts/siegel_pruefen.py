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

from verkauf import truthy, fehler, finde_verzeichnis, lade_csv
from impressum import hole  # höflicher Abruf mit generischem User-Agent
from garantie import siegel_embed, begleittext_erinnerung, _eintrag_via_node, siegel_anrede

G_FLAG = "geprueft"
G_JAHR = "geprueft_jahr"
G_SIEGEL = "garantie_siegel_url"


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
    if not mit_url:
        print("\nKein Betrieb mit gesetzter Siegel-URL — nichts abzurufen.")
        if ohne_url and not a.nur_fehler:
            for r in ohne_url:
                print(f"  — {r.get('slug'):<44} ohne Siegel-URL (ausgenommen)")
        return

    ziel = mit_url[: a.limit] if a.limit else mit_url
    print(f"\nRufe {len(ziel)} Siegel-Seite(n) ab (Pause {a.pause}s) — es wird nur gemeldet, nichts "
          f"geändert:\n")

    gefunden = fehlt = unerreichbar = 0
    for r in ziel:
        slug = r.get("slug", "")
        url = (r.get(G_SIEGEL) or "").strip()
        roh, final = hole(url, a.pause)
        if roh is None:
            status = "SEITE NICHT ERREICHBAR"
            unerreichbar += 1
        else:
            hat_link, hat_bild = siegel_marker(roh, domain, slug)
            if hat_link and hat_bild:
                status = "Siegel gefunden"
                gefunden += 1
            else:
                fehlend = " + ".join(
                    ([] if hat_link else ["LINK"]) + ([] if hat_bild else ["BILD"]))
                status = f"{fehlend} FEHLT"
                fehlt += 1
        if a.nur_fehler and status == "Siegel gefunden":
            continue
        print(f"  {status:<22} {slug:<40} {url}")
        # Bei unvollständiger Einbindung (Link oder Bild fehlt, Seite war aber erreichbar) den
        # fertigen Hinweistext samt Siegel-Code mit ausgeben, damit der Betrieb ihn direkt bekommt.
        if roh is not None and not (hat_link and hat_bild):
            jahr = (r.get(G_JAHR) or "").strip() or str(dt.date.today().year)
            print(_hinweis_block(verzeichnis, domain, r, jahr))

    print(f"\nErgebnis: {gefunden} mit Siegel (Link und Bild), {fehlt} unvollständig, "
          f"{unerreichbar} nicht erreichbar (von {len(ziel)} geprüft).")
    if fehlt or unerreichbar:
        print("Fehlt der Link oder das Bild, oder ist die Seite dauerhaft weg, ist das ein Entzugsgrund NACH "
              "Hinweis an den Betrieb (wiki/framework/siegel-programm.md). Dieses Skript entzieht "
              "nichts; der Entzug läuft von Hand über: python3 scripts/garantie.py --slug <slug> "
              "--entziehen")


if __name__ == "__main__":
    main()
