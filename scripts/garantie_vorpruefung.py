#!/usr/bin/env python3
"""Automatische Vorprüfung jedes neuen Festpreis-Garantie-Antrags (KV garantie:<key>).

Seit 2026-12-17 (wiki/framework/siegel-programm.md, Regel B): kein Pflicht-Anruf mehr. Telefon,
Bewertungen und Impressum werden automatisch geprüft, die Preise bestätigt der Betrieb schriftlich.
Dieses Skript liest jeden neuen `garantie:`-Antrag aus der KV EINSENDUNGEN, prüft die lesbaren
Voraussetzungen und schlägt die Zuordnung der Preise auf unsere sechs Felder vor (Regel „angezeigte
Garantie nie unter dem echten Preis"), samt der offenen Ja/Nein-Fragen an den Betrieb — genau wie die
Prüfung von Hand bei Schnell-Rein. Es ERTEILT nichts und ändert keinen Eintrag; es schreibt nur das
Ergebnis nach `garantie-pruefung:<antrags-key>` in KV, damit LeadHawk es anzeigen kann.

Format `garantie-pruefung:<antrags-key>` (JSON):
    { slug, firma, stadt, zeit,
      voraussetzungen: { telefon, bewertungen, impressum, anrufannahme }  # je {status, detail}
      preis_vorschlag: { tag, abend, nacht, anfahrt, zylinder, zylinder5mm }  # Strings, "" = offen
      roh_tarif: "<anmerkungen + sonstige Zuschläge, wörtlich>",
      fragen: [ "…?", … ] }                                               # offene Ja/Nein-Fragen
  status je Voraussetzung: "erfuellt" | "nicht_erfuellt" | "nicht_pruefbar".

Läuft über einen eigenen systemd-User-Timer (scripts/systemd/garantie-vorpruefung.*, alle 5 Minuten),
idempotent: ein Antrag mit vorhandenem garantie-pruefung:-Satz wird übersprungen (--neu erzwingt neu).

  python3 scripts/garantie_vorpruefung.py            # alle offenen Anträge prüfen (Timer)
  python3 scripts/garantie_vorpruefung.py --liste     # Anträge und Prüf-Stand zeigen
  python3 scripts/garantie_vorpruefung.py --nur <key> # nur garantie:<key> (Teil nach 'garantie:')
  python3 scripts/garantie_vorpruefung.py --neu       # vorhandene Prüfungen überschreiben
"""
import argparse, csv, html, json, os, re, sys
import urllib.request, urllib.error

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
# KV-Infrastruktur, Redigieren, Logging teilt sich dieses Skript mit dem Freigabe-Worker.
from freigabe_worker import (  # noqa: E402
    kv_list, kv_get, kv_put, jetzt, log, redact, ACCT, CF_TOKEN, KV_TOKEN, REPO, SLUG,
)

LISTINGS = os.path.join(REPO, "output", SLUG, "site", "src", "data", "listings.csv")
BROWSER_UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
              "Chrome/120.0 Safari/537.36")
csv.field_size_limit(10**9)


# ---------- Hilfen ----------
def nur_ziffern(s):
    return re.sub(r"\D", "", s or "")


def telefon_gleich(a, b):
    """Vergleicht zwei Telefonnummern tolerant (nur Ziffern, führende 0/49 ignoriert)."""
    da, db = nur_ziffern(a), nur_ziffern(b)
    if not da or not db:
        return None
    norm = lambda d: d[2:] if d.startswith("49") else (d[1:] if d.startswith("0") else d)
    na, nb = norm(da), norm(db)
    return na == nb or na.endswith(nb) or nb.endswith(na)


