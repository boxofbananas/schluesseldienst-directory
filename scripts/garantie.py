#!/usr/bin/env python3
"""Festpreis-Garantie erteilen, ändern, entziehen und auflisten — der Rückweg für Anträge.

Nach einem geprüften Garantie-Antrag setzt Daniel bisher von Hand die Garantie-Spalten in
listings.csv, baut und liefert aus (wiki/framework/siegel-programm.md, [[refresh-and-upkeep]]).
Dieses Skript macht daraus einen Aufruf — nach dem Muster von scripts/verkauf.py, mit dem es die
Infrastruktur (Build-Verzeichnis finden, bauen, ausliefern, check_live.py, Sperre, Testschalter)
teilt.

    # erteilen: alle sechs Preise, Voraussetzung 7 (entweder --siegel-url ODER --frist-siegel),
    # Jahr optional, --bestaetigt nötig
    python3 scripts/garantie.py --slug <slug> --erteilen \\
        --tag 89 --abend 30 --nacht 40 --anfahrt 0 --zylinder 39 --zylinder5mm 3 \\
        --siegel-url https://betrieb.de/ [--jahr 2026] --bestaetigt
    # oder mit Frist statt Siegel-Seite (seit 2026-12-17): Garantie jetzt, Siegel binnen 14 Tagen
    python3 scripts/garantie.py --slug <slug> --erteilen \\
        --tag 89 --abend 30 --nacht 40 --anfahrt 0 --zylinder 39 --zylinder5mm 3 \\
        --frist-siegel 14 --bestaetigt

    # ändern: nur die genannten Preise (der Betrieb muss schon geprueft sein)
    python3 scripts/garantie.py --slug <slug> --aendern --tag 95 --nacht 45

    # entziehen: alle Garantie-Spalten leeren (eine überhöhte Rechnung, abgelaufenes Jahr)
    python3 scripts/garantie.py --slug <slug> --entziehen

    python3 scripts/garantie.py --liste

    # Siegel: Einbaucode (verlinktes Bild) für das zentral ausgelieferte Garantie-Siegel ausgeben
    python3 scripts/garantie.py --slug <slug> --siegel     # Einbaucode (<picture> webp+png) + Begleittext an den Betrieb
    #   Vor der Erteilung zeigt die Adresse das graue Siegel; der Code kann trotzdem schon raus.

Es schreibt NUR die Garantie-Spalten (geprueft, geprueft_jahr, garantie_*); featured/premium/
best_of_rank/link_follow rührt es nie an. Vor dem Schreiben läuft die Sperre aus
scripts/_listings_guard.py.

**Die sieben Voraussetzungen** (wiki/framework/siegel-programm.md) prüft das Skript, soweit sie
aus den Daten lesbar sind, und nennt die, die Daniel von Hand bestätigen muss:
  lesbar  (2) Telefonnummer vorhanden — fehlt sie, Abbruch (die Nummer wird vor Erteilung angerufen)
  lesbar  (4) ab 5 Bewertungen Schnitt ≥ 4,0 — sonst Abbruch; bei weniger als 5 Bewertungen
              entscheiden laut Satzung die übrigen Voraussetzungen, kein Abbruch
  gesetzt (3) die sechs Preise — als Pflichtangaben beim Erteilen
  gesetzt (7) das Garantie-Siegel auf der eigenen Website — beim Erteilen entweder --siegel-url
              (Siegel schon eingebunden) ODER --frist-siegel [TAGE] (Standard 14): dann wird jetzt
              erteilt und garantie_siegel_frist gesetzt; scripts/siegel_pruefen.py hält die Frist
              nach (Erinnerung nach 14, Entzugsvorschlag nach 21 Tagen, nie automatisch)
  von Hand (1) vollständiges Impressum, (5) kein Callcenter ohne Ortsbezug,
              (6) unterschriebenes Serviceversprechen — mit --bestaetigt zu bestätigen
Die vor dieser Regel geführten eigenen Betriebe sind ausgenommen; die Pflicht gilt nur für neue
Erteilungen (sie tragen weder --siegel-url noch eine Frist nach).

Die Schalter --kein-deploy und --kein-bauen sind nur zum Testen; im Normalbetrieb läuft die ganze
Kette (bauen, ausliefern, prüfen) mit derselben lauten Schlussmeldung wie verkauf.py.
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
from verkauf import (
    WURZEL, truthy, ganzzahl, fehler, finde_verzeichnis, lade_csv, schreibe_csv,
    finde_zeile, _zeige_treffer, neu_bauen_ausliefern, heute,
)
from _geschlecht import bestimme_geschlecht, baue_anrede
from kontakt import lade_ansprechpartner, lade_impressum_texte

import datetime as dt
import json

csv.field_size_limit(10**9)

# Die Garantie-Spalten in der Reihenfolge des Datenlayers. NUR diese schreibt das Skript.
G_FLAG = "geprueft"
G_JAHR = "geprueft_jahr"
G_SIEGEL = "garantie_siegel_url"
G_FRIST = "garantie_siegel_frist"   # ISO-Datum: bis dahin muss das Siegel eingebunden sein (Frist-Weg)
PREIS_SPALTEN = [
    ("tag", "garantie_tag", "Grundpreis Türöffnung werktags", True),
    ("abend", "garantie_zuschlag_abend", "Zuschlag abends/Wochenende/Feiertag", False),
    ("nacht", "garantie_zuschlag_nacht", "Zuschlag nachts (0–7 Uhr)", False),
    ("anfahrt", "garantie_anfahrt", "Anfahrt", False),
    ("zylinder", "garantie_zylinder", "Standardzylinder (Material)", False),
    ("zylinder5mm", "garantie_zylinder_5mm", "Aufschlag je 5 mm Mehrlänge", False),
]
GARANTIE_SPALTEN = [G_FLAG, G_JAHR] + [s[1] for s in PREIS_SPALTEN] + [G_SIEGEL, G_FRIST]

HB_FELDER = ["datum", "aktion", "eintrag_slug", "jahr",
             "tag", "abend", "nacht", "anfahrt", "zylinder", "zylinder_5mm", "notiz"]


# ---------- Hauptbuch (anhängen, nie überschreiben) ----------
def lade_hauptbuch(pfad):
    if not os.path.isfile(pfad):
        return []
    with open(pfad, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def haenge_hauptbuch(pfad, zeile):
    neu = not os.path.isfile(pfad)
    with open(pfad, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=HB_FELDER)
        if neu:
            w.writeheader()
        w.writerow(zeile)


def seit_wann(hb, slug):
    """Datum der jüngsten Erteilung ohne späteren Entzug, sonst None."""
    letzte = None
    for z in hb:
        if z.get("eintrag_slug") == slug:
            letzte = z
    if letzte and letzte.get("aktion") in ("erteilt", "geaendert"):
        # jüngste Erteilung suchen (nicht geaendert)
        for z in reversed(hb):
            if z.get("eintrag_slug") == slug and z.get("aktion") == "erteilt":
                return z.get("datum")
    return None


# ---------- Preis-Flags ----------
def preis_wert(flagname, roh):
    """'89' / '89,00' -> '89' (ganzzahlig wie im Datenlayer). None bleibt None (nicht gesetzt)."""
    if roh is None:
        return None
    s = str(roh).strip()
    if s == "":
        return None
    try:
        return str(int(round(float(s.replace(",", ".")))))
    except ValueError:
        fehler(f"--{flagname} '{roh}' ist keine Zahl. Preise in Euro, ganzzahlig (z. B. 89).")


def siegel_url_wert(roh):
    """Prüft --siegel-url: eine http(s)-Adresse. None/'' -> None (nicht gesetzt)."""
    if roh is None:
        return None
    s = str(roh).strip()
    if s == "":
        return None
    if not (s.startswith("http://") or s.startswith("https://")):
        fehler(f"--siegel-url '{roh}' ist keine Web-Adresse. Erwartet die Seite, auf der das "
               f"Siegel steht, mit http:// oder https:// (z. B. https://betrieb.de/).")
    return s


# ---------- Vorprüfung der sechs Voraussetzungen ----------
def vorpruefung(r):
    """Gibt (harte_fehler[list], manuell[list], hinweise[list]). Harte Fehler => Abbruch."""
    harte, manuell, hinweise = [], [], []

    # (2) Telefonnummer vorhanden — lesbar
    if (r.get("phone") or "").strip():
        hinweise.append("(2) Telefonnummer vorhanden — automatisch geprüft; bei Rückfragen melden (kein Pflicht-Anruf mehr).")
    else:
        harte.append("(2) Keine Telefonnummer im Eintrag. Ohne Nummer nicht erteilbar.")

    # (4) Bewertungen — lesbar, aber kein Riegel bei weniger als 5
    reviews = ganzzahl(r.get("reviews"))
    try:
        rating = float(str(r.get("rating") or "").strip().replace(",", ".")) if (r.get("rating") or "").strip() else None
    except ValueError:
        rating = None
    if reviews >= 5:
        if rating is None:
            manuell.append("(4) 5+ Bewertungen, aber kein Schnitt lesbar — Schnitt ≥ 4,0 von Hand prüfen.")
        elif rating < 4.0:
            harte.append(f"(4) {reviews} Bewertungen bei Schnitt {rating:.1f} < 4,0. Ab 5 Bewertungen ist 4,0 Pflicht.")
        else:
            hinweise.append(f"(4) {reviews} Bewertungen, Schnitt {rating:.1f} ≥ 4,0 — erfüllt.")
    else:
        hinweise.append(f"(4) nur {reviews} Bewertung(en): kein Riegel; die übrigen Voraussetzungen entscheiden (Satzung).")

    # (1)(5)(6) nicht aus den Daten lesbar
    manuell.append("(1) Vollständiges Impressum auf der eigenen Website — von Hand prüfen.")
    callcenter_hinweis = ""
    if truthy(r.get("area_service")) or not (r.get("street") or "").strip():
        callcenter_hinweis = " (Hinweis: Eintrag ohne feste Anschrift / Flächenbedienung — besonders auf Callcenter prüfen.)"
    manuell.append("(5) Keine Weiterleitung an ein Callcenter ohne Ortsbezug — von Hand prüfen." + callcenter_hinweis)
    manuell.append("(6) Unterschriebenes Serviceversprechen (fünf Zusagen) — von Hand prüfen.")

    # (7) Garantie-Siegel: entweder Seite gesetzt (--siegel-url) oder per Frist (--frist-siegel).
    if (r.get(G_SIEGEL) or "").strip():
        hinweise.append(f"(7) Siegel-Seite gesetzt ({r.get(G_SIEGEL)}) — auf Einbindung prüfen (siegel_pruefen.py).")
    elif (r.get(G_FRIST) or "").strip():
        hinweise.append(f"(7) Siegel-Frist bis {r.get(G_FRIST)} — Einbindung wird nachgehalten (siegel_pruefen.py).")
    else:
        manuell.append("(7) Garantie-Siegel: --siegel-url <Seite mit Siegel> ODER --frist-siegel [TAGE] (Standard 14).")
    return harte, manuell, hinweise


def zeige_vorpruefung(r, harte, manuell, hinweise):
    print(f"\nVorprüfung {r['name']} ({r['slug']}, {r.get('city') or r.get('city_slug')}):")
    for h in hinweise:
        print("  ok     " + h)
    for m in manuell:
        print("  HAND   " + m)
    for h in harte:
        print("  FEHLER " + h)


# ---------- Unterbefehle ----------
def cmd_liste(rows, hb):
    g = [r for r in rows if truthy(r.get(G_FLAG))]
    if not g:
        print("Keine Festpreis-Garantie gesetzt.")
        return
    g.sort(key=lambda r: ((r.get("city") or r.get("city_slug") or "").lower(), r["slug"]))
    print(f"Festpreis-Garantie ({len(g)}):\n")
    print(f"  {'Stadt':<16} {'Betrieb':<34} {'Jahr':<5} {'Tag':>4} {'Ab':>4} {'Na':>4} {'Anf':>4} {'Zyl':>4} {'5mm':>4}  seit")
    print("  " + "-" * 104)
    for r in g:
        stadt = (r.get("city") or r.get("city_slug") or "")[:15]
        betrieb = r["name"][:33]
        seit = seit_wann(hb, r["slug"]) or "unbekannt"
        print(f"  {stadt:<16} {betrieb:<34} {(r.get(G_JAHR) or ''):<5} "
              f"{(r.get('garantie_tag') or ''):>4} {(r.get('garantie_zuschlag_abend') or ''):>4} "
              f"{(r.get('garantie_zuschlag_nacht') or ''):>4} {(r.get('garantie_anfahrt') or ''):>4} "
              f"{(r.get('garantie_zylinder') or ''):>4} {(r.get('garantie_zylinder_5mm') or ''):>4}  {seit}")


def cmd_erteilen(a, rows, felder, csv_pfad, hb, hb_pfad, verzeichnis, domain, projekt):
    ziel, teil = finde_zeile(rows, a.slug)
    if ziel is None:
        _zeige_treffer(a.slug, teil)
    stadt = ziel.get("city") or ziel.get("city_slug")

    if truthy(ziel.get(G_FLAG)):
        fehler(f"{ziel['name']} hat in {stadt} schon die Festpreis-Garantie (Jahr {ziel.get(G_JAHR)}). "
               f"Preise ändern mit --aendern, zurücknehmen mit --entziehen.")

    # Alle sechs Preise sind beim Erteilen Pflicht (Voraussetzung 3).
    werte = {}
    fehlend = []
    for flag, spalte, _, _ in PREIS_SPALTEN:
        w = preis_wert(flag, getattr(a, flag))
        if w is None:
            fehlend.append("--" + flag)
        werte[spalte] = w
    if fehlend:
        fehler("Beim Erteilen sind alle sechs Preise Pflicht (Voraussetzung 3). Es fehlen: "
               + ", ".join(fehlend) + ".")
    if ganzzahl(werte["garantie_tag"]) <= 0:
        fehler("Der Grundpreis (--tag) muss größer als 0 sein.")
    # Zweite Sicherung zur Regel „angezeigte Garantie nie unter dem echten Preis": das Nachtfenster
    # 0–7 Uhr gilt auch am Wochenende, der angezeigte Nachtpreis (Grundpreis + Nacht-Zuschlag) darf nie
    # unter dem Wochenend-/Abendpreis (Grundpreis + Abend-Zuschlag) liegen. Darum Nacht ≥ Abend.
    if ganzzahl(werte["garantie_zuschlag_nacht"]) < ganzzahl(werte["garantie_zuschlag_abend"]):
        fehler(f"Der Nacht-Zuschlag (--nacht {werte['garantie_zuschlag_nacht']} €) ist kleiner als der "
               f"Abend-/Wochenend-Zuschlag (--abend {werte['garantie_zuschlag_abend']} €). Das Nachtfenster "
               f"0–7 Uhr gilt auch am Wochenende; der angezeigte Nachtpreis läge sonst unter dem "
               f"Wochenendpreis. Setze --nacht mindestens auf {werte['garantie_zuschlag_abend']}. "
               f"Es wurde nichts geschrieben.")

    # Voraussetzung 7 (seit 2026-12-17): entweder die Siegel-Seite jetzt (--siegel-url, Siegel schon
    # eingebunden) ODER eine Frist (--frist-siegel, Standard 14 Tage) — dann wird die Garantie jetzt
    # erteilt und das Siegel muss binnen der Frist eingebunden werden (siegel_pruefen.py hält es nach).
    siegel = siegel_url_wert(a.siegel_url)
    frist_text = ""
    if siegel is not None:
        ziel[G_SIEGEL] = siegel
        ziel[G_FRIST] = ""
    elif a.frist_siegel is not None:
        frist_datum = (dt.date.today() + dt.timedelta(days=a.frist_siegel)).isoformat()
        ziel[G_SIEGEL] = ""
        ziel[G_FRIST] = frist_datum
        frist_text = (f" Siegel-Frist bis {frist_datum} ({a.frist_siegel} Tage) — das Siegel muss bis "
                      f"dahin eingebunden sein, sonst Erinnerung (14 Tage) bzw. Entzugsvorschlag (21 Tage).")
    else:
        fehler("Beim Erteilen ist Voraussetzung 7 nötig: entweder --siegel-url <Seite mit Siegel> "
               "ODER --frist-siegel [TAGE] (Standard 14) für die Einbindung binnen Frist. "
               "Es wurde nichts geschrieben.")

    harte, manuell, hinweise = vorpruefung(ziel)
    zeige_vorpruefung(ziel, harte, manuell, hinweise)
    if harte:
        fehler("Eine lesbare Voraussetzung ist nicht erfüllt (siehe FEHLER oben). Es wurde nichts geschrieben.")
    if not a.bestaetigt:
        fehler("Die mit HAND markierten Voraussetzungen (1, 5, 6) sind nicht aus den Daten lesbar. "
               "Bestätige sie nach der Prüfung mit --bestaetigt und ruf den Befehl erneut auf. "
               "Es wurde nichts geschrieben.")

    jahr = a.jahr or dt.date.today().year
    ziel[G_FLAG] = "true"
    ziel[G_JAHR] = str(jahr)
    for spalte, w in werte.items():
        ziel[spalte] = w
    pruefe_kein_verlust(rows, csv_pfad, erlaubt={ziel["slug"]: set(GARANTIE_SPALTEN)}, etikett=csv_pfad)
    schreibe_csv(csv_pfad, felder, rows)
    haenge_hauptbuch(hb_pfad, _hb_zeile("erteilt", ziel, jahr, a.notiz))
    print(f"\nErteilt: Festpreis-Garantie {jahr} an {ziel['name']} in {stadt}. "
          f"Türöffnung ab {werte['garantie_tag']} €. Im Hauptbuch festgehalten.{frist_text}")
    neu_bauen_ausliefern(a, verzeichnis, domain, projekt)


def cmd_aendern(a, rows, felder, csv_pfad, hb, hb_pfad, verzeichnis, domain, projekt):
    ziel, teil = finde_zeile(rows, a.slug)
    if ziel is None:
        _zeige_treffer(a.slug, teil)
    stadt = ziel.get("city") or ziel.get("city_slug")
    if not truthy(ziel.get(G_FLAG)):
        fehler(f"{ziel['name']} hat in {stadt} keine Festpreis-Garantie. Zuerst --erteilen.")

    geaendert = []
    for flag, spalte, label, _ in PREIS_SPALTEN:
        w = preis_wert(flag, getattr(a, flag))
        if w is not None and w != (ziel.get(spalte) or ""):
            geaendert.append(f"{label}: {ziel.get(spalte) or '—'} → {w} €")
            ziel[spalte] = w
    if a.jahr and str(a.jahr) != (ziel.get(G_JAHR) or ""):
        geaendert.append(f"Jahr: {ziel.get(G_JAHR) or '—'} → {a.jahr}")
        ziel[G_JAHR] = str(a.jahr)
    neu_siegel = siegel_url_wert(a.siegel_url)
    if neu_siegel is not None and neu_siegel != (ziel.get(G_SIEGEL) or ""):
        geaendert.append(f"Siegel-Seite: {ziel.get(G_SIEGEL) or '—'} → {neu_siegel}")
        ziel[G_SIEGEL] = neu_siegel
    if ganzzahl(ziel["garantie_tag"]) <= 0:
        fehler("Der Grundpreis (garantie_tag) muss größer als 0 bleiben.")
    if not geaendert:
        print(f"{ziel['name']} in {stadt}: keine Preise geändert (nichts angegeben oder gleich geblieben).")
        return
    # Ändern leert keine Spalte (nur gefüllt -> anderer Wert), die Sperre löst nicht aus; der
    # erlaubte Satz deckt es dennoch ab.
    pruefe_kein_verlust(rows, csv_pfad, erlaubt={ziel["slug"]: set(GARANTIE_SPALTEN)}, etikett=csv_pfad)
    schreibe_csv(csv_pfad, felder, rows)
    haenge_hauptbuch(hb_pfad, _hb_zeile("geaendert", ziel, ganzzahl(ziel.get(G_JAHR)), a.notiz))
    print(f"Geändert bei {ziel['name']} in {stadt}:\n  " + "\n  ".join(geaendert))
    neu_bauen_ausliefern(a, verzeichnis, domain, projekt)


def cmd_entziehen(a, rows, felder, csv_pfad, hb, hb_pfad, verzeichnis, domain, projekt):
    ziel, teil = finde_zeile(rows, a.slug)
    if ziel is None:
        _zeige_treffer(a.slug, teil)
    stadt = ziel.get("city") or ziel.get("city_slug")
    if not truthy(ziel.get(G_FLAG)):
        print(f"{ziel['name']} in {stadt} hat keine Festpreis-Garantie. Nichts zu tun.")
        return
    jahr = ganzzahl(ziel.get(G_JAHR))
    for spalte in GARANTIE_SPALTEN:
        ziel[spalte] = ""
    # Entziehen leert absichtlich die Garantie-Spalten DIESES Eintrags; alles andere (Premium,
    # Buchung, link_follow, jede fremde Garantie) muss unverändert bleiben.
    pruefe_kein_verlust(rows, csv_pfad, erlaubt={ziel["slug"]: set(GARANTIE_SPALTEN)}, etikett=csv_pfad)
    schreibe_csv(csv_pfad, felder, rows)
    haenge_hauptbuch(hb_pfad, _hb_zeile("entzogen", ziel, jahr, a.notiz))
    print(f"Entzogen: Festpreis-Garantie bei {ziel['name']} in {stadt}. "
          f"Alle Garantie-Spalten geleert, im Hauptbuch festgehalten.")
    neu_bauen_ausliefern(a, verzeichnis, domain, projekt)


def _eintrag_via_node(verzeichnis, slug):
    """Die echte Eintrags-URL aus der Build-Datenschicht (load.mjs) — inkl. Faltung kleiner Orte.

    Gibt (url, name) oder (None, None), wenn der Slug im Build nicht vorkommt.
    """
    site_dir = os.path.join(verzeichnis, "site")
    js = ("import {loadDirectory} from './src/lib/load.mjs';"
          "const d=loadDirectory();"
          "const l=d.cities.flatMap(c=>c.listings).find(x=>x.slug===process.argv[1]);"
          "if(!l){process.exit(3);}"
          "process.stdout.write(JSON.stringify({url:'https://'+(d.site.domain||'')+l.path,name:l.name}));")
    try:
        p = subprocess.run(["node", "--input-type=module", "-e", js, slug],
                           cwd=site_dir, capture_output=True, text=True,
                           env={**os.environ, "NODE_ENV": "test"}, timeout=180)
    except (FileNotFoundError, subprocess.TimeoutExpired) as e:
        fehler(f"Konnte den Eintrags-Link nicht über node ermitteln: {e}")
    if p.returncode == 3:
        return None, None
    if p.returncode != 0:
        fehler("node/load.mjs ist fehlgeschlagen:\n" + (p.stderr or "")[:800])
    data = json.loads(p.stdout)
    return data["url"], data["name"]


def siegel_embed(domain, slug, eintrag_url, jahr):
    """Der fertige Einbaucode des Garantie-Siegels (<picture> mit WebP + PNG-Rückfall)."""
    webp = f"https://{domain}/siegel/{slug}.webp"
    png = f"https://{domain}/siegel/{slug}.png"
    alt = f"Festpreis-Garantie {jahr}, geprüft von {domain}"
    return (f'<a href="{eintrag_url}">'
            f'<picture><source srcset="{webp}" type="image/webp">'
            f'<img src="{png}" alt="{alt}" width="160" height="160" loading="lazy"></picture></a>')


def siegel_anrede(verzeichnis, row):
    """Dieselbe Versand-Anrede wie `kontakt.py exportieren`: „Hallo Herr/Frau <Nachname>," aus
    kontakt-ansprechpartner.csv (Name) und impressum-cache.json (Geschlecht), nach denselben Regeln
    aus _geschlecht.py — nie raten, im Zweifel „Hallo zusammen,". Fehlt eine der Dateien oder der
    Eintrag darin, bleibt es neutral."""
    ap_pfad = os.path.join(verzeichnis, "kontakt-ansprechpartner.csv")
    ansprech = lade_ansprechpartner(ap_pfad) if os.path.isfile(ap_pfad) else {}
    vn, nn = ansprech.get(row.get("slug", ""), ("", ""))
    imp = lade_impressum_texte(verzeichnis, [row]).get(row.get("slug", ""), "")
    geschlecht, _quelle, _unsicher = bestimme_geschlecht(vn, nn, imp)
    return baue_anrede(vn, nn, geschlecht)


# Begleittexte an den Betrieb (Sie-Form). Bewusst ohne „Link", „Backlink", „Verlinkung" oder „SEO":
# der Betrieb soll das Siegel als Auszeichnung sehen, nicht als Linktausch. Die Anrede ist dieselbe
# wie im Versand-Export (siegel_anrede): „Hallo Herr/Frau <Nachname>," bzw. „Hallo zusammen,".
def begleittext_neu(domain, anrede="Hallo zusammen,"):
    """Kurzer Begleittext, wenn der Betrieb das Siegel neu bekommt."""
    return (
        f"{anrede}\n\n"
        "anbei Ihr Garantie-Siegel. Fügen Sie den Code einfach dort auf Ihrer Website ein, wo das "
        "Siegel erscheinen soll, zum Beispiel auf der Startseite oder im Fußbereich. Das funktioniert "
        "in WordPress, Wix, Jimdo und Co. wie ein eingebettetes Video. Wenn Sie möchten, schicken Sie "
        "den Code Ihrem Webmaster. Das Siegel aktualisiert sich jedes Jahr von selbst.\n\n"
        "Viele Grüße\n"
        f"Die Redaktion von {domain}"
    )


def begleittext_erinnerung(domain, anrede="Hallo zusammen,"):
    """Neutraler Hinweistext, wenn das Siegel auf der Website unvollständig eingebunden ist."""
    return (
        f"{anrede}\n\n"
        "Ihr Garantie-Siegel ist auf Ihrer Website nicht vollständig eingebunden. Bitte verwenden Sie "
        "den vollständigen Siegel-Code (anbei erneut), damit es korrekt angezeigt wird.\n\n"
        "Viele Grüße\n"
        f"Die Redaktion von {domain}"
    )


def cmd_siegel(a, rows, verzeichnis, domain, brand):
    """Gibt den Einbaucode für das zentral ausgelieferte Garantie-Siegel aus, dazu einen fertigen
    Begleittext an den Betrieb (Sie-Form, Absender „Die Redaktion von <domain>").

    Das Siegel kommt zentral unter https://<domain>/siegel/<slug>.webp (mit PNG-Rückfall
    /siegel/<slug>.png): ist die Garantie erteilt, das gültige Siegel, sonst und nach Entzug die
    graue Variante. Der Einbaucode kann schon vor der Erteilung an den Betrieb gegeben werden
    (Henne-Ei: das Siegel muss auf der Website stehen, bevor --erteilen die --siegel-url verlangt);
    bis zur Erteilung zeigt die Adresse das graue Siegel. Kein Preis, kein Firmenname im Bild.
    Es wird nichts geschrieben.
    """
    ziel, teil = finde_zeile(rows, a.slug)
    if ziel is None:
        _zeige_treffer(a.slug, teil)
    erteilt = truthy(ziel.get(G_FLAG))
    jahr = ((ziel.get(G_JAHR) or "").strip() if erteilt else "") or str(a.jahr or dt.date.today().year)
    url, _name = _eintrag_via_node(verzeichnis, ziel["slug"])
    if url is None:
        fehler(f"Kein Eintrag im Build für Slug '{ziel['slug']}' gefunden "
               f"(gefaltet oder ausgeschlossen?). Erst neu bauen.")
    webp = f"https://{domain}/siegel/{ziel['slug']}.webp"
    png = f"https://{domain}/siegel/{ziel['slug']}.png"
    embed = siegel_embed(domain, ziel['slug'], url, jahr)
    print(f"Garantie-Siegel für {ziel['name']} ({ziel['slug']}), Jahr {jahr}"
          + ("" if erteilt else "  [VORSCHAU, Garantie noch nicht erteilt]") + ".")
    print(f"Bild (zentral ausgeliefert): {webp}  (Rückfall {png})")
    print(f"Verlinkt auf die Eintragsseite: {url}")
    if not erteilt:
        print("Hinweis: Garantie noch nicht erteilt — diese Adresse zeigt bis zur Erteilung das graue "
              "Siegel „nicht mehr gültig“. Der Betrieb kann das Bild schon einbinden; nach "
              "--erteilen und Neubau erscheint dort automatisch das gültige Siegel.")
    print("\nEinbaucode (zum Einbinden auf der eigenen Website):\n")
    print(embed)
    print("\n— — — Begleittext an den Betrieb (Sie-Form, zum Kopieren) — — —\n")
    print(begleittext_neu(domain, siegel_anrede(verzeichnis, ziel)))


def _hb_zeile(aktion, r, jahr, notiz):
    return {"datum": heute(), "aktion": aktion, "eintrag_slug": r["slug"], "jahr": str(jahr or ""),
            "tag": r.get("garantie_tag") or "", "abend": r.get("garantie_zuschlag_abend") or "",
            "nacht": r.get("garantie_zuschlag_nacht") or "", "anfahrt": r.get("garantie_anfahrt") or "",
            "zylinder": r.get("garantie_zylinder") or "", "zylinder_5mm": r.get("garantie_zylinder_5mm") or "",
            "notiz": notiz or ""}


def main():
    ap = argparse.ArgumentParser(description="Festpreis-Garantie erteilen, ändern, entziehen, auflisten.",
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--slug", help="Slug des Eintrags (exakt oder eindeutiger Teil)")
    ap.add_argument("--erteilen", action="store_true", help="Garantie neu erteilen (alle sechs Preise, --siegel-url, --bestaetigt)")
    ap.add_argument("--aendern", action="store_true", help="Preise einer bestehenden Garantie ändern")
    ap.add_argument("--entziehen", action="store_true", help="Garantie zurücknehmen (alle Garantie-Spalten leeren)")
    ap.add_argument("--liste", action="store_true", help="zeigt alle Betriebe mit Festpreis-Garantie und ihre Preise")
    ap.add_argument("--siegel", action="store_true",
                    help="gibt den Einbaucode für das zentrale Garantie-Siegel von --slug aus, dazu einen "
                         "fertigen Begleittext an den Betrieb (Sie-Form). Zeigt vor der Erteilung eine "
                         "Vorschau (Adresse zeigt bis dahin das graue Siegel)")
    ap.add_argument("--tag", help="Grundpreis Türöffnung werktags (€, ganzzahlig)")
    ap.add_argument("--abend", help="Zuschlag abends/Wochenende/Feiertag (€)")
    ap.add_argument("--nacht", help="Zuschlag nachts 0–7 Uhr (€)")
    ap.add_argument("--anfahrt", help="Anfahrt (€, 0 erlaubt)")
    ap.add_argument("--zylinder", help="Standardzylinder, Material (€)")
    ap.add_argument("--zylinder5mm", dest="zylinder5mm", help="Aufschlag je 5 mm Mehrlänge (€)")
    ap.add_argument("--siegel-url", dest="siegel_url",
                    help="Seite, auf der das Garantie-Siegel eingebunden ist (http/https). "
                         "Beim --erteilen entweder dies ODER --frist-siegel (Voraussetzung 7), bei --aendern optional.")
    ap.add_argument("--frist-siegel", dest="frist_siegel", nargs="?", const=14, type=int, default=None,
                    metavar="TAGE",
                    help="Erteilen ohne --siegel-url: Garantie jetzt erteilen, Siegel binnen TAGE (Standard 14) "
                         "einbinden; setzt garantie_siegel_frist auf das Fristdatum. siegel_pruefen.py hält die "
                         "Einbindung nach (Erinnerung nach 14, Entzugsvorschlag nach 21 Tagen, nie automatisch).")
    ap.add_argument("--jahr", type=int, help="Prüfjahr (Vorgabe: laufendes Jahr)")
    ap.add_argument("--bestaetigt", action="store_true",
                    help="bestätigt die von Hand geprüften Voraussetzungen (1 Impressum, 5 kein Callcenter, 6 Serviceversprechen)")
    ap.add_argument("--notiz", help="Notiz fürs Hauptbuch")
    ap.add_argument("--verzeichnis", help="Build-Verzeichnis (Vorgabe: einziges unter output/*/site/)")
    ap.add_argument("--hauptbuch", help="Pfad des Garantie-Hauptbuchs (Vorgabe: <verzeichnis>/garantie-hauptbuch.csv)")
    ap.add_argument("--projekt", help="Cloudflare-Pages-Projekt (Vorgabe: Verzeichnisname)")
    ap.add_argument("--kein-deploy", dest="kein_deploy", action="store_true", help="nur bauen, nicht ausliefern (Test)")
    ap.add_argument("--kein-bauen", dest="kein_bauen", action="store_true", help="nur CSV/Hauptbuch, nicht bauen (Test)")
    a = ap.parse_args()

    aktionen = [a.erteilen, a.aendern, a.entziehen, a.liste, a.siegel]
    if sum(bool(x) for x in aktionen) != 1:
        ap.error("genau eine Aktion wählen: --erteilen, --aendern, --entziehen, --liste oder --siegel")
    if a.liste and a.slug:
        ap.error("--liste steht für sich allein")

    verzeichnis = finde_verzeichnis(a.verzeichnis)
    csv_pfad = os.path.join(verzeichnis, "site", "src", "data", "listings.csv")
    hb_pfad = a.hauptbuch if a.hauptbuch else os.path.join(verzeichnis, "garantie-hauptbuch.csv")
    if a.hauptbuch and not os.path.isabs(hb_pfad):
        hb_pfad = os.path.join(WURZEL, hb_pfad)
    site_json = json.load(open(os.path.join(verzeichnis, "site", "src", "data", "site.json"), encoding="utf-8"))
    domain = site_json.get("domain", "")
    brand = (site_json.get("brand") or site_json.get("name") or "").strip()
    projekt = a.projekt or os.path.basename(verzeichnis)

    felder, rows = lade_csv(csv_pfad)
    # Fehlende Garantie-Spalten ergänzen (Schema-Sicherheit), damit DictWriter nicht scheitert.
    for c in GARANTIE_SPALTEN:
        if c not in felder:
            felder = felder + [c]
            for r in rows:
                r.setdefault(c, "")
    hb = lade_hauptbuch(hb_pfad)

    if a.liste:
        cmd_liste(rows, hb)
        return
    if not a.slug:
        ap.error("--slug ist nötig für --erteilen, --aendern, --entziehen und --siegel")
    if a.siegel:
        cmd_siegel(a, rows, verzeichnis, domain, brand)
        return
    if a.erteilen:
        cmd_erteilen(a, rows, felder, csv_pfad, hb, hb_pfad, verzeichnis, domain, projekt)
    elif a.aendern:
        cmd_aendern(a, rows, felder, csv_pfad, hb, hb_pfad, verzeichnis, domain, projekt)
    elif a.entziehen:
        cmd_entziehen(a, rows, felder, csv_pfad, hb, hb_pfad, verzeichnis, domain, projekt)


if __name__ == "__main__":
    main()
