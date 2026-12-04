// Siegel-Generator für die Festpreis-Garantie. Baut die vier Siegel-Varianten als
// pfadbasierte SVG (Schrift in Pfade umgewandelt, keine externe Schrift). Braucht opentype.js
// (`npm i opentype.js svgo`) und die selbst gehostete Roboto-700-Schrift aus dem Site-Projekt.
// svgo verkleinert die Ausgabe; mit PREC=0 (ganzzahlige Koordinaten) bleibt jede Variante unter 30 KB.
// Aufruf:  node generate.mjs [JAHR] [OUT-DIR]
//   ohne OUT-DIR schreibt es nach templates/siegel/ UND nach
//   output/schluesseldienste-deutschland/site/src/data/siegel/ (beide committet).
// Jahreswechsel: `node generate.mjs 2027` und neu bauen. Siehe README.md.
import opentype from 'opentype.js';
import { optimize } from 'svgo';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

// Nachbearbeitung: svgo verkleinert die pfadbasierten SVG (Zahlenpräzision, Leerraum, tote Attribute)
// ohne sichtbaren Unterschied. viewBox und die Barrierefreiheit (role/aria-label) bleiben erhalten.
function verkleinern(svg) {
  // convertPathData ist abgeschaltet: es stürzt bei diesen Glyphen-Pfaden ab (reflectPoint-Bug) und
  // würde ohnehin wenig bringen, weil die Koordinaten schon mit PREC=1 erzeugt werden. Der Rest von
  // svgo (Leerraum, Transform-Zahlen, tote Attribute) verkleinert sichtbar nichts weg.
  return optimize(svg, {
    multipass: true,
    floatPrecision: 1,
    plugins: [{
      name: 'preset-default',
      params: { overrides: { removeViewBox: false, cleanupIds: false, convertPathData: false } },
    }],
  }).data;
}

const FONT = process.env.ROBOTO ||
  '/home/dan/directory/blueprint/output/schluesseldienste-deutschland/site/node_modules/@fontsource/roboto/files/roboto-latin-700-normal.woff';
const font = opentype.loadSync(FONT);

const NAVY = '#0f2a44';
const GOLD = '#c1952e';
const GREY = '#8b9099';
const DISC = '#ffffff';
const DISCLINE = '#e4e7ea';
const PREC = 0;

// Deckt die Schrift alle Zeichen ab?
function checkGlyphs(str) {
  const miss = [...new Set([...str])].filter(c => c !== ' ' && font.charToGlyph(c).index === 0);
  if (miss.length) console.error('FEHLENDE GLYPHEN:', miss.join(' '));
}

// Gerader, horizontal zentrierter Text -> Pfad-d, zentriert um x=cx, Baseline y
function centeredPath(text, size, cx, y) {
  const w = font.getAdvanceWidth(text, size);
  const p = font.getPath(text, cx - w / 2, y, size);
  return { d: p.toPathData(PREC), w };
}

// Text auf einem Bogen (unten, konkav nach oben, von links nach rechts lesbar).
// a = Uhrzeigerwinkel in Grad, 0 = oben (12 Uhr), im Uhrzeigersinn. Punkt: x=cx+R*sin, y=cy-R*cos.
function arcTextBottom(text, size, cx, cy, R, spanTargetDeg) {
  // Glyphenbreiten
  const chars = [...text];
  const widths = chars.map(c => font.getAdvanceWidth(c, size));
  const total = widths.reduce((a, b) => a + b, 0);
  // Winkel pro Längeneinheit: rad = len / R
  const toDeg = (len) => (len / R) * 180 / Math.PI;
  const totalDeg = toDeg(total);
  // Start links: a = 180 + totalDeg/2, nach rechts abnehmend
  let aStart = 180 + totalDeg / 2;
  let acc = 0;
  const parts = [];
  for (let i = 0; i < chars.length; i++) {
    const c = chars[i];
    const wch = widths[i];
    const aCenter = aStart - toDeg(acc + wch / 2); // Grad
    acc += wch;
    if (c === ' ') continue;
    const aRad = aCenter * Math.PI / 180;
    const px = cx + R * Math.sin(aRad);
    const py = cy - R * Math.cos(aRad);
    // Glyph um x zentriert, Baseline 0
    const gp = font.getPath(c, -wch / 2, 0, size);
    const d = gp.toPathData(PREC);
    const rot = aCenter - 180; // bei 180 (unten) aufrecht
    parts.push(`<g transform="translate(${px.toFixed(1)},${py.toFixed(1)}) rotate(${rot.toFixed(1)})"><path d="${d}"/></g>`);
  }
  return parts.join('');
}

