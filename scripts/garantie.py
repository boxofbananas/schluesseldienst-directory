#!/usr/bin/env python3
"""Festpreis-Garantie erteilen, ändern, entziehen und auflisten — der Rückweg für Anträge.

Nach einem geprüften Garantie-Antrag setzt Daniel bisher von Hand die Garantie-Spalten in
listings.csv, baut und liefert aus (wiki/framework/siegel-programm.md, [[refresh-and-upkeep]]).
Dieses Skript macht daraus einen Aufruf — nach dem Muster von scripts/verkauf.py, mit dem es die
Infrastruktur (Build-Verzeichnis finden, bauen, ausliefern, check_live.py, Sperre, Testschalter)
teilt.

    # erteilen: Türöffnungspreise in den eigenen Zeitfenstern (--stufen), Anfahrt, Voraussetzung 7
    # (entweder --siegel-url ODER --frist-siegel), Material/abgeschlossene Tür optional, --bestaetigt nötig
    python3 scripts/garantie.py --slug <slug> --erteilen \\
        --stufen '[{"zeit":"Mo–Fr 8–20 Uhr","preis":79},{"zeit":"Mo–Fr 20–8 Uhr","preis":119},{"zeit":"Sa, So, Feiertag","preis":129}]' \\
        --anfahrt 0 [--abgeschlossen 149] [--zylinder 39 --zylinder5mm 3] \\
        --siegel-url https://betrieb.de/ [--jahr 2026] --bestaetigt
    # oder mit Frist statt Siegel-Seite (seit 2026-12-17): Garantie jetzt, Siegel binnen 14 Tagen
    python3 scripts/garantie.py --slug <slug> --erteilen \\
        --stufen '[{"zeit":"Mo–Fr 8–20 Uhr","preis":79}]' --anfahrt 0 --frist-siegel 14 --bestaetigt

    # ändern: neue Preisstufen und/oder Einzelpreise (der Betrieb muss schon geprueft sein)
    python3 scripts/garantie.py --slug <slug> --aendern \\
        --stufen '[{"zeit":"Mo–Fr 8–20 Uhr","preis":95}]' --abgeschlossen 159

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
  gesetzt (3) mindestens ein Türöffnungspreis mit Zeitangabe (--stufen) und die Anfahrt (--anfahrt);
              abgeschlossene Tür und Material sind freiwillig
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
import re
import urllib.request
import urllib.error

csv.field_size_limit(10**9)

# ---------- Cloudflare-Cache leeren (Siegel-URLs) ----------
# Nach jedem Erteilen/Ändern/Entziehen leeren wir die beiden Siegel-URLs des Betriebs im
# Cloudflare-Cache, damit der Wechsel (farbig/grau/Platzhalter) sofort auf fremden Seiten wirkt und
# nicht erst nach Ablauf der kurzen Cache-Laufzeit (1 Stunde, public/_headers). Nicht fatal: schlägt
# der Purge fehl (z. B. Token ohne „Cache Purge"), greift weiterhin die kurze Laufzeit.
SECRETS_DIR = os.path.expanduser("~/.openclaw/secrets/die-besten-schluesseldienste")
CF_API = "https://api.cloudflare.com/client/v4"
CF_UA = "freigabe-worker/1.0"   # die Standard-urllib-Kennung blockt Cloudflare mit 403


def _lies_secret(name):
    try:
        return open(os.path.join(SECRETS_DIR, name), encoding="utf-8").read()
    except OSError:
        return ""


def _purge_token():
    # Bevorzugt ein eigenes Cache-Purge-Token (cache-purge.txt), sonst env, sonst das Deploy-Token.
    for quelle in (_lies_secret("cache-purge.txt"),
                   os.environ.get("CLOUDFLARE_PURGE_TOKEN", ""),
                   os.environ.get("CLOUDFLARE_API_TOKEN", ""),
                   _lies_secret("cloudflare.txt")):
        m = re.search(r"cfat_[A-Za-z0-9]+|[A-Za-z0-9_-]{40,}", quelle or "")
        if m:
            return m.group(0)
    return ""


def _cf_json(url, token, daten=None):
    kopf = {"Authorization": f"Bearer {token}", "User-Agent": CF_UA, "Content-Type": "application/json"}
    roh = json.dumps(daten).encode() if daten is not None else None
    req = urllib.request.Request(url, data=roh, headers=kopf, method="POST" if daten is not None else "GET")
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        try:
            return json.loads(e.read().decode())
        except Exception:
            return {"success": False, "errors": [{"code": e.code, "message": str(e)}]}
    except Exception as e:
        return {"success": False, "errors": [{"code": 0, "message": str(e)}]}


def siegel_cache_leeren(a, domain, slug):
    if getattr(a, "kein_bauen", False) or getattr(a, "kein_deploy", False):
        return   # nichts ausgeliefert -> nichts zu leeren
    if not domain or not slug:
        return
    token = _purge_token()
    urls = [f"https://{domain}/siegel/{slug}.webp", f"https://{domain}/siegel/{slug}.png"]
    if not token:
        print("  Hinweis: kein Cloudflare-Token für Cache-Purge gefunden — es greift die kurze "
              "Cache-Laufzeit (1 Stunde).")
        return
    z = _cf_json(f"{CF_API}/zones?name={domain}", token)
    zonen = z.get("result") or []
    if not z.get("success") or not zonen:
        _purge_fehler(z)
        return
    zone = zonen[0]["id"]
    r = _cf_json(f"{CF_API}/zones/{zone}/purge_cache", token, {"files": urls})
    if r.get("success"):
        print("  Cloudflare-Cache geleert: Siegel webp + png.")
    else:
        _purge_fehler(r)


def _purge_fehler(antwort):
    codes = [str(e.get("code")) for e in (antwort.get("errors") or [])]
    print("  WARNUNG: Cloudflare-Cache konnte NICHT geleert werden "
          f"(Fehler {', '.join(codes) or '?'}). Es greift nur die kurze Cache-Laufzeit (1 Stunde). "
          "Fehlende Berechtigung des Tokens: »Zone → Cache Purge« (Zone "
          "die-besten-schluesseldienste.de). Lege ein Token mit dieser Berechtigung in "
          "~/.openclaw/secrets/die-besten-schluesseldienste/cache-purge.txt ab.")

# Die Garantie-Spalten in der Reihenfolge des Datenlayers. NUR diese schreibt das Skript.
# Modell seit 2026-12-17: Der Betrieb nennt seine Türöffnungspreise in SEINEN eigenen Zeitfenstern
# (garantie_stufen, 1–4 Zeilen {zeit, preis}); wir zeigen sie genau so an. Keine festen Fenster und
# keine Zuschläge mehr. garantie_tag bleibt als niedrigster Preis ("Türöffnung ab X €") für die
# Stadtkarten und das Siegel. Material und abgeschlossene Tür sind freiwillig.
G_FLAG = "geprueft"
G_JAHR = "geprueft_jahr"
G_TAG = "garantie_tag"            # niedrigster Stufenpreis (abgeleitet), für Karten "ab X" und Siegel
G_STUFEN = "garantie_stufen"     # JSON: [{"zeit": "Mo–Fr 8–20 Uhr", "preis": 79}, ...], 1–4 Zeilen
G_ABG = "garantie_abgeschlossen"  # optional: Ab-Preis für die abgeschlossene Tür
G_ANFAHRT = "garantie_anfahrt"
G_ZYL = "garantie_zylinder"
G_ZYL5 = "garantie_zylinder_5mm"
# Optional: Zylindertausch in derselben Fahrt, die ARBEIT als Festpreis (Material je nach Zylinder,
# vor dem Einbau genannt). Unabhängig vom Material-Block (G_ZYL/G_ZYL5).
G_ZYLTAUSCH = "garantie_zylindertausch"
G_SIEGEL = "garantie_siegel_url"
G_FRIST = "garantie_siegel_frist"   # ISO-Datum: bis dahin muss das Siegel eingebunden sein (Frist-Weg)
G_STATUS = "garantie_siegel_status"  # letzte Siegel-Prüfung: gefunden | fehlt | unerreichbar:<n> (siegel_pruefen.py)
# Optional: Betrieb ist Kleinunternehmer (§ 19 UStG) und berechnet keine MwSt. Dann zeigt die
# Preiszeile "Endpreis" statt "inkl. MwSt." (die Türöffnungspreise sind ohnehin Endpreise).
G_KLEIN = "garantie_kleinunternehmer"
# Stillgelegte Zuschlagspalten (altes festes Fenster-Modell). Neue Erteilungen leeren sie; der
# Altbestand trägt sie noch, der Datenlayer ignoriert sie, sobald garantie_stufen gesetzt ist.
G_LEGACY = ["garantie_zuschlag_abend", "garantie_zuschlag_nacht"]
# Optionale Einzelpreise; --anfahrt ist beim Erteilen Pflicht, der Rest frei (nur anzeigen, wenn genannt).
EINZEL = [
    ("anfahrt", G_ANFAHRT, "Anfahrt"),
    ("abgeschlossen", G_ABG, "Abgeschlossene Tür ab"),
    ("zylinder", G_ZYL, "Standardzylinder (Material)"),
    ("zylinder5mm", G_ZYL5, "Aufschlag je 5 mm Mehrlänge"),
    ("zylindertausch", G_ZYLTAUSCH, "Zylindertausch (Arbeit)"),
]
GARANTIE_SPALTEN = [G_FLAG, G_JAHR, G_TAG, G_STUFEN, G_ABG, G_ANFAHRT, G_ZYL, G_ZYL5, G_ZYLTAUSCH] + G_LEGACY + [G_SIEGEL, G_FRIST, G_STATUS, G_KLEIN]

HB_FELDER = ["datum", "aktion", "eintrag_slug", "jahr",
             "tag", "stufen", "anfahrt", "abgeschlossen", "zylinder", "zylinder_5mm", "notiz"]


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


def parse_stufen(roh):
    """--stufen '<JSON>' -> [{"zeit": str, "preis": int}, ...] (1–4 Zeilen, Preis > 0).
    None/'' -> None (nicht angegeben). Bricht mit klarer Meldung ab, wenn JSON oder eine Zeile nicht passt."""
    if roh is None or str(roh).strip() == "":
        return None
    try:
        data = json.loads(roh)
    except Exception as e:
        fehler(f"--stufen ist kein gültiges JSON: {e}")
    if not isinstance(data, list) or not (1 <= len(data) <= 4):
        fehler("--stufen erwartet eine JSON-Liste mit 1 bis 4 Einträgen "
               "[{\"zeit\": \"Mo–Fr 8–20 Uhr\", \"preis\": 79}, ...].")
    out = []
    for i, s in enumerate(data, 1):
        if not isinstance(s, dict):
            fehler(f"--stufen Eintrag {i} ist kein Objekt {{zeit, preis}}.")
        zeit = str(s.get("zeit") or "").strip()
        if not zeit:
            fehler(f"--stufen Eintrag {i}: 'zeit' fehlt (Zeitangabe wie 'Mo–Fr 8–20 Uhr').")
        preis = preis_wert(f"stufen[{i}].preis", s.get("preis"))
        if preis is None or int(preis) <= 0:
            fehler(f"--stufen Eintrag {i}: 'preis' fehlt oder ist 0.")
        out.append({"zeit": zeit, "preis": int(preis)})
    return out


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
    print(f"  {'Stadt':<16} {'Betrieb':<34} {'Jahr':<5} {'ab':>4} {'Zeilen':>6} {'Anf':>4} {'Abg':>4} {'Zyl':>4}  seit")
    print("  " + "-" * 104)
    for r in g:
        stadt = (r.get("city") or r.get("city_slug") or "")[:15]
        betrieb = r["name"][:33]
        seit = seit_wann(hb, r["slug"]) or "unbekannt"
        try:
            n_stufen = len(json.loads(r.get(G_STUFEN) or "[]"))
        except Exception:
            n_stufen = 0
        print(f"  {stadt:<16} {betrieb:<34} {(r.get(G_JAHR) or ''):<5} "
              f"{(r.get(G_TAG) or ''):>4} {n_stufen:>6} {(r.get(G_ANFAHRT) or ''):>4} "
              f"{(r.get(G_ABG) or ''):>4} {(r.get(G_ZYL) or ''):>4}  {seit}")


def cmd_erteilen(a, rows, felder, csv_pfad, hb, hb_pfad, verzeichnis, domain, projekt):
    ziel, teil = finde_zeile(rows, a.slug)
    if ziel is None:
        _zeige_treffer(a.slug, teil)
    stadt = ziel.get("city") or ziel.get("city_slug")

    if truthy(ziel.get(G_FLAG)):
        fehler(f"{ziel['name']} hat in {stadt} schon die Festpreis-Garantie (Jahr {ziel.get(G_JAHR)}). "
               f"Preise ändern mit --aendern, zurücknehmen mit --entziehen.")

    # Modell seit 2026-12-17: mindestens ein Türöffnungspreis mit Zeitangabe (--stufen, 1–4 Zeilen)
    # und die Anfahrt der eigenen Stadt (--anfahrt, 0 = enthalten). Material und abgeschlossene Tür frei.
    stufen = parse_stufen(a.stufen)
    if not stufen:
        fehler("Beim Erteilen ist --stufen '<JSON>' Pflicht: 1 bis 4 Türöffnungspreise mit Zeitangabe, "
               "z. B. --stufen '[{\"zeit\":\"Mo–Fr 8–20 Uhr\",\"preis\":79},"
               "{\"zeit\":\"Sa, So, Feiertag\",\"preis\":129}]'. Es wurde nichts geschrieben.")
    anfahrt = preis_wert("anfahrt", a.anfahrt)
    if anfahrt is None:
        fehler("Beim Erteilen ist --anfahrt Pflicht (0 = im Preis enthalten). Es wurde nichts geschrieben.")
    abgeschlossen = preis_wert("abgeschlossen", a.abgeschlossen)
    zylinder = preis_wert("zylinder", a.zylinder)
    zylinder5mm = preis_wert("zylinder5mm", a.zylinder5mm)
    zylindertausch = preis_wert("zylindertausch", a.zylindertausch)
    tag = min(s["preis"] for s in stufen)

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
    ziel[G_STUFEN] = json.dumps(stufen, ensure_ascii=False)
    ziel[G_TAG] = str(tag)
    ziel[G_ANFAHRT] = anfahrt
    ziel[G_ABG] = abgeschlossen or ""
    ziel[G_ZYL] = zylinder or ""
    ziel[G_ZYL5] = zylinder5mm or ""
    ziel[G_ZYLTAUSCH] = zylindertausch or ""
    ziel[G_KLEIN] = "true" if a.kleinunternehmer else ""
    for c in G_LEGACY:
        ziel[c] = ""   # altes Zuschlag-Modell leeren
    pruefe_kein_verlust(rows, csv_pfad, erlaubt={ziel["slug"]: set(GARANTIE_SPALTEN)}, etikett=csv_pfad)
    schreibe_csv(csv_pfad, felder, rows)
    haenge_hauptbuch(hb_pfad, _hb_zeile("erteilt", ziel, jahr, a.notiz))
    print(f"\nErteilt: Festpreis-Garantie {jahr} an {ziel['name']} in {stadt}. "
          f"Türöffnung ab {tag} € ({len(stufen)} Zeitfenster). Im Hauptbuch festgehalten.{frist_text}")
    neu_bauen_ausliefern(a, verzeichnis, domain, projekt)
    siegel_cache_leeren(a, domain, ziel["slug"])


def cmd_aendern(a, rows, felder, csv_pfad, hb, hb_pfad, verzeichnis, domain, projekt):
    ziel, teil = finde_zeile(rows, a.slug)
    if ziel is None:
        _zeige_treffer(a.slug, teil)
    stadt = ziel.get("city") or ziel.get("city_slug")
    if not truthy(ziel.get(G_FLAG)):
        fehler(f"{ziel['name']} hat in {stadt} keine Festpreis-Garantie. Zuerst --erteilen.")

    geaendert = []
    neu_stufen = parse_stufen(a.stufen)
    if neu_stufen is not None:
        tag = min(s["preis"] for s in neu_stufen)
        ziel[G_STUFEN] = json.dumps(neu_stufen, ensure_ascii=False)
        ziel[G_TAG] = str(tag)
        for c in G_LEGACY:
            ziel[c] = ""
        geaendert.append(f"Türöffnungspreise: ab {tag} € ({len(neu_stufen)} Zeitfenster)")
    for flag, spalte, label in EINZEL:
        w = preis_wert(flag, getattr(a, flag))
        if w is not None and w != (ziel.get(spalte) or ""):
            geaendert.append(f"{label}: {ziel.get(spalte) or '—'} → {w} €")
            ziel[spalte] = w
    if a.jahr and str(a.jahr) != (ziel.get(G_JAHR) or ""):
        geaendert.append(f"Jahr: {ziel.get(G_JAHR) or '—'} → {a.jahr}")
        ziel[G_JAHR] = str(a.jahr)
    # --kleinunternehmer setzt das Feld (nur an, nie aus — ein Zurücknehmen liefe über --entziehen
    # und neu --erteilen; so leert --aendern nie einen gefüllten operativen Wert, die Sperre bleibt ruhig).
    if a.kleinunternehmer and not truthy(ziel.get(G_KLEIN)):
        geaendert.append("Kleinunternehmer (§ 19 UStG): nein → ja (Preiszeile »Endpreis«)")
        ziel[G_KLEIN] = "true"
    neu_siegel = siegel_url_wert(a.siegel_url)
    if neu_siegel is not None and neu_siegel != (ziel.get(G_SIEGEL) or ""):
        geaendert.append(f"Siegel-Seite: {ziel.get(G_SIEGEL) or '—'} → {neu_siegel}")
        ziel[G_SIEGEL] = neu_siegel
    if ganzzahl(ziel.get(G_TAG)) <= 0:
        fehler("Der niedrigste Türöffnungspreis (garantie_tag) muss größer als 0 bleiben.")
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
    siegel_cache_leeren(a, domain, ziel["slug"])


_STATUS_RE = re.compile(r"^(gefunden|fehlt|unerreichbar:\d+)$")


def cmd_siegel_status(a, rows, felder, csv_pfad, verzeichnis, domain, projekt):
    """Setzt garantie_siegel_status (gefunden | fehlt | unerreichbar:<n>) über die Sperre — der
    einzige erlaubte Weg, diese Spalte zu schreiben (siegel_pruefen.py ruft es täglich auf). Schreibt
    NICHT ins Hauptbuch (kein Erteilen/Ändern/Entziehen, nur ein Prüfbefund) und baut nur, wenn nicht
    --kein-bauen/--kein-deploy gesetzt ist; siegel_pruefen.py setzt --kein-bauen und baut selbst einmal
    am Ende, wenn sich für irgendeinen Betrieb die Link-Sichtbarkeit ändert."""
    wert = (a.siegel_status or "").strip()
    if not _STATUS_RE.match(wert):
        fehler("--siegel-status erwartet »gefunden«, »fehlt« oder »unerreichbar:<n>« (n = Tage in Folge).")
    ziel, teil = finde_zeile(rows, a.slug)
    if ziel is None:
        _zeige_treffer(a.slug, teil)
    if not truthy(ziel.get(G_FLAG)):
        fehler(f"{ziel.get('name', a.slug)} hat keine Festpreis-Garantie — ein Siegel-Status ergibt keinen Sinn.")
    alt = (ziel.get(G_STATUS) or "").strip()
    if alt == wert:
        print(f"{ziel['name']}: Siegel-Status unverändert ({wert}). Nichts geschrieben.")
        return
    ziel[G_STATUS] = wert
    pruefe_kein_verlust(rows, csv_pfad, erlaubt={ziel["slug"]: {G_STATUS}}, etikett=csv_pfad)
    schreibe_csv(csv_pfad, felder, rows)
    print(f"Siegel-Status bei {ziel['name']}: {alt or '—'} → {wert}.")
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
    siegel_cache_leeren(a, domain, ziel["slug"])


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
    /siegel/<slug>.png) in drei Zuständen: ist die Garantie erteilt, das gültige (farbige) Siegel;
    nach einem echten Entzug die graue Variante „nicht mehr gültig"; hatte der Betrieb nie eine
    Garantie, der neutrale Platzhalter „in Prüfung" (ohne Gültigkeitsaussage). Der Einbaucode kann
    schon vor der Erteilung an den Betrieb gegeben werden (Henne-Ei: das Siegel muss auf der Website
    stehen, bevor --erteilen die --siegel-url verlangt); bis zur Erteilung zeigt die Adresse den
    neutralen Platzhalter. Kein Preis, kein Firmenname im Bild. Es wird nichts geschrieben.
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
        print("Hinweis: Garantie noch nicht erteilt — diese Adresse zeigt bis zur Erteilung den "
              "neutralen Platzhalter „in Prüfung“ (keine Gültigkeitsaussage, kein „nicht mehr "
              "gültig“). Der Betrieb kann das Bild schon einbinden; nach --erteilen und Neubau "
              "erscheint dort automatisch das gültige Siegel.")
    print("\nEinbaucode (zum Einbinden auf der eigenen Website):\n")
    print(embed)
    print("\n— — — Begleittext an den Betrieb (Sie-Form, zum Kopieren) — — —\n")
    print(begleittext_neu(domain, siegel_anrede(verzeichnis, ziel)))


def _hb_zeile(aktion, r, jahr, notiz):
    return {"datum": heute(), "aktion": aktion, "eintrag_slug": r["slug"], "jahr": str(jahr or ""),
            "tag": r.get(G_TAG) or "", "stufen": r.get(G_STUFEN) or "",
            "anfahrt": r.get(G_ANFAHRT) or "", "abgeschlossen": r.get(G_ABG) or "",
            "zylinder": r.get(G_ZYL) or "", "zylinder_5mm": r.get(G_ZYL5) or "",
            "notiz": notiz or ""}


def main():
    ap = argparse.ArgumentParser(description="Festpreis-Garantie erteilen, ändern, entziehen, auflisten.",
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--slug", help="Slug des Eintrags (exakt oder eindeutiger Teil)")
    ap.add_argument("--erteilen", action="store_true", help="Garantie neu erteilen (--stufen, --anfahrt, Voraussetzung 7, --bestaetigt)")
    ap.add_argument("--aendern", action="store_true", help="Preise einer bestehenden Garantie ändern")
    ap.add_argument("--entziehen", action="store_true", help="Garantie zurücknehmen (alle Garantie-Spalten leeren)")
    ap.add_argument("--liste", action="store_true", help="zeigt alle Betriebe mit Festpreis-Garantie und ihre Preise")
    ap.add_argument("--siegel", action="store_true",
                    help="gibt den Einbaucode für das zentrale Garantie-Siegel von --slug aus, dazu einen "
                         "fertigen Begleittext an den Betrieb (Sie-Form). Zeigt vor der Erteilung eine "
                         "Vorschau (Adresse zeigt bis dahin das graue Siegel)")
    ap.add_argument("--stufen",
                    help="Türöffnungspreise als JSON-Liste [{\"zeit\":\"Mo–Fr 8–20 Uhr\",\"preis\":79}, ...], "
                         "1 bis 4 Zeilen in den eigenen Zeitfenstern des Betriebs (beim Erteilen Pflicht). "
                         "garantie_tag wird als niedrigster Preis daraus abgeleitet.")
    ap.add_argument("--anfahrt", help="Anfahrt in der eigenen Stadt (€, 0 = im Preis enthalten; beim Erteilen Pflicht)")
    ap.add_argument("--abgeschlossen", help="optional: Ab-Preis für die abgeschlossene Tür (€)")
    ap.add_argument("--zylinder", help="optional: Standardzylinder, Material (€)")
    ap.add_argument("--zylinder5mm", dest="zylinder5mm", help="optional: Aufschlag je 5 mm Mehrlänge (€)")
    ap.add_argument("--zylindertausch", help="optional: Zylindertausch in derselben Fahrt, Arbeit als Festpreis (€); Material je nach Zylinder")
    ap.add_argument("--kleinunternehmer", action="store_true",
                    help="optional: Betrieb ist Kleinunternehmer (§ 19 UStG), berechnet keine MwSt. — "
                         "die Preiszeile zeigt dann »Endpreis« statt »inkl. MwSt.« (bei --erteilen/--aendern)")
    ap.add_argument("--siegel-url", dest="siegel_url",
                    help="Seite, auf der das Garantie-Siegel eingebunden ist (http/https). "
                         "Beim --erteilen entweder dies ODER --frist-siegel (Voraussetzung 7), bei --aendern optional.")
    ap.add_argument("--siegel-status", dest="siegel_status",
                    help="setzt garantie_siegel_status (gefunden | fehlt | unerreichbar:<n>) über die "
                         "Sperre; von siegel_pruefen.py benutzt, meist mit --kein-bauen")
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

    aktionen = [a.erteilen, a.aendern, a.entziehen, a.liste, a.siegel, bool(a.siegel_status)]
    if sum(bool(x) for x in aktionen) != 1:
        ap.error("genau eine Aktion wählen: --erteilen, --aendern, --entziehen, --liste, --siegel oder --siegel-status")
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
    if a.siegel_status:
        cmd_siegel_status(a, rows, felder, csv_pfad, verzeichnis, domain, projekt)
        return
    if a.erteilen:
        cmd_erteilen(a, rows, felder, csv_pfad, hb, hb_pfad, verzeichnis, domain, projekt)
    elif a.aendern:
        cmd_aendern(a, rows, felder, csv_pfad, hb, hb_pfad, verzeichnis, domain, projekt)
    elif a.entziehen:
        cmd_entziehen(a, rows, felder, csv_pfad, hb, hb_pfad, verzeichnis, domain, projekt)


if __name__ == "__main__":
    main()
