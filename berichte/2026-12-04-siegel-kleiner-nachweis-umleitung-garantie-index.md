# Siegel verkleinert, Nachweis-Seiten umgeleitet, Garantie-Einträge indexierbar

**Datum** 2026-12-04 · **Status: gebaut, Vorschau ausgeliefert, Produktion wartet auf Freigabe**

## 1. Siegel-Dateigröße (Ziel < 30 KB je Datei)

Kein eingebettetes Rasterbild (`<image>`, `data:image`, base64) — die Siegel sind **rein
vektoriell** (Schrift als Pfade). Verkleinert mit **svgo** plus **ganzzahligen Koordinaten**
(`PREC=0` im Generator); optisch kein Unterschied (bei 400 px und 80 px geprüft).

| Variante | vorher | nachher |
|---|---|---|
| `round.svg` | 45.532 B | **23.473 B** |
| `round-kompakt.svg` | 18.617 B | **10.968 B** |
| `quer.svg` | 41.477 B | **22.784 B** |
| `quer-ungueltig.svg` | 41.477 B | **22.733 B** |
| `ungueltig.svg` | 36.820 B | **19.032 B** |

Jede Variante unter 30 KB. `generate.mjs` erzeugt künftig die kleine Fassung (svgo integriert,
`convertPathData` abgeschaltet wegen eines svgo-Absturzes auf Glyphen-Pfaden; Rest greift).
Abhängigkeit: `npm i opentype.js svgo`. README angepasst.

## 2. Umleitung der alten Nachweis-SEITEN

Zuvor leitete `/auszeichnung/*` pauschal auf `/siegel/:splat` — das schickte auch die HTML-Seite
`/auszeichnung/<slug>/` auf das nicht existierende `/siegel/<slug>/` (404). Jetzt:

- **Seiten** `/auszeichnung/<slug>/` → **301 auf die jeweilige Eintragsseite** (18 Zeilen, aus den
  Daten erzeugt, in `astro.config.mjs` **vor** dem Bild-Platzhalter einsortiert — Cloudflare nimmt
  die erste Übereinstimmung).
- **Bilder** `/auszeichnung/<slug>.svg` und `/badge/<slug>.svg` → **301 auf `/siegel/<slug>.svg`**.

Am Vorschau-Deploy beide Fälle geprüft (siehe unten).

## 3. Garantie-Einträge indexierbar

In `load.mjs` blieb eine geprüfte Eintragsseite **ohne Beschreibung** noindex. Geändert: **jede**
Seite mit `geprueft=true` ist index und steht in der Sitemap, mit oder ohne Beschreibung — das
zentrale Siegel verlinkt auf sie, eine noindex-Seite machte diesen Link wertlos. **Neu in der
Sitemap: 0 Seiten** (alle 18 Garantie-Betriebe haben bereits eine Beschreibung und waren schon
indexiert); die Regel greift bei künftigen Garantien ohne Beschreibung. Die Eintragsseite verlinkt
prominent auf ihre Stadtseite: Brotkrumen, die Meta-Zeile direkt unter der H1 („Eintrag in
&lt;Stadt&gt;"), „Alle N Schlüsseldienste in &lt;Stadt&gt;" und der Zurück-Link.

## 4. Wiki nachgezogen

Sechs Seiten (page-sections, site-architecture, launch-lean, page-types, authority-and-links,
master-template) und index.md auf das zentrale `/siegel/`-Bild umgestellt (Freigabe nur für die
`/auszeichnung/`-Stellen). Keine `/auszeichnung/`-URL mehr in den Wiki-Seiten. index.md und log.md
fortgeschrieben.

## 5. Prüfungen

- `npm run build`: sauber, Schriftprüfung bestanden, Sitemap **2822** URLs (unverändert).
- `_redirects`: 18 Nachweis-Seiten-Umleitungen vor dem Bild-Platzhalter; dist **12.244** Dateien
  (< 20.000 Cloudflare-Grenze; die 7.592 Siegel sind nur 2 eindeutige Blobs, Cloudflare dedupliziert).
- Served Siegel: rund 23.473 B, quer 22.784 B, grau 19.032 B — alle < 30 KB.
- `lint_copy.py --erlaube-rechtswoerter` auf `/festpreis-garantie/`: **BESTANDEN** (1761 Wörter).
- **Kein Produktions-Deploy.** Vorschau auf Branch `vorschau` (noindex).
</content>
