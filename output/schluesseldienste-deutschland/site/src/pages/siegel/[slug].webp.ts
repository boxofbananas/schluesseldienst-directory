// Zentrales Garantie-Siegel als WebP, je Eintrag (ProvenExpert-Modell). Drei Zustände an derselben
// Adresse: erteilte Garantie -> gültiges (farbiges) Siegel; echter Entzug im Hauptbuch -> graue
// Fassung „nicht mehr gültig"; nie eine Garantie gehabt -> neutraler Platzhalter „in Prüfung" (ohne
// Gültigkeitsaussage). Nicht in der Sitemap (Filter in astro.config.mjs). Cache kurz (1 Stunde, hier
// und in public/_headers, /siegel/*), damit ein Wechsel schnell auf fremden Seiten wirkt; nach jedem
// Erteilen/Ändern/Entziehen leert garantie.py zusätzlich den Cloudflare-Cache dieser beiden URLs.
import fs from 'node:fs';
import path from 'node:path';
import { loadDirectory, entzogeneSlugs } from '../../lib/load.mjs';

const dir = path.resolve(process.cwd(), 'src/data/siegel');
const gueltig = fs.readFileSync(path.join(dir, 'siegel.webp'));
const ungueltig = fs.readFileSync(path.join(dir, 'ungueltig.webp'));
const platzhalter = fs.readFileSync(path.join(dir, 'platzhalter.webp'));

export function getStaticPaths() {
  const { listings } = loadDirectory();
  return listings.map((l) => ({ params: { slug: l.slug } }));
}

export const GET = ({ params }) => {
  const { listings } = loadDirectory();
  const l = listings.find((x) => x.slug === params.slug);
  const body = l && l.geprueft ? gueltig : (entzogeneSlugs().has(params.slug) ? ungueltig : platzhalter);
  return new Response(body, {
    headers: { 'Content-Type': 'image/webp', 'Cache-Control': 'public, max-age=3600' },
  });
};
