import { defineConfig } from 'astro/config';
import sitemap from '@astrojs/sitemap';
import fs from 'node:fs';
import { loadSite, loadDirectory } from './src/lib/load.mjs';

// Launch lean (wiki/seo/launch-lean.md): dünne Eintragsseiten, die Siegel-Nachweise und die Seiten
// zu Eintrag, Premium und Recht werden gebaut, bleiben aber aus der Sitemap. Die Seiten selbst
// setzen <meta name="robots" content="noindex"> aus denselben Daten.
const site = loadSite();
const dir = loadDirectory();
const noindex = dir.noindexPaths; // Menge absoluter Pfade wie "/firma/bayern/nuernberg/..."
// Das Ratgeber-Verzeichnis bleibt aus der Sitemap, solange es keine echte Ratgeberseite gibt.
const resources = fs.existsSync('./src/pages/ratgeber') ? fs.readdirSync('./src/pages/ratgeber').filter((f) => f.endsWith('.md') && !f.startsWith('_')) : [];
if (resources.length === 0) noindex.add('/ratgeber/');
// Cloudflare Pages liest dist/_redirects. /firma/ allein geht auf die Blätterseite, eine Adresse
// /firma/<bundesland>/ auf die Bundesland-Seite und /firma/<bundesland>/<stadt>/ (ohne Betrieb) auf
// die Stadtseite. /verzeichnis/ ist eine echte Seite.
// Die alten Garantie-Nachweis-SEITEN /auszeichnung/<slug>/ (HTML, je Betrieb mit Garantie) leiten auf
// die jeweilige Eintragsseite — nicht auf /siegel/<slug>/, das es nicht gibt. Aus den Daten erzeugt,
// vor dem Bild-Platzhalter /auszeichnung/* einsortiert (Cloudflare: erste Übereinstimmung gewinnt).
const nachweisSeiten = dir.listings.filter((l) => l.geprueft).map((l) => `/auszeichnung/${l.slug}/ ${l.path} 301`);
const redirects = [
  '/firma /verzeichnis/ 301',
  '/firma/ /verzeichnis/ 301',
  '/firma/:bundesland/ /verzeichnis/:bundesland/ 301',
  '/firma/:bundesland/:stadt/ /verzeichnis/:bundesland/:stadt/ 301',
  // Die alten englischen Adressen der Vorlage, falls die Website schon einmal unter ihnen lief.
  '/directory/* /verzeichnis/:splat 301',
  '/company/* /firma/:splat 301',
  '/services/* /leistungen/:splat 301',
  // Der alte Garantie-Nachweis trug einen Preis und ist abgeschafft. Die SEITEN gehen (oben, aus den
  // Daten) auf die Eintragsseite, die BILDER (/auszeichnung/<slug>.svg, /badge/<slug>.svg) auf das neue,
  // preisfreie zentrale Siegel. /badge/ war der englische Alias.
  ...nachweisSeiten,
  '/badge/* /siegel/:splat 301',
  '/auszeichnung/* /siegel/:splat 301',
  '/claim/ /eintrag-beanspruchen/ 301',
  '/featured/ /premium/ 301',
  '/about/ /ueber-uns/ 301',
  '/contact/ /kontakt/ 301',
  '/privacy/ /datenschutz/ 301',
  '/terms/ /agb/ 301',
  '/search/ /suche/ 301',
  '/resources/* /ratgeber/:splat 301',
  // Das Programm hiess vor dem Umbau am 2026-11-03 "Siegel"; die Adressen bleiben erreichbar.
  '/siegel/antrag/ /festpreis-garantie/antrag/ 301',
  '/siegel/ /festpreis-garantie/ 301',
];
fs.writeFileSync('./public/_redirects', redirects.join('\n') + '\n');

export default defineConfig({
  site: `https://${site.domain}`,
  trailingSlash: 'always',
  build: { format: 'directory' },
  integrations: [
    sitemap({
      filter: (page) => {
        const path = new URL(page).pathname;
        // Bild-Adressen (zentrales Garantie-Siegel, Garantie-Nachweis) gehören nicht in die Sitemap.
        if (path.startsWith('/siegel/') || path.startsWith('/auszeichnung/')) return false;
        return !noindex.has(path);
      },
    }),
  ],
});
