// Querformatige Variante des zentralen Garantie-Siegels (/siegel/<slug>-quer.svg). Siehe
// [slug].svg.ts. Gültig -> quer.svg, ohne Garantie/nach Entzug -> quer-ungueltig.svg (grau).
import type { APIRoute } from 'astro';
import { loadDirectory } from '../../lib/load.mjs';
import gueltig from '../../data/siegel/quer.svg?raw';
import ungueltig from '../../data/siegel/quer-ungueltig.svg?raw';

export function getStaticPaths() {
  const { listings } = loadDirectory();
  return listings.map((l) => ({ params: { slug: l.slug } }));
}

export const GET: APIRoute = ({ params }) => {
  const { listings } = loadDirectory();
  const l = listings.find((x) => x.slug === params.slug);
  const svg = l && l.geprueft ? gueltig : ungueltig;
  return new Response(svg, {
    headers: { 'Content-Type': 'image/svg+xml; charset=utf-8', 'Cache-Control': 'public, max-age=86400' },
  });
};
