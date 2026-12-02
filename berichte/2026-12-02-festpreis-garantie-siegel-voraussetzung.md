# Festpreis-Garantie: siebte Voraussetzung „Siegel einbinden"

**Datum** 2026-12-02 · **Kein Deploy** (steht unter Freigabe des Betreibers) · `listings.csv`
unverändert, keine Garantie erteilt/geändert/entzogen. Build und Lint nur zur Prüfung.

Freigabe des Betreibers zur Änderung von `wiki/konventionen.md` und `wiki/framework/siegel-programm.md`
für diesen einen Punkt lag vor.

## Die neue Voraussetzung

Die Festpreis-Garantie hat jetzt **sieben** statt sechs Voraussetzungen. Die siebte: Der Betrieb
bindet das Garantie-Siegel — den verlinkten Garantie-Nachweis, der auf seine Eintragsseite führt —
sichtbar auf seiner eigenen Website ein. Ohne eingebundenes Siegel keine Erteilung; wird es später
entfernt, gilt die Voraussetzung als nicht mehr erfüllt und die Garantie wird **nach einem Hinweis**
entzogen. Sachlich formuliert als Einbindung des eigenen Nachweises, ausdrücklich **kein Linktausch**
gegen eine Gegenleistung.

## 1. Wiki und Seiten

- **`wiki/konventionen.md`** (der Vertrag): siebte Voraussetzung ergänzt, „sechs Voraussetzungen"
  → „sieben", neue Spalte `garantie_siegel_url` benannt, Ausnahme für die Altbestands-Betriebe
  festgehalten. `updated` auf 2026-12-02.
- **`wiki/framework/siegel-programm.md`**: siebte Voraussetzung in der Liste, Tabelle und
  Arbeitsablauf; Entzug um den Siegel-Grund (mit vorausgehendem Hinweis) erweitert; jährliche
  Erneuerung prüft das Siegel mit; `garantie_siegel_url` in den geleerten Spalten. `updated` 2026-12-02.
- **`/festpreis-garantie/`** (indexiert, gated): siebter Listenpunkt, „sieben" statt „sechs" an
  allen Stellen, Ablauf für Betriebe an die reale Reihenfolge angepasst (Prüfung → Nachweis
  erhalten → Siegel einbinden → Garantie aktiv).
- **`/festpreis-garantie/antrag/`** (noindex, Formular): Abschnitt „Garantie-Siegel" mit Erklärung
  und einer Pflicht-Checkbox (`siegel_einbindung`), dass der Betrieb das Siegel nach der Erteilung
  einbindet und hält.

## 2. `scripts/garantie.py`

- Neuer Pflichtschalter **`--siegel-url`** beim `--erteilen`: ohne ihn bricht das Erteilen ab (vor
  jedem Schreiben), geprüft als `http(s)`-Adresse. Bei `--aendern` optional (Siegel-Seite umziehen).
- Neue Spalte **`garantie_siegel_url`** in `GARANTIE_SPALTEN`: wird beim Erteilen gesetzt, beim
  Entziehen mitgeleert, bei fehlender Schema-Spalte ergänzt.
- Vorprüfung nennt Punkt (7); Doku/`--help` auf sieben Voraussetzungen umgestellt.
- **Altbestand ausgenommen:** Alle 18 aktuell geführten Garantie-Betriebe sind eigene Betriebe; die
  Pflicht gilt nur für neue Erteilungen, sie tragen `garantie_siegel_url` nicht nach.

## 3. `scripts/siegel_pruefen.py` (neu)

Ruft je Garantie-Betrieb mit gesetzter `garantie_siegel_url` genau diese Seite ab (höflich,
generischer User-Agent, 2 s Pause) und prüft, ob dort ein Link auf die Eintragsseite des Betriebs
steht (href auf die Domain mit dem Slug **oder** das Siegelbild `/auszeichnung/<slug>.svg`).
**Meldet nur** — schreibt `listings.csv` nicht, baut und liefert nichts aus, entzieht nichts. Betriebe
ohne Siegel-URL (der Altbestand) werden gezählt, nicht abgerufen. Der Entzug läuft weiter von Hand
über `garantie.py --entziehen`.

## 4. Sperre und Schema

- `garantie_siegel_url` in `PROTECTED` (`scripts/_listings_guard.py`) aufgenommen: Ein voller Neulauf
  oder `apply_exclusions.py` trägt die Siegel-Seite per Slug zurück, statt sie zu verlieren.
- `scripts/clean_listings.py` legt die Spalte bei einem frischen Gate 2 leer an (wie die übrigen
  Garantie-Spalten).

## 5. Lint und Build

- `npm run build`: durchläuft ohne Warnung über fehlende Daten (4645 Seiten, Schriftprüfung bestanden).
- Textgate `lint_copy.py --erlaube-rechtswoerter` auf `/festpreis-garantie/`: **BESTANDEN** (1608
  Wörter). Die zunächst eingefügten Gedankenstriche wurden entfernt.
- `/festpreis-garantie/antrag/` ist eine Formularseite außerhalb des gegateten Satzes (sie trägt
  schon vor dieser Änderung Gedankenstriche); der neue Abschnitt wurde dennoch gedankenstrichfrei
  gehalten.

## 6. Prüfungen (nichts geschrieben)

- Erteilen ohne `--siegel-url` bricht ab, `listings.csv` bleibt unverändert (verglichen).
- `siegel_url_wert`, `eintrag_verlinkt`, `garantie.py --liste`, `siegel_pruefen.py` (18 Betriebe,
  0 mit URL → kein Abruf) laufen wie erwartet.

## Offen

- **Deploy** erst nach Freigabe des Betreibers.
- Die Endfassung bleibt wie gehabt: Siegel wird dem Betrieb **nach** der Prüfung übergeben, die
  Garantie ist vollständig, sobald es eingebunden ist. Der operative Ablauf (wann genau
  `--siegel-url` gesetzt wird) bleibt Handarbeit des Betreibers.
