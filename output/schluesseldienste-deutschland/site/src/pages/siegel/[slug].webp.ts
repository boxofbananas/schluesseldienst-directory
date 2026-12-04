// Zentrales Garantie-Siegel als WebP, je Eintrag (ProvenExpert-Modell): erteilte Garantie → gültiges
// Siegel, sonst/nach Entzug die graue Fassung an derselben Adresse. Nicht in der Sitemap
// (Filter in astro.config.mjs), Cache 1 Tag (public/_headers, /siegel/*).
import fs from 'node:fs';
import path from 'node:path';
import { loadDirectory } from '../../lib/load.mjs';

const dir = path.resolve(process.cwd(), 'src/data/siegel');
const gueltig = fs.readFileSync(path.join(dir, 'siegel.webp'));
const ungueltig = fs.readFileSync(path.join(dir, 'ungueltig.webp'));

export function getStaticPaths() {
  const { listings } = loadDirectory();
  return listings.map((l) => ({ params: { slug: l.slug } }));
}

export const GET = ({ params }) => {
  const { listings } = loadDirectory();
  const l = listings.find((x) => x.slug === params.slug);
  const body = l && l.geprueft ? gueltig : ungueltig;
  return new Response(body, {
    headers: { 'Content-Type': 'image/webp', 'Cache-Control': 'public, max-age=86400' },
  });
};
