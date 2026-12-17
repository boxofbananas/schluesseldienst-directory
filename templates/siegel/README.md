# Garantie-Siegel (zentral ausgeliefert, Raster aus der Originalgrafik)

Das Siegel der **Festpreis-Garantie** wird wie bei ProvenExpert **zentral als Bild** ausgeliefert:
der Betrieb bindet eine feste Adresse `https://die-besten-schluesseldienste.de/siegel/<slug>.webp`
(mit PNG-Rückfall `…/siegel/<slug>.png`) ein, das Verzeichnis entscheidet beim Ausliefern, welche der
drei Varianten kommt (gültig / grau nach Entzug / neutraler Platzhalter). Das Siegel trägt **keinen
Preis und keinen Firmennamen** — nur Marke, Jahr und die Domain, genau wie die Vorlage.

## Quelle und Dateien

- `vorlage.png` — die Originalgrafik (quadratisch, transparenter Hintergrund). Das Jahr steht **im
  Bild**; zum Jahreswechsel eine neue Vorlage ablegen.
- `siegel.webp` / `siegel.png` — das gültige Siegel, 640×640, transparent.
- `ungueltig.webp` / `ungueltig.png` — dieselbe Grafik entsättigt, aufgehellt, mit schrägem **rotem**
  Band „nicht mehr gültig" (Roboto 700, als Pfad eingebrannt). **Nur nach echtem Entzug** (ein
  „entzogen" im `garantie-hauptbuch.csv`).
- `platzhalter.webp` / `platzhalter.png` — dieselbe Grafik entsättigt, mit neutralem **schiefergrauem**
  Band „in Prüfung", **ohne jede Gültigkeits- oder Ungültigkeitsaussage**. Für Betriebe, die **nie**
  eine Garantie hatten; so steht bei niemandem versehentlich „nicht mehr gültig".

Welche Variante ein Betrieb bekommt, entscheiden die Siegel-Endpunkte (`src/pages/siegel/[slug].*.ts`):
`geprueft` → gültig; sonst, wenn im Hauptbuch ein Entzug steht → grau; sonst → Platzhalter.

Die sechs erzeugten Dateien liegen zusätzlich als Build-Kopie unter
`output/schluesseldienste-deutschland/site/src/data/siegel/`. Von dort liest sie der Astro-Build
(`src/pages/siegel/[slug].webp.ts` und `[slug].png.ts`) und liefert je Betrieb die gültige oder die
graue Variante aus. **Beide Orte zusammen pflegen** — der Generator schreibt sie in einem Lauf.

Dateigrößen: `siegel.webp` < 40 KB, `siegel.png` < 80 KB (die Qualität wird je Datei automatisch so
weit gesenkt, bis das Ziel erreicht ist). Der alte SVG-Generator und die quer-Variante sind
stillgelegt und werden nicht mehr ausgeliefert.

## Erzeugen / Jahreswechsel

```
cd templates/siegel
npm i sharp opentype.js      # einmalig, nur zum Erzeugen
node generate-raster.mjs     # liest vorlage.png, schreibt templates/siegel/ UND die Build-Kopie
```

Eine andere Vorlage: Pfad als Argument (`node generate-raster.mjs /pfad/zur/neuen.png`). Die Schrift
des Bandes zieht der Generator aus der selbst gehosteten Roboto-700 des Site-Projekts und wandelt sie
in Pfade um, damit das Ergebnis nicht von einer System-Schrift abhängt. `sharp` und `opentype.js`
gehören **nicht** zu den Abhängigkeiten der Website; sie werden nur hier zum Erzeugen gebraucht.

Danach Gate 5 neu bauen und ausliefern.
</content>
