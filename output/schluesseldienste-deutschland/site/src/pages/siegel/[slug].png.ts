// Zentrales Garantie-Siegel als PNG-Rückfall (für <picture>), je Eintrag. Drei Zustände wie in
// [slug].webp.ts (gültig / grau nach Entzug / neutraler Platzhalter), Cache 1 Stunde.
import fs from 'node:fs';
import path from 'node:path';
import { loadDirectory, entzogeneSlugs } from '../../lib/load.mjs';

const dir = path.resolve(process.cwd(), 'src/data/siegel');
const gueltig = fs.readFileSync(path.join(dir, 'siegel.png'));
const ungueltig = fs.readFileSync(path.join(dir, 'ungueltig.png'));
const platzhalter = fs.readFileSync(path.join(dir, 'platzhalter.png'));

export function getStaticPaths() {
  const { listings } = loadDirectory();
  return listings.map((l) => ({ params: { slug: l.slug } }));
}

export const GET = ({ params }) => {
  const { listings } = loadDirectory();
  const l = listings.find((x) => x.slug === params.slug);
  const body = l && l.geprueft ? gueltig : (entzogeneSlugs().has(params.slug) ? ungueltig : platzhalter);
  return new Response(body, {
    headers: { 'Content-Type': 'image/png', 'Cache-Control': 'public, max-age=3600' },
  });
};
