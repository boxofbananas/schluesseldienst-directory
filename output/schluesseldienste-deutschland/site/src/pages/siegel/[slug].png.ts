// Zentrales Garantie-Siegel als PNG-Rückfall (für <picture>), je Eintrag. Siehe [slug].webp.ts.
import fs from 'node:fs';
import path from 'node:path';
import { loadDirectory } from '../../lib/load.mjs';

const dir = path.resolve(process.cwd(), 'src/data/siegel');
const gueltig = fs.readFileSync(path.join(dir, 'siegel.png'));
const ungueltig = fs.readFileSync(path.join(dir, 'ungueltig.png'));

export function getStaticPaths() {
  const { listings } = loadDirectory();
  return listings.map((l) => ({ params: { slug: l.slug } }));
}

export const GET = ({ params }) => {
  const { listings } = loadDirectory();
  const l = listings.find((x) => x.slug === params.slug);
  const body = l && l.geprueft ? gueltig : ungueltig;
  return new Response(body, {
    headers: { 'Content-Type': 'image/png', 'Cache-Control': 'public, max-age=86400' },
  });
};
