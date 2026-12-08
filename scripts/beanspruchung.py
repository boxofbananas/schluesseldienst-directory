#!/usr/bin/env python3
"""Beanspruchungen bestätigen — die Spalte `claimed` setzen, entziehen, auflisten.

Eine von Hand geprüfte Beanspruchung (der Inhaber oder Geschäftsführer hat sich gemeldet und ist
bestätigt: Domain der E-Mail oder Telefonnummer passt, Impressum vorhanden, kein Callcenter) setzt
`claimed` = true in der Build-listings.csv — der alleinigen Wahrheit für die operativen Spalten
(wiki, _listings_guard.py). Der Eintrag zeigt dann sichtbar „Vom Inhaber bestätigt".

    python3 scripts/beanspruchung.py --slug <eintrag-slug> --bestaetigen [--notiz "…"]
    python3 scripts/beanspruchung.py --slug <eintrag-slug> --entziehen [--notiz "…"]
    python3 scripts/beanspruchung.py --liste

Was `claimed` bewirkt und was NICHT: Es setzt nur das sichtbare „Vom Inhaber bestätigt". Es ändert
NICHTS an Index, Platzierung oder Sortierung. Fotos erscheinen erst, wenn der Eintrag `optimized`
ist (bezahlter Platz ODER claimed UND premium), der Website-Link erst mit Festpreis-Garantie oder
bezahltem Platz (templates/astro/src/lib/load.mjs, templates/featured-tiers.md). Eine Beanspruchung
allein bringt also weder Fotos noch Website-Link.

Die BESCHREIBENDEN Angaben eines Betriebs (Adresse, Telefon, Website, Öffnungszeiten, Beschreibung,
Merkmale) ändert dieses Skript NIE. Sie stehen in 03-listings-enriched.csv und gelangen über
scripts/apply_exclusions.py in den Build. Dieses Skript rührt genau EINE Spalte an: `claimed`.

Wie scripts/verkauf.py: Slug exakt oder eindeutiger Teil (nie raten), anhängendes Hauptbuch
(beanspruchung-hauptbuch.csv), die Sperre pruefe_kein_verlust aus _listings_guard.py, danach
bauen, ausliefern, check_live.py. --branch <name> liefert auf einen Vorschau-Zweig aus statt auf
die Produktion; --kein-deploy und --kein-bauen sind nur zum Testen (mit lauter Schlussmeldung).
"""
import argparse
import csv
import os
import subprocess
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
if HIER not in sys.path:
    sys.path.insert(0, HIER)

from _listings_guard import pruefe_kein_verlust
# Geteilte Bausteine aus verkauf.py — nicht doppelt pflegen (so auch siegel_pruefen.py).
from verkauf import (truthy, fehler, finde_verzeichnis, lade_csv, schreibe_csv, finde_zeile,
                     _zeige_treffer, baue, sitemap_zahl, pruefe_live, banner_nicht_ausgeliefert,
                     heute)

CLAIMED = "claimed"

# ---------- Hauptbuch (anhängend) ----------
HB_FELDER = ["datum", "aktion", "eintrag_slug", "notiz"]


def haenge_hauptbuch(pfad, zeile):
    neu = not os.path.isfile(pfad)
    with open(pfad, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=HB_FELDER)
        if neu:
            w.writeheader()
        w.writerow(zeile)


# ---------- Ausliefern (mit optionalem Vorschau-Zweig) ----------
def liefere_aus(verzeichnis, projekt, branch=None):
    site = os.path.join(verzeichnis, "site")
    ziel = f"Zweig {branch}" if branch else "Produktion"
    print(f"  ausliefern (wrangler pages deploy, Projekt {projekt}, {ziel}) ...")
    cmd = ["npx", "wrangler", "pages", "deploy", "dist", f"--project-name={projekt}"]
    if branch:
        cmd += [f"--branch={branch}"]
    r = subprocess.run(cmd, cwd=site, capture_output=True, text=True)
    print((r.stdout + r.stderr).strip().splitlines()[-1] if (r.stdout + r.stderr).strip() else "")
    if r.returncode != 0:
        print(r.stdout[-2000:]); print(r.stderr[-2000:], file=sys.stderr)
        fehler("wrangler pages deploy ist fehlgeschlagen")


