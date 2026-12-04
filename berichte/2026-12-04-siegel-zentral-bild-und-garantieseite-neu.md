# Garantie-Siegel als zentrales Bild, neue Garantie-Seite

**Datum** 2026-12-04 · **Status: gebaut, noch nicht ausgeliefert** (Deploy wartet auf Freigabe)

Freigabe erteilt für die Änderung von `konventionen.md`, `siegel-programm.md` und `CLAUDE.md`:
Das Garantie-Siegel wird künftig als zentral ausgeliefertes Bild angeboten (nicht mehr als
Inline-HTML), **ohne Preis und ohne Firmennamen**.

## Teil 1: Das Siegel (Vorlagen)

Vier Varianten als **pfadbasiertes SVG** (Schrift Roboto 700 in Pfade umgewandelt, keine externe
Schrift, kein `@font-face`), nach dem Vorbild `input/Offenes Qualitätssiegel …2026.png`:
navy Kreisring (#0f2a44) mit Lücke oben rechts, goldenes Schild mit navy Haken, „Festpreis-/
Garantie" fett navy, Jahr in Gold, unten im Bogen „geprüft von die-besten-schluesseldienste.de".

- `round.svg` (a, rund mit Domain-Bogen), `round-kompakt.svg` (b, ohne Bogen, < 120 px),
  `quer.svg` (c, Siegel links, Titel/Jahr/Domain rechts), `ungueltig.svg` (d, grau,
  „Siegel nicht mehr gültig"), dazu `quer-ungueltig.svg` (grau, quer).
- Liegen unter `templates/siegel/` mit Generator `generate.mjs` und `README.md` (Jahreswechsel:
  `node generate.mjs 2027`, braucht nur zum Erzeugen `opentype.js`). Die Jahreszahl ist der
  austauschbare Platzhalter (Generator-Argument). Build-Kopie: `site/src/data/siegel/`.

## Teil 2: Zentrale Auslieferung (ProvenExpert-Modell)

- Neue Endpoints `src/pages/siegel/[slug].svg.ts` und `[slug]-quer.svg.ts`: für **jeden** Eintrag
  erzeugt (damit die Adresse auch nach einem Entzug auflöst). Erteilte Garantie → gültiges Siegel,
  sonst/nach Entzug → graue Variante an derselben Adresse. Nicht in der Sitemap (Filter in
  `astro.config.mjs`), Cache-Header **1 Tag** (`public/_headers`, `/siegel/*`). Build erzeugt 7592
  Dateien, Build läuft sauber.
- `garantie.py --siegel [--form rund|quer]` gibt jetzt den **Einbaucode** aus:
  `<a href="<eintrag-url>"><img src="https://…/siegel/<slug>.svg" alt="Festpreis-Garantie <Jahr>, …"
  width="160" height="160" loading="lazy"></a>`. Vorschau vor der Erteilung bleibt möglich (Hinweis,
  dass die Adresse bis zur Erteilung das graue Siegel zeigt). Kein Preis, kein Firmenname.
- `siegel_pruefen.py` prüft nun, ob auf der Siegel-Seite **beides** steht: der Link auf die
  Eintragsseite **und** ein Bild aus `/siegel/`. Nur Meldung, kein Entzug. (Unit-Probe grün:
  vollständig → gefunden, nur Link oder nur Bild → unvollständig gemeldet.)

## Teil 3: Neugestaltung `/festpreis-garantie/`

Inhalt vollständig erhalten (Lint 1761 Wörter, vorher 1688), Aufbau und Optik neu mit den
Gestaltungsmarken des Design-Piloten (Karten-Radius 22 px, Karten-Schatten, Pill-Buttons, Navy/Gold):
Hero (kurze H1, Nutzen-Satz, Siegel rund groß rechts, Pill-Button, „Kostenlos · Prüfung in wenigen
Tagen · nicht kaufbar") · drei Vorteils-Karten · „So funktioniert es" in vier Schritten · die sieben
Voraussetzungen als Checkliste in Karten (2 Spalten) · Serviceversprechen als hervorgehobene Karte ·
Deckung als zwei Karten (Dienstleistung / Material) · Abschnitt `#siegel` mit runder und
querformatiger Variante nebeneinander (echte, zentral gebaute SVG, als Beispiel) · der rechtliche
Teil kompakt und sichtbar ausgeschrieben (keine Auf-/Zuklapper) · Verstoß melden. Dekor-Symbole als
Inline-SVG (keine Zeichen außerhalb des Latin-Auszugs). Auf `/festpreis-garantie/antrag/` bleibt beim
Siegel-Häkchen der Link auf `#siegel`. Screenshots Desktop und Mobil geprüft.

## Prüfungen

- `npm run build`: sauber, Schriftprüfung bestanden, Sitemap **2822** URLs (`/siegel/` und
  `/auszeichnung/` nicht enthalten; `/festpreis-garantie/` einmal; `antrag` noindex).
- `lint_copy.py --erlaube-rechtswoerter` auf `/festpreis-garantie/`: **BESTANDEN**, keine
  Gedankenstriche.
- `garantie.py --siegel` (rund/quer, erteilt/Vorschau) und `siegel_pruefen.py` getestet.
- **Kein Deploy.** Wartet auf Freigabe; danach `check_live.py … --expect-urls 2822`.

Legacy-Hinweis: der alte Endpoint `/auszeichnung/[slug].svg` (Preis-Nachweis) bleibt vorerst
unangetastet; das neue Siegel läuft über `/siegel/`.
</content>
