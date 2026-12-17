// Garantie-Siegel aus der Originalgrafik (Rastergenerator).
//
// Quelle: templates/siegel/vorlage.png — Daniels Siegel mit transparentem Hintergrund, quadratisch.
// Erzeugt je vier Dateien in templates/siegel/ UND in der Build-Kopie site/src/data/siegel/:
//   siegel.webp / siegel.png        – das gültige Siegel (640×640, transparent)
//   ungueltig.webp / ungueltig.png  – dieselbe Grafik entsättigt, aufgehellt, mit schrägem Band
//                                     „nicht mehr gültig" (Roboto 700, als Pfad eingebrannt)
//
// Abhängigkeiten (nur zum Erzeugen): `npm i sharp opentype.js`. Die Schrift des Bandes kommt aus
// der selbst gehosteten Roboto-700 des Site-Projekts und wird in Pfade umgewandelt, damit das
// Ergebnis nicht von einer System-Schrift abhängt.
//
// Jahreswechsel: neue Vorlage nach templates/siegel/vorlage.png legen (das Jahr steht IM Bild),
// dann `node generate-raster.mjs` laufen lassen. Anderer Vorlagepfad: als erstes Argument angeben.
//
// Der alte SVG-Generator (generate.mjs, round/quer-Varianten) ist stillgelegt und wird nicht mehr
// ausgeliefert; die Siegel-Endpunkte liefern .webp/.png.

import sharp from 'sharp';
import opentype from 'opentype.js';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const SIZE = 640;
const vorlage = process.argv[2] || path.join(here, 'vorlage.png');
const siteSiegel = path.resolve(here, '../../output/schluesseldienste-deutschland/site/src/data/siegel');
const outDirs = [here, siteSiegel];
const robotoWoff = path.resolve(here, '../../output/schluesseldienste-deutschland/site/node_modules/@fontsource/roboto/files/roboto-latin-700-normal.woff');

// Zielgrößen: siegel.webp < 40 KB, siegel.png < 80 KB. Die Qualität wird je Datei so weit gesenkt,
// bis das Ziel erreicht ist (beginnend hoch, damit die Schrift so scharf wie möglich bleibt). So
// greift die Grenze auch bei einer anderen Vorlage zum Jahreswechsel.
const WEBP_LIMIT = 39000;
const PNG_LIMIT = 80 * 1024;
const WEBP_QUALITIES = [88, 84, 80, 76, 72, 68, 64, 60];
const PNG_QUALITIES = [90, 80, 70, 60, 50, 40, 32];

// opentype.js: ältere Versionen haben loadSync, neuere nur noch parse(ArrayBuffer). Beides bedienen.
function ladeFont(p) {
  const b = fs.readFileSync(p);
  if (typeof opentype.parse === 'function') {
    return opentype.parse(b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength));
  }
  return opentype.loadSync(p);
}
const font = ladeFont(robotoWoff);

// Höchste Qualität aus der Liste, die unter das Limit passt; sonst die kleinste (mit Warnung).
async function unterGrenze(mach, limit, qualities, was) {
  let letzte;
  for (const q of qualities) {
    const buf = await mach(q);
    letzte = { buf, q };
    if (buf.length <= limit) return letzte;
  }
  console.warn(`WARNUNG: ${was} bleibt bei Qualität ${letzte.q} mit ${letzte.buf.length} B über dem Limit ${limit} B`);
  return letzte;
}

// Schräges Band als SVG mit Roboto-Pfaden, über die Grafik gelegt. Text und Bandfarbe je Variante:
// rot „nicht mehr gültig" (Entzug), neutrales Schiefergrau „in Prüfung" (Platzhalter, keine
// Gültigkeitsaussage).
function bandSvg(text = 'nicht mehr gültig', fill = '#b22a1c') {
  const fsz = 56;
  const p = font.getPath(text, 0, 0, fsz);
  const bb = p.getBoundingBox();
  const tw = bb.x2 - bb.x1;
  const th = bb.y2 - bb.y1;
  const tx = -(bb.x1 + tw / 2);
  const ty = -(bb.y1 + th / 2);
  const bandH = th * 2.2;
  const bandW = SIZE * 1.6;
  const angle = -22;
  return Buffer.from(
    `<svg xmlns="http://www.w3.org/2000/svg" width="${SIZE}" height="${SIZE}" viewBox="0 0 ${SIZE} ${SIZE}">` +
    `<g transform="translate(${SIZE / 2},${SIZE / 2}) rotate(${angle})">` +
    `<rect x="${-bandW / 2}" y="${-bandH / 2}" width="${bandW}" height="${bandH}" rx="6" fill="${fill}" fill-opacity="0.93"/>` +
    `<g transform="translate(${tx.toFixed(1)},${ty.toFixed(1)})" fill="#ffffff"><path d="${p.toPathData(1)}"/></g>` +
    `</g></svg>`
  );
}

async function run() {
  const quadrat = { fit: 'contain', background: { r: 0, g: 0, b: 0, alpha: 0 } };

  // Gültig: Original auf 640 skaliert, transparent.
  const gueltigBuf = await sharp(vorlage).resize(SIZE, SIZE, quadrat).toBuffer();

  // Ungültig (nur nach echtem Entzug): entsättigt, aufgehellt, rotes Band „nicht mehr gültig".
  const ungueltigBuf = await sharp(vorlage)
    .resize(SIZE, SIZE, quadrat)
    .modulate({ saturation: 0, brightness: 1.14 })
    .composite([{ input: bandSvg('nicht mehr gültig', '#b22a1c'), top: 0, left: 0 }])
    .toBuffer();

  // Platzhalter (Betrieb hatte nie eine Garantie): entsättigt, leicht aufgehellt, neutrales
  // schiefergraues Band „in Prüfung" — ohne jede Gültigkeits- oder Ungültigkeitsaussage.
  const platzhalterBuf = await sharp(vorlage)
    .resize(SIZE, SIZE, quadrat)
    .modulate({ saturation: 0, brightness: 1.08 })
    .composite([{ input: bandSvg('in Prüfung', '#5a6b7b'), top: 0, left: 0 }])
    .toBuffer();

  const schreiben = async (buf, name) => {
    const webp = await unterGrenze(
      (q) => sharp(buf).webp({ quality: q, alphaQuality: 100, effort: 6 }).toBuffer(),
      WEBP_LIMIT, WEBP_QUALITIES, `${name}.webp`);
    const png = await unterGrenze(
      (q) => sharp(buf).png({ quality: q, compressionLevel: 9, effort: 10, palette: true }).toBuffer(),
      PNG_LIMIT, PNG_QUALITIES, `${name}.png`);
    for (const dir of outDirs) {
      fs.mkdirSync(dir, { recursive: true });
      fs.writeFileSync(path.join(dir, `${name}.webp`), webp.buf);
      fs.writeFileSync(path.join(dir, `${name}.png`), png.buf);
    }
    console.log(`${name}.webp ${webp.buf.length} B (q${webp.q})   ${name}.png ${png.buf.length} B (q${png.q})`);
  };

  await schreiben(gueltigBuf, 'siegel');
  await schreiben(ungueltigBuf, 'ungueltig');
  await schreiben(platzhalterBuf, 'platzhalter');
}

run().catch((e) => { console.error('FEHLER', e.message); process.exit(1); });