// Ring mit Lücke oben rechts (Uhrzeigerwinkel), als Pfad (Bogen im Uhrzeigersinn von a1 nach a2)
function ringGap(cx, cy, r, aGapStart, aGapEnd) {
  // Ring von aGapEnd im Uhrzeigersinn bis aGapStart (also um die Lücke herum)
  const pt = (a) => {
    const rad = a * Math.PI / 180;
    return [cx + r * Math.sin(rad), cy - r * Math.cos(rad)];
  };
  const [x1, y1] = pt(aGapEnd);
  const [x2, y2] = pt(aGapStart);
  // große Bogenrichtung: von aGapEnd (z.B. 68) im Uhrzeigersinn herum bis aGapStart (z.B. 30+360)
  return `M ${x1.toFixed(2)} ${y1.toFixed(2)} A ${r} ${r} 0 1 1 ${x2.toFixed(2)} ${y2.toFixed(2)}`;
}

// Gold-Schild mit navy Haken, zentriert bei (x,y), Höhe h
function shield(x, y, h, fill = GOLD, check = NAVY) {
  const w = h * 0.82;
  // Schildpfad (oben gerade, unten Spitze), lokal um (0,0) zentriert
  const hw = w / 2, ht = h / 2;
  const d = `M ${-hw} ${-ht} L ${hw} ${-ht} L ${hw} ${ht * 0.25} `
          + `Q ${hw} ${ht * 0.7} 0 ${ht} Q ${-hw} ${ht * 0.7} ${-hw} ${ht * 0.25} Z`;
  // Haken
  const ck = `M ${-w * 0.26} ${-h * 0.02} L ${-w * 0.06} ${h * 0.18} L ${w * 0.30} ${-h * 0.20}`;
  return `<g transform="translate(${x},${y})">`
       + `<path d="${d}" fill="${fill}"/>`
       + `<path d="${ck}" fill="none" stroke="${check}" stroke-width="${h * 0.12}" stroke-linecap="round" stroke-linejoin="round"/>`
       + `</g>`;
}

// ---------- Varianten ----------

function roundValid(year, { compact = false } = {}) {
  const S = 400, cx = 200, cy = 200;
  const discR = 196, ringR = 168;
  checkGlyphs('Festpreis-Garantie' + year + 'geprüft von die-besten-schluesseldienste.de');
  const titleTop = centeredPath('Festpreis-', 70, cx, 175);
  const titleBot = centeredPath('Garantie', 70, cx, 240);
  const yr = centeredPath(String(year), 54, cx, 300);
  let svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${S} ${S}" role="img" aria-label="Festpreis-Garantie ${year}, geprüft von die-besten-schluesseldienste.de">`;
  svg += `<circle cx="${cx}" cy="${cy}" r="${discR}" fill="${DISC}" stroke="${DISCLINE}" stroke-width="2"/>`;
  svg += `<path d="${ringGap(cx, cy, ringR, 30, 68)}" fill="none" stroke="${NAVY}" stroke-width="5" stroke-linecap="round"/>`;
  // Schild in der Lücke bei ~49°
  const aS = 49 * Math.PI / 180;
  svg += shield(cx + ringR * Math.sin(aS), cy - ringR * Math.cos(aS), 48);
  svg += `<path d="${titleTop.d}" fill="${NAVY}"/>`;
  svg += `<path d="${titleBot.d}" fill="${NAVY}"/>`;
  svg += `<path d="${yr.d}" fill="${GOLD}"/>`;
  if (!compact) {
    svg += `<g fill="${NAVY}">` + arcTextBottom('geprüft von die-besten-schluesseldienste.de', 20, cx, cy, 150, 0) + `</g>`;
  }
  svg += `</svg>`;
  return svg;
}