def neu_bauen_ausliefern(a, verzeichnis, domain, projekt):
    if a.kein_bauen:
        banner_nicht_ausgeliefert("--kein-bauen gesetzt: weder gebaut noch ausgeliefert.")
        return
    baue(verzeichnis)
    if a.kein_deploy:
        banner_nicht_ausgeliefert("--kein-deploy gesetzt: lokal gebaut, aber nicht ausgeliefert.")
        return
    liefere_aus(verzeichnis, projekt, a.branch)
    # check_live.py prüft die Produktionsdomain. Bei einem Vorschau-Zweig nicht aufrufen
    # (die Vorschau-URL ist nicht die Domain); nur bei einer Produktionsauslieferung.
    if a.branch:
        print(f"  (Vorschau-Zweig {a.branch}: check_live.py übersprungen — es prüft die Produktionsdomain.)")
    else:
        pruefe_live(verzeichnis, domain, sitemap_zahl(verzeichnis))


# ---------- Unterbefehle ----------
def cmd_bestaetigen(a, rows, felder, csv_pfad, hb_pfad, verzeichnis, domain, projekt):
    ziel, teil = finde_zeile(rows, a.slug)
    if ziel is None:
        _zeige_treffer(a.slug, teil)
    stadt = ziel.get("city") or ziel.get("city_slug")
    if truthy(ziel.get(CLAIMED)):
        print(f"{ziel['name']} ({stadt}) ist bereits als vom Inhaber bestätigt markiert. Nichts zu tun.")
        return
    ziel[CLAIMED] = "true"
    # Sperre: nur `claimed` dieses Eintrags darf sich ändern; keine Garantie, kein Platz darf
    # dabei leer werden (_listings_guard.py). leer -> true ist ohnehin kein Verlust.
    pruefe_kein_verlust(rows, csv_pfad, erlaubt={ziel["slug"]: {CLAIMED}}, etikett=csv_pfad)
    schreibe_csv(csv_pfad, felder, rows)
    haenge_hauptbuch(hb_pfad, {"datum": heute(), "aktion": "bestaetigt",
                               "eintrag_slug": ziel["slug"], "notiz": a.notiz or ""})
    print(f"Bestätigt: {ziel['name']} in {stadt} traegt jetzt 'Vom Inhaber bestaetigt' (claimed=true), "
          f"im Hauptbuch festgehalten.")
    neu_bauen_ausliefern(a, verzeichnis, domain, projekt)


def cmd_entziehen(a, rows, felder, csv_pfad, hb_pfad, verzeichnis, domain, projekt):
    ziel, teil = finde_zeile(rows, a.slug)
    if ziel is None:
        _zeige_treffer(a.slug, teil)
    stadt = ziel.get("city") or ziel.get("city_slug")
    if not truthy(ziel.get(CLAIMED)):
        print(f"{ziel['name']} ({stadt}) ist nicht als bestätigt markiert. Nichts zu tun.")
        return
    ziel[CLAIMED] = ""
    # Hier wird claimed bewusst von true -> leer gesetzt; die Sperre muss genau diese eine
    # Spalte dieses Eintrags zulassen, sonst bräche sie beim gewollten Entzug ab.
    pruefe_kein_verlust(rows, csv_pfad, erlaubt={ziel["slug"]: {CLAIMED}}, etikett=csv_pfad)
    schreibe_csv(csv_pfad, felder, rows)
    haenge_hauptbuch(hb_pfad, {"datum": heute(), "aktion": "entzogen",
                               "eintrag_slug": ziel["slug"], "notiz": a.notiz or ""})
    print(f"Entzogen: 'Vom Inhaber bestaetigt' bei {ziel['name']} in {stadt} entfernt (claimed leer), "
          f"im Hauptbuch festgehalten.")
    neu_bauen_ausliefern(a, verzeichnis, domain, projekt)


