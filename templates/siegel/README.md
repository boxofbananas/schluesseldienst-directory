# Garantie-Siegel (zentral ausgeliefert, pfadbasiert)

Das Siegel der **Festpreis-Garantie** wird wie bei ProvenExpert **zentral als Bild** ausgeliefert:
der Betrieb bindet eine feste Adresse `https://die-besten-schluesseldienste.de/siegel/<slug>.svg`
ein, das Verzeichnis entscheidet beim Ausliefern, ob das gültige oder das ungültige Siegel kommt.
Das Siegel trägt **keinen Preis und keinen Firmennamen** — nur Marke, Jahr und die Domain.

## Dateien

- `round.svg` — Variante **a**, rund wie die Vorlage (`input/Offenes Qualitätssiegel …png`),
  mit Domain-Bogen unten. Standard für den Einbau.
- `round-kompakt.svg` — Variante **b**, rund ohne Domain-Bogen, für Darstellung unter ~120 px.
- `quer.svg` — Variante **c**, querformatig: Siegel links, „Festpreis-Garantie <Jahr>" und die
  Domain rechts.
- `quer-ungueltig.svg` — querformatig in neutralem Grau, Zustand „nicht mehr gültig".
- `ungueltig.svg` — Variante **d**, rund in neutralem Grau, „Siegel nicht mehr gültig".

Alle Texte sind in **Pfade** umgewandelt (keine externe Schrift, kein `@font-face`), damit das
Bild überall gleich aussieht. Schrift: **Roboto 700** (SIL-OFL, dieselbe Familie wie die Website).

Die gleichen Dateien liegen als Build-Kopie unter
`output/schluesseldienste-deutschland/site/src/data/siegel/`. Von dort liest sie der Astro-Build
(`src/pages/siegel/[slug].svg.ts` und `[slug]-quer.svg.ts`) und liefert je Betrieb die gültige oder
die graue Variante aus. **Beide Orte zusammen pflegen** — der Generator schreibt sie in einem Lauf.

## Jahreswechsel

Die Jahreszahl ist kein Text, sondern als Pfad eingebaut; der „Platzhalter" ist das Jahr-Argument
des Generators. Zum Wechsel:

```
cd templates/siegel
npm i opentype.js svgo       # einmalig, nur zum Erzeugen (svgo verkleinert die SVG)
node generate.mjs 2027       # schreibt templates/siegel/ UND die Build-Kopie
```

Danach Gate 5 neu bauen und ausliefern. `opentype.js` gehört **nicht** zu den Abhängigkeiten der
Website; es wird nur hier zum Erzeugen gebraucht. Die Roboto-Schrift zieht der Generator aus dem
Site-Projekt (`node_modules/@fontsource/roboto/.../roboto-latin-700-normal.woff`); liegt sie
woanders, `ROBOTO=/pfad/zur.woff` setzen.
</content>