// quer: Siegel links, Titel + Jahr + Domain rechts; Breite dynamisch (kein Beschnitt)
function quer(year, valid = true) {
  const H = 150, cx = 75, cy = 75, ringR = 60, discR = 70;
  const col = valid ? NAVY : GREY;
  const gold = valid ? GOLD : GREY;
  const tx = 158;
  const titleSize = 29, yearSize = 24, domSize = 15;
  const titleW = font.getAdvanceWidth('Festpreis-Garantie', titleSize);
  const yw = font.getAdvanceWidth(`${year}`, yearSize);
  const domStr = '· die-besten-schluesseldienste.de';
  const domW = font.getAdvanceWidth(domStr, domSize);
  const rightEdge = Math.max(tx + titleW, tx + yw + 8 + domW);
  const W = Math.ceil(rightEdge + 18);
  let svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" role="img" aria-label="Festpreis-Garantie ${year}, geprüft von die-besten-schluesseldienste.de">`;
  svg += `<circle cx="${cx}" cy="${cy}" r="${discR}" fill="${valid ? DISC : '#f4f5f6'}" stroke="${valid ? DISCLINE : '#d9dde1'}" stroke-width="2"/>`;
  svg += `<path d="${ringGap(cx, cy, ringR, 30, 68)}" fill="none" stroke="${col}" stroke-width="4" stroke-linecap="round"/>`;
  const aS = 49 * Math.PI / 180;
  svg += shield(cx + ringR * Math.sin(aS), cy - ringR * Math.cos(aS), 24, gold, valid ? NAVY : '#f4f5f6');
  const fg = centeredPath('FG', 40, cx, cy + 14);
  svg += `<path d="${fg.d}" fill="${col}"/>`;
  const l1 = font.getPath('Festpreis-Garantie', tx, 66, titleSize);
  svg += `<path d="${l1.toPathData(PREC)}" fill="${col}"/>`;
  const l2 = font.getPath(`${year}`, tx, 100, yearSize);
  svg += `<path d="${l2.toPathData(PREC)}" fill="${gold}"/>`;
  const dom = font.getPath(domStr, tx + yw + 8, 98, domSize);
  svg += `<path d="${dom.toPathData(PREC)}" fill="${col}"/>`;
  svg += `</svg>`;
  return svg;
}

function roundInvalid(year) {
  const S = 400, cx = 200, cy = 200, discR = 196, ringR = 168;
  const t1 = centeredPath('Siegel', 62, cx, 170);
  const t2 = centeredPath('nicht mehr', 44, cx, 220);
  const t3 = centeredPath('gültig', 44, cx, 262);
  let svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${S} ${S}" role="img" aria-label="Siegel nicht mehr gültig">`;
  svg += `<circle cx="${cx}" cy="${cy}" r="${discR}" fill="#f4f5f6" stroke="#d9dde1" stroke-width="2"/>`;
  svg += `<circle cx="${cx}" cy="${cy}" r="${ringR}" fill="none" stroke="${GREY}" stroke-width="5"/>`;
  svg += `<path d="${t1.d}" fill="${GREY}"/><path d="${t2.d}" fill="${GREY}"/><path d="${t3.d}" fill="${GREY}"/>`;
  svg += `<g fill="${GREY}">` + arcTextBottom('die-besten-schluesseldienste.de', 20, cx, cy, 150, 0) + `</g>`;
  svg += `</svg>`;
  return svg;
}

const year = parseInt(process.argv[2] || '2026', 10);
const here = path.dirname(fileURLToPath(import.meta.url));
const outDirs = process.argv[3]
  ? [process.argv[3]]
  : [here, path.resolve(here, '../../output/schluesseldienste-deutschland/site/src/data/siegel')];
const files = {
  'round.svg': roundValid(year),
  'round-kompakt.svg': roundValid(year, { compact: true }),
  'quer.svg': quer(year, true),
  'quer-ungueltig.svg': quer(year, false),
  'ungueltig.svg': roundInvalid(year),
};
for (const dir of outDirs) {
  fs.mkdirSync(dir, { recursive: true });
  for (const [name, svg] of Object.entries(files)) {
    const klein = verkleinern(svg);
    fs.writeFileSync(path.join(dir, name), klein);
    console.log('geschrieben', path.join(dir, name), klein.length, 'B (roh', svg.length + ')');
  }
}