def cmd_liste(rows):
    best = [r for r in rows if truthy(r.get(CLAIMED))]
    if not best:
        print("Kein Eintrag ist als vom Inhaber bestätigt markiert (claimed).")
        return
    best.sort(key=lambda r: ((r.get("city") or r.get("city_slug") or "").lower(), r["name"]))
    print(f"Als vom Inhaber bestätigt ({len(best)}):\n")
    print(f"  {'Stadt':<20} {'Betrieb':<42} Eintrag")
    print("  " + "-" * 100)
    for r in best:
        stadt = (r.get("city") or r.get("city_slug") or "")[:19]
        betrieb = r["name"][:40]
        print(f"  {stadt:<20} {betrieb:<42} {r['slug']}")


def main():
    import json
    ap = argparse.ArgumentParser(
        description="Beanspruchungen bestätigen: claimed setzen, entziehen, auflisten.",
        formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--slug", help="Slug des Eintrags (exakt oder eindeutiger Teil)")
    ap.add_argument("--bestaetigen", action="store_true", help="claimed=true setzen (geprüfte Beanspruchung)")
    ap.add_argument("--entziehen", action="store_true", help="claimed leeren (Bestätigung zurücknehmen)")
    ap.add_argument("--liste", action="store_true", help="zeigt die als bestätigt markierten Einträge")
    ap.add_argument("--notiz", help="kurze Notiz fürs Hauptbuch (z. B. Prüfgrund)")
    ap.add_argument("--verzeichnis", help="Build-Verzeichnis (Vorgabe: einziges unter output/*/site/)")
    ap.add_argument("--hauptbuch", help="Pfad des Hauptbuchs (Vorgabe: <verzeichnis>/beanspruchung-hauptbuch.csv)")
    ap.add_argument("--projekt", help="Cloudflare-Pages-Projekt (Vorgabe: Verzeichnisname)")
    ap.add_argument("--branch", help="Vorschau-Zweig statt Produktion ausliefern (z. B. vorschau)")
    ap.add_argument("--kein-deploy", dest="kein_deploy", action="store_true", help="nur bauen, nicht ausliefern (Test)")
    ap.add_argument("--kein-bauen", dest="kein_bauen", action="store_true", help="nur CSV/Hauptbuch, nicht bauen (Test)")
    a = ap.parse_args()

    aktionen = sum(bool(x) for x in (a.bestaetigen, a.entziehen, a.liste))
    if aktionen != 1:
        ap.error("genau eine Aktion wählen: --bestaetigen, --entziehen oder --liste")
    if a.liste and a.slug:
        ap.error("--liste steht für sich allein")

    verzeichnis = finde_verzeichnis(a.verzeichnis)
    csv_pfad = os.path.join(verzeichnis, "site", "src", "data", "listings.csv")
    hb_pfad = a.hauptbuch if a.hauptbuch else os.path.join(verzeichnis, "beanspruchung-hauptbuch.csv")
    if a.hauptbuch and not os.path.isabs(hb_pfad):
        hb_pfad = os.path.join(os.path.dirname(HIER), hb_pfad)
    site_json = json.load(open(os.path.join(verzeichnis, "site", "src", "data", "site.json"), encoding="utf-8"))
    domain = site_json.get("domain", "")
    projekt = a.projekt or os.path.basename(verzeichnis)

    felder, rows = lade_csv(csv_pfad)
    if CLAIMED not in felder:
        felder = felder + [CLAIMED]
        for r in rows:
            r.setdefault(CLAIMED, "")

    if a.liste:
        cmd_liste(rows)
        return
    if not a.slug:
        ap.error("--slug ist nötig für --bestaetigen und --entziehen")
    if a.bestaetigen:
        cmd_bestaetigen(a, rows, felder, csv_pfad, hb_pfad, verzeichnis, domain, projekt)
    else:
        cmd_entziehen(a, rows, felder, csv_pfad, hb_pfad, verzeichnis, domain, projekt)


if __name__ == "__main__":
    main()