def lade_listing(slug):
    if not os.path.isfile(LISTINGS):
        return None
    with open(LISTINGS, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            if r.get("slug") == slug:
                return r
    return None


def hole_text(url):
    """Ein Abruf der Impressumsseite (eigener Browser-UA). Gibt (code, klartext) oder (0, '')."""
    try:
        req = urllib.request.Request(url, headers={"User-Agent": BROWSER_UA})
        with urllib.request.urlopen(req, timeout=30) as r:
            roh = r.read().decode("utf-8", "replace")
            code = r.status
    except urllib.error.HTTPError as e:
        return e.code, ""
    except Exception:
        return 0, ""
    txt = re.sub(r"<(script|style)[\s\S]*?</\1>", " ", roh, flags=re.I)
    txt = html.unescape(re.sub(r"<[^>]+>", " ", txt))
    return code, re.sub(r"\s+", " ", txt)


# ---------- Voraussetzungen ----------
def pruefe_voraussetzungen(felder, row):
    v = {}

    # (2) Telefon: Antrag gegen Eintrag
    tel_antrag = felder.get("telefon") or ""
    tel_eintrag = (row or {}).get("phone") or ""
    gl = telefon_gleich(tel_antrag, tel_eintrag)
    if row is None:
        v["telefon"] = {"status": "nicht_pruefbar", "detail": "Eintrag zum Slug nicht gefunden."}
    elif gl is None:
        v["telefon"] = {"status": "nicht_pruefbar", "detail": "Keine Nummer im Antrag oder Eintrag."}
    elif gl:
        v["telefon"] = {"status": "erfuellt", "detail": "Antrag = Eintrag."}
    else:
        v["telefon"] = {"status": "nicht_erfuellt",
                        "detail": "Telefonnummer im Antrag weicht vom Eintrag ab — von Hand klären."}

    # (4) Bewertungen (aus dem Eintrag)
    def zahl(x):
        try:
            return int(re.sub(r"\D", "", str(x or "")) or 0)
        except ValueError:
            return 0
    reviews = zahl((row or {}).get("reviews"))
    try:
        rating = float(str((row or {}).get("rating") or "").replace(",", ".")) if (row or {}).get("rating") else None
    except ValueError:
        rating = None
    if row is None:
        v["bewertungen"] = {"status": "nicht_pruefbar", "detail": "Eintrag nicht gefunden."}
    elif reviews >= 5 and rating is not None and rating < 4.0:
        v["bewertungen"] = {"status": "nicht_erfuellt",
                            "detail": f"{reviews} Bewertungen, Schnitt {rating:.1f} < 4,0."}
    elif reviews >= 5 and rating is None:
        v["bewertungen"] = {"status": "nicht_pruefbar",
                            "detail": f"{reviews} Bewertungen, Schnitt nicht lesbar — von Hand prüfen."}
    elif reviews >= 5:
        v["bewertungen"] = {"status": "erfuellt", "detail": f"{reviews} Bewertungen, Schnitt {rating:.1f} ≥ 4,0."}
    else:
        v["bewertungen"] = {"status": "erfuellt",
                            "detail": f"nur {reviews} Bewertung(en): kein Riegel (Satzung), übrige Voraussetzungen entscheiden."}

    # (1) Impressum: ein Abruf, Firma/Anschrift/Ansprechperson suchen
    imp_url = felder.get("impressum_url") or felder.get("website") or ""
    code, text = hole_text(imp_url) if imp_url else (0, "")
    if not imp_url:
        v["impressum"] = {"status": "nicht_pruefbar", "detail": "Keine Impressum-Adresse im Antrag."}
    elif code != 200 or not text:
        v["impressum"] = {"status": "nicht_pruefbar", "detail": f"Impressum nicht abrufbar (HTTP {code})."}
    else:
        low = text.lower()
        treffer, fehlt = [], []
        for label, wert in [("Firma", felder.get("firma")), ("Straße", felder.get("strasse")),
                            ("PLZ", felder.get("plz")), ("Ansprechperson", felder.get("ansprechperson"))]:
            w = (wert or "").strip()
            if not w:
                continue
            # bei der Firma genügt der markanteste Namensteil
            probe = max(w.split(), key=len) if label == "Firma" else w
            (treffer if probe.lower() in low else fehlt).append(label)
        kern_ok = "Firma" in treffer and ("Straße" in treffer or "PLZ" in treffer)
        v["impressum"] = {"status": "erfuellt" if kern_ok else "nicht_pruefbar",
                          "detail": f"gefunden: {', '.join(treffer) or '—'}"
                                    + (f"; nicht gefunden: {', '.join(fehlt)}" if fehlt else "")}

    # (5) Anrufannahme: aus dem Antragsfeld
    ar = (felder.get("anrufannahme") or "").lower()
    if not ar:
        v["anrufannahme"] = {"status": "nicht_pruefbar", "detail": "Keine Angabe im Antrag."}
    elif "callcenter" in ar or "vermittl" in ar:
        v["anrufannahme"] = {"status": "nicht_erfuellt", "detail": f"„{felder.get('anrufannahme')}“ — von Hand prüfen."}
    elif "direkt" in ar or "betrieb" in ar or "selbst" in ar:
        v["anrufannahme"] = {"status": "erfuellt", "detail": felder.get("anrufannahme")}
    else:
        v["anrufannahme"] = {"status": "nicht_pruefbar", "detail": felder.get("anrufannahme")}
    return v


# ---------- Preis-Zuordnung + Fragen ----------
def preis_vorschlag(felder):
    """Zuordnung der Antragswerte auf unsere sechs Felder nach der Regel „angezeigte Garantie nie unter
    dem echten Preis". Gibt (vorschlag, anpassungen): vorschlag kann vom Formular abweichen, anpassungen
    hält jede Abweichung als fertige Rückfrage fest. Leere Felder bleiben offen (zu bestätigen)."""
    def g(k):
        return re.sub(r"[^\d]", "", str(felder.get(k) or "")) or ""
    tag, abend, nacht = g("garantie_tag"), g("garantie_zuschlag_abend"), g("garantie_zuschlag_nacht")
    anfahrt = g("garantie_anfahrt") or ("0" if (felder.get("garantie_anfahrt") or "").strip() == "0" else "")
    vorschlag = {
        "tag": tag, "abend": abend, "nacht": nacht, "anfahrt": anfahrt,
        "zylinder": g("garantie_zylinder"),
        "zylinder5mm": g("garantie_zylinder_5mm"),
    }
    anpassungen = []
    # Das Nachtfenster 0–7 Uhr gilt auch am Wochenende/Feiertag. Der angezeigte Nachtpreis (Grundpreis +
    # Nacht-Zuschlag) darf also nie unter dem angezeigten Wochenend-/Abendpreis (Grundpreis + Abend-
    # Zuschlag) liegen. Darum: nacht_vorschlag = max(nacht, abend). Weicht das vom Formular ab, Rückfrage.
    if abend.isdigit() and nacht.isdigit() and int(nacht) < int(abend):
        vorschlag["nacht"] = abend
        anpassungen.append(
            f"Nacht-Zuschlag {abend} € statt {nacht} €? Das Nachtfenster 0–7 Uhr gilt auch am "
            f"Wochenende/Feiertag; der angezeigte Nachtpreis darf nie unter Ihrem Wochenend-/Abendpreis "
            f"liegen. Wir schlagen daher {abend} € vor. Bitte bestätigen oder Ihren echten "
            f"Nacht-/Wochenendpreis nennen.")
    return vorschlag, anpassungen


def offene_fragen(felder, vorschlag, anpassungen):
    """Die Ja/Nein-Fragen, mit denen „angezeigte Garantie nie unter dem echten Preis" sichergestellt
    wird. Automatische Anpassungen (z. B. Nacht = max(nacht, abend)) stehen zuerst als konkrete
    Rückfrage; danach die generischen Fragen wie bei der Prüfung von Hand (Schnell-Rein)."""
    f = list(anpassungen)
    f.append("Gilt Ihr Grundpreis (Tagpreis) werktags bereits ab 07:00 Uhr? Unser Grundpreis-Fenster "
             "ist Mo–Fr 7–20 Uhr; falls Ihr Tagpreis erst später beginnt, zeigen wir in der Lücke sonst "
             "einen zu niedrigen Preis.")
    # Die generische Nacht-Frage nur, wenn nicht ohnehin schon eine konkrete Nacht-Anpassung gestellt wurde.
    if not anpassungen:
        f.append("Deckt Ihr Nacht-Zuschlag auch Wochenend- und Feiertagsnächte (0–7 Uhr) ab? Der angezeigte "
                 "Nachtpreis (Grundpreis + Nacht-Zuschlag) darf nie unter Ihrem höchsten Nacht-/Wochenendpreis "
                 "liegen.")
    f.append("Deckt Ihr Abend-/Wochenend-Zuschlag Ihren höchsten Wochenend-/Feiertagspreis (7–24 Uhr) ab? "
             "Der angezeigte Preis (Grundpreis + Zuschlag) darf nie darunter liegen.")
    if not vorschlag["zylinder"] or not vorschlag["zylinder5mm"]:
        f.append("Bitte bestätigen Sie die Materialpreise: Standardzylinder (€) und Aufschlag je 5 mm "
                 "Mehrlänge (€). Diese zwei Zahlen sind für die abgeschlossene Tür Pflicht.")
    sonst = ((felder.get("anmerkungen") or "") + " " + (felder.get("zuschlaege_sonstige") or "")).lower()
    if "abgeschlossen" in sonst or re.search(r"ab\s*\d{2,3}\s*€", sonst):
        f.append("Gilt ein höherer „ab\"-Preis für abgeschlossene Türen nur, wenn der Zylinder zerstört/"
                 "ersetzt werden muss oder die Tür defekt ist (dann außerhalb des Festpreises)? Sonst muss "
                 "er zum Material-/Servicepreis passen.")
    if "außerhalb" in sonst or "ausserhalb" in sonst or "umland" in sonst:
        f.append("Ihre Anfahrt in der Garantie gilt für Ihre eigene Stadt; außerörtliche Pauschalen sind "
                 "außerhalb der Garantie — ist das so korrekt?")
    f.append("Bleibt es bei höchstens einem Zuschlag je Einsatz (nie addiert), auch bei der "
             "abgeschlossenen Tür?")
    return f


# ---------- ein Antrag ----------
def pruefe_antrag(key, neu):
    antragkey = key[len("garantie:"):]
    pruefkey = "garantie-pruefung:" + antragkey
    if not neu and kv_get(pruefkey) is not None:
        log(f"  {key}: bereits geprüft, übersprungen")
        return
    roh = kv_get(key)
    if roh is None:
        log(f"  {key}: nicht lesbar, übersprungen")
        return
    try:
        d = json.loads(roh)
    except Exception:
        log(f"  {key}: ungültiges JSON, übersprungen")
        return
    felder = d.get("felder") or {}
    slug = str(felder.get("eintrag") or "")
    row = lade_listing(slug) if slug else None
    vorschlag, anpassungen = preis_vorschlag(felder)
    satz = {
        "slug": slug,
        "firma": felder.get("firma") or "",
        "stadt": felder.get("ort") or (row or {}).get("city") or "",
        "zeit": jetzt(),
        "voraussetzungen": pruefe_voraussetzungen(felder, row),
        "preis_vorschlag": vorschlag,
        "roh_tarif": ((felder.get("anmerkungen") or "") + ("\n" if felder.get("zuschlaege_sonstige") else "")
                      + (felder.get("zuschlaege_sonstige") or "")).strip(),
        "fragen": offene_fragen(felder, vorschlag, anpassungen),
    }
    kv_put(pruefkey, json.dumps(satz, ensure_ascii=False))
    kurz = " ".join(f"{k}={v['status']}" for k, v in satz["voraussetzungen"].items())
    log(f"  {key}: geprüft → {pruefkey} ({slug or 'ohne Slug'}; {kurz}; {len(satz['fragen'])} Fragen)")


def liste():
    for key in sorted(kv_list("garantie:")):
        ak = key[len("garantie:"):]
        try:
            felder = (json.loads(kv_get(key) or "{}").get("felder") or {})
        except Exception:
            felder = {}
        erg = kv_get("garantie-pruefung:" + ak)
        stand = "—"
        if erg:
            try:
                stand = " ".join(f"{k}={v['status']}" for k, v in json.loads(erg).get("voraussetzungen", {}).items())
            except Exception:
                stand = "(geprüft)"
        log(f"{key}\n  {felder.get('firma','?')} / {felder.get('eintrag','?')}  →  {stand}")


def main():
    ap = argparse.ArgumentParser(description="Garantie-Anträge automatisch vorprüfen (KV garantie: → garantie-pruefung:).")
    ap.add_argument("--liste", action="store_true", help="Anträge und Prüf-Stand zeigen")
    ap.add_argument("--nur", help="nur garantie:<KEY> prüfen (Teil nach 'garantie:')")
    ap.add_argument("--neu", action="store_true", help="vorhandene Prüfungen überschreiben")
    a = ap.parse_args()

    if not (ACCT and KV_TOKEN):
        log("ABBRUCH: Token/Account nicht gefunden (cloudflare.txt / kv-schreiben.txt).")
        sys.exit(1)
    if a.liste:
        liste()
        return
    keys = ["garantie:" + a.nur] if a.nur else sorted(kv_list("garantie:"))
    if not keys:
        log("Keine Garantie-Anträge.")
        return
    log(f"{len(keys)} Garantie-Antrag/Anträge.")
    for key in keys:
        try:
            pruefe_antrag(key, a.neu)
        except Exception as e:
            log(f"  {key}: FEHLER {redact(str(e))}")


if __name__ == "__main__":
    main()
