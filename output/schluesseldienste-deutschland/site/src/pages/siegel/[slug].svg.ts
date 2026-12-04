// Zentral ausgeliefertes Garantie-Siegel je Betrieb (rund), wie ProvenExpert: der Betrieb bindet
// eine feste Adresse /siegel/<slug>.svg ein, das Verzeichnis entscheidet beim Ausliefern, ob das
// gültige oder das graue Siegel kommt. Kein Preis, kein Firmenname (wiki/framework/siegel-programm.md).
// Für JEDEN Eintrag erzeugt, damit die Adresse auch nach einem Entzug auflöst und dann die graue
// Variante zeigt. Vorlagen: templates/siegel/ (pfadbasiert, Schrift in Pfade). Nicht in der Sitemap.
import type { APIRoute } from 'astro';
import { loadDirectory } from '../../lib/load.mjs';
import gueltig from '../../data/siegel/round.svg?raw';
import ungueltig from '../../data/siegel/ungueltig.svg?raw';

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
