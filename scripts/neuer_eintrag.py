#!/usr/bin/env python3
"""Einen neuen Eintrag aufnehmen, der im Google-Abruf fehlt (Aufnahmewunsch), owned=false.

Muster von add_own_listings.py, aber für einen FREMDEN Betrieb (owned=false): ein echter Betrieb,
dessen Echtheit von Hand geprüft ist (Impressum passt zur Einsendung, kein Callcenter), der aber
nicht im Scrape steckt (DataForSEO verfehlt etwa 1 von 20; neue Profile fehlen). Daten NUR aus
Einsendung und – falls vorhanden – Google-Profil, nie erfunden. **Ohne Profil-Bewertung KEINE
Bewertung** (rating/reviews bleiben leer). `claimed` wird hier NICHT gesetzt, sondern danach über
scripts/beanspruchung.py --bestaetigen.

Die Zeile wird an die Ziel-CSV angehängt und an deren Spalten angepasst. Für den vollständigen
Satz einmal auf die Build-listings.csv und einmal auf 03-listings-enriched.csv laufen lassen
(gleiche Argumente → gleicher Slug und gleiche Daten).

    python3 scripts/neuer_eintrag.py <ziel.csv> --out <ziel.csv> \
        --name "…" --strasse "…" --plz 45326 --ort Essen --telefon "0152 …" \
        --website https://… --typ Locksmith --24h \
        --attribut tueroeffnung=true --attribut notdienst_24h=true \
        --beschreibung "…" --quelle einsendung

Strukturfelder (Bundesland, Kürzel, county, Einwohnerzahl, Stadt-Schreibweise/Slug) werden – wenn
die Stadt schon im Verzeichnis ist – aus einer bestehenden Zeile derselben Stadt übernommen, damit
der neue Eintrag genau zur bestehenden Stadt passt. Koordinaten aus Nominatim (echte Adresse),
sonst PLZ-Mittelpunkt. Slug nach konventionen.md, Hauptbuch, Sperre pruefe_kein_verlust.
"""
import argparse
import csv
import datetime as dt
import json
import os
import sys

csv.field_size_limit(10**9)
HIER = os.path.dirname(os.path.abspath(__file__))
if HIER not in sys.path:
    sys.path.insert(0, HIER)

from _listings_guard import pruefe_kein_verlust
from add_own_listings import (slug as mk_slug, norm_domain, geocode_nominatim,
                              lade_plz_koordinaten, lade_plz_tabelle, bundesland_von, PLZ_TABELLE)


def fehler(msg):
    print("ABBRUCH: " + msg, file=sys.stderr)
    sys.exit(1)


def lade_attribut_keys(verzeichnis):
    p = os.path.join(verzeichnis, "03-attributes.json")
    if not os.path.isfile(p):
        return []
    return [a["key"] for a in json.load(open(p, encoding="utf-8"))]


WH_24H = json.dumps({d: [{"open": {"hour": 0, "minute": 0}, "close": {"hour": 24, "minute": 0}}]
                     for d in ["sunday", "monday", "tuesday", "wednesday", "thursday", "friday", "saturday"]})


def main():
    ap = argparse.ArgumentParser(description="Neuen (fremden) Eintrag aufnehmen, owned=false.",
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ziel", help="Ziel-CSV (Build-listings.csv oder 03-listings-enriched.csv)")
    ap.add_argument("--out", required=True, help="Zieldatei (darf dieselbe sein wie ziel)")
    ap.add_argument("--name", required=True)
    ap.add_argument("--strasse", required=True)
    ap.add_argument("--plz", required=True)
    ap.add_argument("--ort", required=True)
    ap.add_argument("--telefon", default="")
    ap.add_argument("--website", default="")
    ap.add_argument("--email", default="")
    ap.add_argument("--bundesland", default="", help="nur nötig, wenn die Stadt neu ist und die PLZ-Tabelle fehlt")
    ap.add_argument("--typ", default="Locksmith")
    ap.add_argument("--24h", dest="h24", action="store_true", help="durchgehend geöffnet, alle sieben Tage")
    ap.add_argument("--oeffnungszeiten", default="", help="working_hours als JSON (falls nicht --24h)")
    ap.add_argument("--attribut", action="append", default=[], metavar="key=wert",
                    help="Merkmal setzen, z. B. tueroeffnung=true (mehrfach). Unbenannte -> 'not enough info'")
    ap.add_argument("--beschreibung", default="")
    ap.add_argument("--quelle", default="einsendung")
    ap.add_argument("--slug", default="", help="Slug erzwingen (sonst aus Name + Stadt)")
    ap.add_argument("--rating", default="", help="nur mit belegter Profil-Bewertung; sonst leer lassen")
    ap.add_argument("--reviews", default="")
    ap.add_argument("--verzeichnis", help="Build-Verzeichnis (Vorgabe: einziges unter output/*/site/)")
    ap.add_argument("--hauptbuch", help="Vorgabe: <verzeichnis>/neueintrag-hauptbuch.csv")
    ap.add_argument("--no-geocode", action="store_true")
    a = ap.parse_args()

    # Verzeichnis für Attribut-Keys und Hauptbuch aus dem Zielpfad ableiten.
    zielabs = os.path.abspath(a.ziel)
    marker = os.sep + "schluesseldienste-deutschland" + os.sep
    verzeichnis = a.verzeichnis or (zielabs[:zielabs.index("site" + os.sep)].rstrip(os.sep)
                                    if "site" + os.sep in zielabs else os.path.dirname(zielabs))
    attr_keys = lade_attribut_keys(verzeichnis)

    if not os.path.isfile(a.ziel):
        fehler(f"{a.ziel} gibt es nicht.")
    with open(a.ziel, encoding="utf-8", newline="") as f:
        rd = csv.DictReader(f)
        spalten = rd.fieldnames or []
        rows = list(rd)
    if not spalten:
        fehler(f"{a.ziel} hat keine Kopfzeile.")

    # Merkmale einlesen.
    attr = {}
    for kv in a.attribut:
        if "=" not in kv:
            fehler(f"--attribut braucht key=wert, nicht '{kv}'")
        k, v = kv.split("=", 1)
        attr[k.strip()] = v.strip()
    unbekannt = [k for k in attr if attr_keys and k not in attr_keys]
    if unbekannt:
        fehler(f"unbekannte Merkmale (nicht in 03-attributes.json): {', '.join(unbekannt)}")

    city_slug = mk_slug(a.ort)
    # Strukturfelder aus einer bestehenden Zeile derselben Stadt übernehmen (wenn vorhanden).
    geschwister = [r for r in rows if (r.get("city_slug") or "") == city_slug]
    if geschwister:
        g = geschwister[0]
        state, state_code = g.get("state", ""), g.get("state_code", "")
        county = g.get("county", "")
        population = g.get("population", "")
        city_name = g.get("city") or a.ort
    else:
        plz_tab = lade_plz_tabelle(PLZ_TABELLE)
        e = {"bundesland": a.bundesland, "plz": a.plz}
        state, state_code = bundesland_von(e, plz_tab)
        if not state_code:
            fehler("Bundesland nicht bestimmbar (Stadt neu): --bundesland angeben.")
        county, population, city_name = "", "", a.ort

    # Slug nach konventionen: Name-Slug, Stadt anhängen, wenn nicht schon enthalten.
    if a.slug:
        s = mk_slug(a.slug)
    else:
        base = mk_slug(a.name)
        s = base if base.endswith("-" + city_slug) or base == city_slug else f"{base}-{city_slug}"
    if any((r.get("slug") or "") == s for r in rows):
        fehler(f"Slug '{s}' gibt es schon in {os.path.relpath(a.ziel)}. Nie überschreiben.")

    # Koordinaten: Nominatim exakt, sonst PLZ-Mittelpunkt.
    lat = lon = prec = ""
    g = None if a.no_geocode else geocode_nominatim(a.strasse, a.plz, a.ort)
    if g:
        lat, lon, prec = f"{g[0]:.6f}", f"{g[1]:.6f}", "exact"
    else:
        pc = lade_plz_koordinaten(PLZ_TABELLE).get(a.plz)
        if pc:
            lat, lon, prec = f"{pc[0]:.5f}", f"{pc[1]:.5f}", "plz"

    working_hours = WH_24H if a.h24 else (a.oeffnungszeiten or "")

    r = {k: "" for k in spalten}
    # Merkmale: gesetzte übernehmen, übrige in der Ziel-CSV auf 'not enough info'.
    for k in attr_keys:
        if k in spalten:
            r[k] = attr.get(k, "not enough info")
    r.update({
        "name": a.name, "phone": a.telefon, "website": a.website, "domain": norm_domain(a.website),
        "street": a.strasse, "postal_code": a.plz, "city": city_name,
        "address": f"{a.strasse}, {a.plz} {city_name}",
        "latitude": lat, "longitude": lon, "geo_precision": prec,
        "state": state, "state_code": state_code, "county": county, "population": population,
        "type": a.typ, "category": a.typ,
        "description": a.beschreibung, "description_enriched": a.beschreibung,
        "business_status": "OPERATIONAL", "verified": "false",
        "rating": a.rating, "reviews": a.reviews,
        "email_1": a.email,
        "last_updated_time": dt.date.today().isoformat() + " 00:00:00 +00:00",
        "source": a.quelle, "working_hours": working_hours,
        "slug": s, "city_slug": city_slug,
        "owned": "false", "thin": "true", "claimed": "",
        "featured": "", "featured_cities": "", "premium": "", "best_of_rank": "",
        "geprueft": "", "geprueft_jahr": "",
    })
    neu = {k: r.get(k, "") for k in spalten}

    alle = rows + [neu]
    # Sperre: der neue Slug ist in der bestehenden CSV nicht vorhanden, bestehende Zeilen bleiben
    # unverändert -> kein operativer Wert geht verloren. Trotzdem prüfen (Mustertreue).
    pruefe_kein_verlust(alle, a.out, etikett=a.out)
    tmp = a.out + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=spalten)
        w.writeheader()
        w.writerows(alle)
    os.replace(tmp, a.out)

    # Hauptbuch.
    hb = a.hauptbuch or os.path.join(verzeichnis, "neueintrag-hauptbuch.csv")
    neu_hb = not os.path.isfile(hb)
    with open(hb, "a", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["datum", "slug", "name", "stadt", "quelle"])
        if neu_hb:
            w.writeheader()
        w.writerow({"datum": dt.date.today().isoformat(), "slug": s, "name": a.name,
                    "stadt": city_name, "quelle": a.quelle})

    gefunden = [k for k in attr_keys if attr.get(k) == "true"]
    print(f"Aufgenommen: {a.name} ({city_name}) -> Slug {s}")
    print(f"  Koordinaten: {prec or 'keine'}  |  Bewertung: {'(leer, keine)' if not a.rating else a.rating}  |  "
          f"owned=false, thin=true, claimed leer (claimed separat über beanspruchung.py)")
    print(f"  Merkmale true: {', '.join(gefunden) or '(keine)'}")
    print(f"  {len(rows)} + 1 = {len(alle)} Zeilen in {os.path.relpath(a.out)}; Hauptbuch {os.path.relpath(hb)}")


if __name__ == "__main__":
    main()
