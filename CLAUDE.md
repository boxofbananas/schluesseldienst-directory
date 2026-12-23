# Verzeichnis-Blueprint für Claude Code

Dieser Ordner ist ein **LLM-gepflegtes Wiki mit Arbeitsablauf**. Sein Zweck: aus einem
Google-Maps-Export ein geordnetes, verkaufsfähiges Branchenverzeichnis bauen. Der Mensch
liefert Material und gibt die Gates frei, du pflegst das Wiki und baust.

**Lies zuerst [[konventionen]], dann `wiki/index.md`.** `wiki/konventionen.md` ist der
verbindliche Vertrag: bei Widerspruch zu einer anderen Wiki-Seite gilt sie.

---

## 0. Berichtsformat (immer)

Beende **jeden** Bericht an den Betreiber mit einem klar abgesetzten Abschnitt in genau dieser Form:

```
=== FÜR DEN CHAT ===
...
=== ENDE ===
```

Darin steht alles, was sein Berater-Chat braucht, und **nur** das:
- Was erledigt ist, mit dem Ergebnis der Live-Prüfung.
- Was fehlgeschlagen oder offen ist.
- Jede Entscheidung, die du selbst getroffen hast, in einem Satz.
- Was von ihm erwartet wird (Klick, Freigabe, Antwort).
- Fertige Texte für Betriebe (Mails, Siegel-Code) vollständig.

Kurz, keine Code-Diffs, keine Zwischenschritte, keine Geheimnisse und keine Mailadressen von
Betrieben. Der ausführliche Bericht steht wie gehabt **vor** diesem Abschnitt; der Block fasst ihn
für die Weitergabe zusammen.

---

## 1. Was gebaut wird

**Die besten Schlüsseldienste** – ein Verzeichnis aller Schlüsseldienste in Deutschland.
Branche, Land, Domain und Herausgeber sind entschieden und stehen in [[konventionen]]. Frage
sie nicht ab, schlage keine Alternativen vor, bewerte die Branche nicht.

- Domain `die-besten-schluesseldienste.de`
- Herausgeber DOM Holding GmbH, Geschäftsführer Daniel Merz
- Branche Schlüsseldienst (Google-Maps-Kategorie `locksmith`), `niche.schemaType` = `Locksmith`
- Wichtigste Stadt Mannheim
- Build-Ordner `output/schluesseldienste-deutschland/`, kurz `<slug>`; jedes Skript nimmt
  diesen Slug als `--slug` oder in `--out`

**Drei Ebenen** statt der zwei der englischen Fassung: Startseite → bis 16 Bundesland-Seiten →
Stadtseiten → Eintragsseiten. Die URL-Tabelle in [[konventionen]] ist maßgeblich,
[[site-architecture]] führt sie aus.

Statische Astro-Site, Cloudflare Pages, aus einer CSV neu gebaut, sobald sich etwas ändert.

Warum der Betreiber sie baut, in dieser Reihenfolge:
1. Sie stärkt die eigenen Schlüsseldienst-Websites: Verzeichnis, eigene Site und
   Google-Unternehmensprofil belegen dieselbe Trefferliste dreifach.
2. Sie vermietet ihre oberen Plätze (Premium-Eintrag, Stadt-Premium, Top-Platzierung) und
   kann später Anfragen verkaufen.
3. Sie ist der Grund, jeden Schlüsseldienst in Deutschland anzurufen: „Sie haben einen
   Eintrag in meinem Verzeichnis." Der sichtbare Hinweis „Noch keine Festpreis-Garantie" ist
   dabei der Gesprächsanlass ([[siegel-programm]]).

Werbebanner sind in dieser Größe draußen. **Eigene Websites werden wie jeder andere Betrieb
gelistet**, keine seitenweiten Links, keine Sonderbehandlung ([[footprint-rules]]).

---

## 2. Ordnerkarte

```
verzeichnis-blueprint/
├── CLAUDE.md          diese Datei, das Regelwerk
├── README.md          die Einstiegsseite: entpacken, Claude Code öffnen, „Gate 1 starten"
├── input/             listings-raw.csv (DataForSEO-Abruf oder Outscraper-Export); nie Zugangsdaten
├── scripts/           deterministische Helfer, nach Gate: fetch_dataforseo.py (1),
│                      connect_dataforseo.py (läuft im eigenen Terminal des Betreibers, nie bei dir),
│                      clean_listings.py (2), fetch_sites.py, build_evidence.py, make_batches.py,
│                      merge_enriched.py (3), apply_exclusions.py, add_socials.py,
│                      init_site.py (5, legt site/ aus dem Template an, Sperre gegen Überschreiben),
│                      make_city_packets.py, check_city_copy.py, lint_copy.py (5),
│                      run_batches.py (Stapelläufer für 3 und 5), check_live.py (6),
│                      make_local_preview.py (wahlweise). Rückweg für Anträge: verkauf.py,
│                      garantie.py (erteilen/ändern/entziehen/--siegel-status), siegel_pruefen.py (Siegel-Einbindung
│                      prüfen, garantie_siegel_status setzen, Link daran koppeln, bei Änderung einmal bauen),
│                      kontakt.py (Kontaktbuch & Versand-Export),
│                      impressum.py (Ansprechpartner aus dem Impressum).
│                      Nach dem Start: mail_worker.py,
│                      mail_inbox.py, make_worker_listings.py. Die Anweisungsdateien sind
│                      allgemein; die Regeln dieser Branche stehen in output/<slug>/03-attributes.json.
│                      clean_descriptions.py (3) und clean_city_copy.py (5) räumen interne
│                      Formulierungen aus den Antwortdateien; ihre Ersetzungsregeln sind noch die
│                      englischen des Pilotprojekts und treffen deutschen Text nicht, also von Hand
│                      umschreiben, was die Prüflisten melden. Jedes Skript nennt seinen Aufruf mit
│                      --help; die Hilfe ist maßgeblich, nicht diese Karte
├── skills/            seo-content-engine: ihr Linter prüft jeden Textblock in Gate 5, ihr
│                      vollständiger Ablauf schreibt Ratgeberseiten
├── wiki/
│   ├── konventionen.md  DER VERTRAG. Zuerst lesen, nie ändern.
│   ├── index.md         Verzeichnis jeder Wiki-Seite. Danach lesen.
│   ├── log.md           fortgeschriebenes Protokoll
│   ├── framework/       das Regelwerk: Aufbau, Seitentypen, Festpreis-Garantie, Geld, Footprint, Pflege
│   ├── seo/             Seitentechnik, Schema, Sitemap, schlanker Start
│   ├── components/      Abschnittsfolgen der Seitentypen
│   └── references/      die öffentlichen Beispielverzeichnisse (nur Optikvergleich)
├── templates/         Beanspruchungs- und Garantie-Antrag, Preisstufen, astro/ (das vollständige
│                      Astro-Projekt, das Gate 5 kopiert und füllt), master-reference/site/
│                      (der englische Referenzbau als HTML, Maßstab für Aufbau und Optik)
│                      und worker/ (der Mail-Worker, nach dem Start)
└── output/<slug>/     der Build-Ordner dieses Verzeichnisses
```

Konventionen: Kopfzeilen auf jeder Wiki-Seite (`title`, `type`, `status`, `updated`),
`[[wikilinks]]` im Text, Dateinamen englisch und in Kleinschreibung mit Bindestrichen (damit
die Wikilinks auflösen), ein Gedanke je Seite, nach jeder Änderung `wiki/index.md` ergänzen
und `wiki/log.md` fortschreiben.

---

## 3. Der Ablauf: sechs Gates

Der Reihe nach. **Nach jedem Gate anhalten und auf Freigabe warten.** Das Ergebnis jedes
Gates nach `output/<slug>/` schreiben und eine Zeile in `wiki/log.md` anfügen.

### Gate 1, Umfang

Branche, Land, Domain, Herausgeber und Marke stehen fest ([[konventionen]]). Frage nur noch
die drei Punkte ab, die wirklich offen sind, **eine Frage je Antwortrunde**, und schreibe die
Antworten in `01-umfang.md`, sobald sie eintreffen ([[gate-1-intake]]):

1. **Eigene Websites.** Welche Schlüsseldienst-Websites und -Betriebe gehören dem Betreiber?
   Die Adressen der Websites oder die Telefonnummern, beides geht. Sie füllen die Spalte `owned` in Gate 2
   ([[footprint-rules]]).
2. **Optik.** Die mitgelieferte Optik des Referenzbaus, oder eine bis zwei Websites als
   Optikvorlage ([[design-seed]]).
3. **Datenabruf.** Die Kosten des Abrufs nennen und die Freigabe einholen, erst danach
   abrufen.

**Niemals abfragen oder vorschlagen:** die Branche, das Land, das Bundesland, die Domain,
die Marke, den Herausgeber. Kein Bewertungsbogen, kein Nischenfinder, keine Branchenprüfung,
keine Alternativen. Diese Entscheidungen sind gefallen; `scripts/check_vertical.py` wird in
diesem Projekt nicht benutzt.

Mit gespeicherter DataForSEO-Anmeldung (`scripts/connect_dataforseo.py --check`) vor Frage 3
`scripts/fetch_dataforseo.py --estimate` laufen lassen (etwa fünf Cent), die Kosten bei
Frage 3 nennen und erst nach einem Ja abrufen. Ohne gespeicherte Anmeldung lautet die
Anweisung: `python3 scripts/connect_dataforseo.py` im eigenen Terminal des Betreibers. Ein
Connector allein reicht dem Skript nicht. Du führst den Helfer nie selbst aus.

Ergebnis: `01-umfang.md` und, auf dem DataForSEO-Weg, `input/listings-raw.csv` plus
`input/listings-raw-report.md`. Gate 2 beginnt, sobald `01-umfang.md` freigegeben ist.

### Gate 2, Bereinigen

`scripts/clean_listings.py` auf `input/listings-raw.csv`. Die Regeln stehen in
[[listings-cleaning]]: dauerhaft geschlossene Zeilen löschen, DataForSEO-Zeilen ohne
Aktualisierung seit zwölf Monaten löschen, Zeilen ohne Bewertung löschen, Namen mit einem
Branchenwort oder Zeilen mit der Kategorie behalten, auf Telefonnummer plus Adresse
entdoppeln, eigene Betriebe und dünne Einträge kennzeichnen. Das Skript schreibt außerdem
`02-domains.txt`, die Domains der behaltenen Zeilen, und entfernt Googles Tracking-Parameter
aus `website`. Es legt die leeren Spalten der Festpreis-Garantie an (`geprueft`,
`geprueft_jahr`, `garantie_stufen` (Türöffnungspreise als JSON in den eigenen Zeitfenstern des
Betriebs), `garantie_tag` (daraus abgeleitet: niedrigster Preis), `garantie_anfahrt`,
`garantie_abgeschlossen` (optional, Ab-Preis abgeschlossene Tür), `garantie_zylinder` und
`garantie_zylinder_5mm` (optional, Material)) und die reservierte
Spalte `preisschutz`; kein Skript füllt sie ([[outscraper-columns]]). `slugify` schreibt Umlaute um, bevor es Sonderzeichen entfernt
([[konventionen]]).

**Die Branchenbesonderheit, die Gate 2 nur sichtbar macht, nie selbst löst:** Die Kategorie
`locksmith` fängt in Deutschland auch Schuhmacher, Gravurbetriebe, Metallbauer und Baumärkte
ein, weil dort Schlüssel nachgemacht werden. Dazu kommen viele Kettenbetriebe mit demselben
Namen an vielen Adressen und viele Callcenter-Einträge ohne Ortsbezug. **Gate 2 löscht keine
Zeile wegen ihres Gewerbes.** Der Bericht schlüsselt die behaltenen Zeilen nach `type`
(Haupt-Kategorie) auf, zählt die Zeilen, die nur über die Kategorie hereinkamen, mit ihren
häufigsten Haupt-Kategorien, nennt Namen, die an mehr als drei Adressen vorkommen, und nennt
Einträge ohne Ortsbezug. **Der Mensch entscheidet in Gate 4.**

Ergebnis: `02-listings-clean.csv`, `02-domains.txt`, `02-clean-report.md` (Zeilen hinein,
Zeilen heraus, Grund).

**Nachtrag eigener Betriebe, zwischen Gate 2 und Gate 3.** Liegt `input/eigene-betriebe.csv`
vor, `scripts/add_own_listings.py` darüber laufen lassen und das Ergebnis in den Bericht
aufnehmen ([[eigene-betriebe]]). Nachgetragene Zeilen tragen `owned=true` und `thin=true`,
**keine Bewertung** und **keine Festpreis-Garantie**. Eine Bewertung wird nie erfunden.

### Gate 3, Anreichern

Zuerst die **Merkmalsdatei** `output/<slug>/03-attributes.json` für Schlüsseldienste
schreiben: 8 bis 15 Merkmale, jedes mit `key`, `label`, `faq`, `true_when` und `pattern`; die
Form steht in `scripts/examples/README.md`. Kein Merkmal darf eine Lizenz, eine Zulassung
oder eine Zertifizierung behaupten; es gibt sie in diesem Gewerbe nicht ([[konventionen]]).
Zulässig und belegbar: Notdienst rund um die Uhr, zerstörungsfreie Öffnung, Festpreis vor
Anfahrt, Anfahrtspauschale genannt, Einbruchschutz und Nachrüstung, Schließanlagen,
Tresoröffnung, Autoschlüssel, eigene Werkstatt, Gewerbeanmeldung und Handelsregistereintrag.
Ein Merkmal darf `core: true` tragen und festhalten, ob der Betrieb die Kernarbeit überhaupt
leistet (Türöffnung und Schließtechnik); was mit Zeilen geschieht, die darauf `false`
antworten, entscheidet der Mensch in Gate 4.

Dann je behaltenem Eintrag die Merkmale mit `wahr` / `falsch` / `keine Angabe` füllen und eine
Beschreibung in einer Stimme schreiben, aus `reviews_tags`, `about`, `subtypes` und
`description`. Trägt der Export keinen solchen Text, lies die eigene Website des Betriebs:
`fetch_sites.py`, dann `build_evidence.py --patterns 03-attributes.json` (beide kostenlos),
dann `make_batches.py --attributes 03-attributes.json`, jeden Stapel unter
`scripts/enrichment-instructions.md` beantworten, und `merge_enriched.py` schreibt die CSV
erst, wenn jede Antwort besteht. Die Stapel laufen als Subagenten oder mit
`scripts/run_batches.py enrich --slug <slug>`.

**Kosten vorher nennen**, aus der gemessenen Belegmenge. Die Messwerte stammen aus dem
englischen Pilotprojekt und sind nur Größenordnungen: etwa 4.000 Token je Eintrag bei
Subagenten auf Sonnet, etwa 4 Cent je Eintrag über den Stapelläufer auf Sonnet. Dann einen
kleinen Probestapel laufen lassen und lesen, bevor der Rest folgt. Nach Bundesland und Stadt
stapeln, zwischenspeichern. Danach `03-cache/review.md` lesen und die Antwortdateien
nachbessern, bevor das Gate freigegeben wird.

Eine Beschreibung nennt die Tatsachen und nie ihre Quelle: kein „laut Website", kein „die
Seite nennt", kein „auf Google Maps", und kein Satz darüber, was unbekannt ist. Jede Aussage
muss sich auf den Stapel zurückführen lassen. Sie beginnt mit etwas, das nur für diesen
Betrieb gilt; ein Satzanfang, den vier oder mehr Einträge teilen, lässt den Zusammenbau
scheitern.

Ergebnis: `03-listings-enriched.csv`, `03-attributes.json`, `03-enrich-report.md`.

### Gate 4, Planen

Aus der angereicherten CSV, [[site-architecture]] und dem [[master-template]]: Aufbau vom
Template, Optik von der Vorlage, Tatsachen aus den Daten.

Der Plan legt fest:
- welche **Bundesländer** eine Seite bekommen (jedes mit mindestens einer Stadtseite) und in
  welcher Reihenfolge sie auf der Startseite stehen
- welche **Städte** eine Seite bekommen, Mindestzahl Einträge je Stadt
- die **Seitenzahl** je Ebene und den schlanken Start: welche Seiten zum Start in die Sitemap
  kommen ([[launch-lean]])
- URL-Slugs nach der Tabelle in [[konventionen]], Umlaute umgeschrieben
- die Anordnung der bezahlten Plätze ([[monetization-slots]]) und, je Stadt, höchstens **ein**
  bezahlter Platz für einen eigenen Betrieb ([[footprint-rules]])
- die **Gestaltungsmarken** aus der Optikvorlage, ausgehend von den Marken des Templates, jede
  Änderung festgehalten ([[design-seed]])
- `foldMaxKm` (Vorgabe 40 km) und wie viele Ortsseiten daraus entstehen
- die **Leistungsseiten**: Merkmale, nach denen Menschen als Leistung suchen (nie ein
  Vertrauenszeichen, nie eine Lizenz), jede mit Slug, Titel und Zahl bestätigter Einträge

**Die Branchenbesonderheit entscheidet der Mensch, hier:** Der Plan legt dem Betreiber die
Listen aus dem Gate-2-Bericht vor und fragt je Gruppe nach einer Entscheidung:
1. **Fremde Gewerbe** – Schuhmacher, Gravurbetriebe, Metallbauer, Baumärkte, die über die
   Kategorie `locksmith` hereinkamen. Sie machen Schlüssel nach, öffnen aber keine Türen.
   Vorschlag zur Entscheidung, kein Vorgabewert.
2. **Kettenbetriebe** – derselbe Name an vielen Adressen. Vorschlag: je Stadt eine Zeile
   behalten, die übrigen Adressen derselben Stadt zusammenführen.
3. **Callcenter ohne Ortsbezug** – Einträge, deren Nummer ortsfremd ist und die keine
   erreichbare Adresse haben. Sie verfehlen Voraussetzung 5 der Festpreis-Garantie
   ([[siegel-programm]]); ob sie im Verzeichnis bleiben, entscheidet der Betreiber.

Der Blueprint hat für keine dieser Gruppen einen Vorgabewert, der eine Zeile löscht. Jede
Entscheidung, die einen Eintrag entfernt oder verändert, geht nach `04-exclusions.csv`
(`slug, action, reason`), nie in die angereicherte CSV.

Der Plan setzt `niche.schemaType` auf `Locksmith` ([[schema]]) und endet mit einer
nummerierten Tabelle der Entscheidungen, jede mit einem Vorschlag.

Ergebnis: `04-plan.md` und `04-exclusions.csv`.

### Gate 5, Bauen

`output/<slug>/site/` mit `python3 scripts/init_site.py --slug <slug>` aus `templates/astro/`
anlegen und dann füllen, kein Astro-Projekt von Hand schreiben, **kein Hand-`cp`**. Das Skript
**bricht ab, wenn der Ordner schon existiert** (Sperre gegen Überschreiben): Nach dem ersten
Anlegen ist der Build die Wahrheit, nicht das Template — ein erneuter Kopierlauf verwürfe die
seitdem im Build geleistete Arbeit. Nur `--force` setzt fort, und auch dann wird der bestehende
Ordner nach `site.backup-<Zeitstempel>` beiseitegelegt ([[template-build-drift]]). Das Grundgerüst
setzt [[site-architecture]], [[page-types]],
[[on-page-rules]], [[schema]] und den Sitemap-Filter des schlanken Starts schon um. Zu füllen
sind: `src/data/site.json` (Marke, Domain, Herausgeber, Kontakt, Bundesländer, Preisstufen,
Gestaltungsmarken aus `04-plan.md`), `src/styles/fonts.css` (selbst gehostete Schriften),
`src/data/listings.csv`, `src/data/attributes.json`, `src/data/city-copy.json`, die Texte der
Seite „Über uns" und angeforderte Ratgeberseiten.

**Vor jedem Text die Faktensammlung `05-fact-sheet.md` bauen.** Jede Aussage über Recht,
Gewerbe, Preise oder örtliche Besonderheiten mit Quelle, dazu was die Texte nicht behaupten
dürfen. Quellen in dieser Reihenfolge ([[konventionen]]): Handwerkskammer des Bezirks,
Stadt- und Gemeindeportale (Gewerbeamt), Verbraucherzentrale des Bundeslandes, Polizeiliche
Kriminalprävention (`polizei-beratung.de`), Stiftung Warentest. Nicht als Quelle: andere
Schlüsseldienst-Websites, Branchenbücher, Presseportale. Ein Punkt mit nur einer
kommerziellen Quelle gilt als **unbelegt** und darf in keinem Text auftauchen. Jeder Punkt
hält Adresse und Abrufdatum fest. Der Verfasser der Faktensammlung darf dafür das Netz
abrufen und suchen (die Stadttext-Läufer nicht).

Die Faktensammlung hält außerdem fest: **Schlüsseldienst ist in Deutschland kein
zulassungspflichtiges Handwerk nach Anlage A der Handwerksordnung. Es gibt keine Lizenz und
keine Meisterpflicht.** Kein Text darf „lizenziert", „zugelassen" oder „zertifiziert"
behaupten. Erlaubt und belegbar: Gewerbeanmeldung, Eintragung im Handelsregister, freiwillige
Mitgliedschaften, Qualifikationen, die der Betrieb selbst nennt.

**Gate 5 erzeugt außerdem zwei Pflichtseiten aus den Herausgeberdaten in `site.json`:**
- `/impressum/` nach § 5 DDG: Firma, Rechtsform, Anschrift, Geschäftsführer,
  Handelsregister und -nummer, Umsatzsteuer-Identifikationsnummer falls vorhanden,
  Telefonnummer und E-Mail-Adresse, Verantwortlicher für den Inhalt.
- `/datenschutz/` nach Art. 13 DSGVO: Verantwortlicher, Zwecke und Rechtsgrundlagen,
  Empfänger (Cloudflare als Hoster), Speicherdauer, Rechte der Betroffenen, Beschwerderecht
  bei der Aufsichtsbehörde, Herkunft der Firmendaten und der Bewertungen, Widerspruchsrecht
  und der Weg zur Korrektur oder Löschung eines Eintrags.

Beide Seiten sind im **Fußbereich jeder Seite** verlinkt. **Der Build gilt als unfertig,
solange eine der beiden Seiten einen Platzhalter enthält**; `05-build-report.md` führt das als
Startsperre. Das Wiki sagt, welche Seiten und Angaben Pflicht sind – es ist keine
Rechtsberatung. Die Endfassung beider Seiten sollte ein Anwalt prüfen; das steht im
Build-Bericht.

**Keine Einwilligung, keine externe Ladung.** Keine Karte, kein externes Skript und keine
externe Schrift lädt ohne Einwilligung. Google Maps erscheint erst nach Klick: an der Stelle
der Karte eine Platzhalterfläche mit der Schaltfläche „Karte von Google Maps laden" und einem
Satz, dass dabei Daten an Google übertragen werden. Schriften werden selbst gehostet
(`fonts.css`), nie von Google geladen. Kein Google Analytics, keine Search Console auf dieser
Domain ([[footprint-rules]]).

Stadttexte entstehen aus Paketen (`node dump-cities.mjs`, dann
`scripts/make_city_packets.py`) unter `scripts/city-copy-instructions.md`, und `city-copy.json`
erzeugt allein `scripts/check_city_copy.py`. `--write` erwartet den **Pfad** der Zieldatei, es
ist kein Schalter ohne Wert:

```
python3 scripts/check_city_copy.py --copy output/<slug>/05-cache/city-copy \
    --batches output/<slug>/05-cache/city-batches --facts output/<slug>/05-fact-sheet.md \
    --niche "Schlüsseldienste" --write output/<slug>/site/src/data/city-copy.json
```

Wortuntergrenzen je Stadtgröße in [[page-types]]. Danach das **Textgate** ([[copy-gate]]):
`scripts/lint_copy.py` auf `city-copy.json`, auf die gebauten Seiten Startseite, Bundesland und
„Über uns" in `dist/` und auf jede Ratgeberseite; nachbessern und erneut prüfen, bis jeder Block
besteht. Der Lauf auf `city-copy.json` **braucht `--cities output/<slug>/05-cities.json`**:
daraus baut `lint_copy.py` die Größenkarte je Stadt (`regionSlug/slug → count`) bei jedem Lauf
frisch und wendet das Wortband der Stadtgröße an. Fehlt die Quelle oder darin eine Stadt aus
`city-copy.json`, **bricht der Lauf ab und nennt sie** — es gibt keinen stillen Rückfall auf die
generische Wortspanne, der echte Befunde verschlucken würde ([[copy-gate]]):

```
python3 scripts/lint_copy.py output/<slug>/site/src/data/city-copy.json \
    --niche "Schlüsseldienste" --cities output/<slug>/05-cities.json
```
 **Ratgeberseiten zusätzlich mit `--facts output/<slug>/05-fact-sheet.md`:** jede Zahl
(Euro, Prozent, Jahre, Gerichts-/Aktenzeichen) muss in der Faktensammlung belegt sein, sonst
scheitert die Prüfung — das Textgate prüft sonst nur Wörter, nicht Tatsachen ([[copy-gate]], 2b). `/festpreis-garantie/`, `/premium/`, `/agb/` und Ratgeberseiten über die Rechtslage
werden mit `--erlaube-rechtswoerter` geprüft, sonst scheitern sie an den Wörtern, die sie
bestreiten müssen; für Stadttexte, Eintragsbeschreibungen und die Startseite gilt der Schalter
**nie** ([[copy-gate]]). „Garantie" und „garantiert" gehören zu diesen Wörtern; frei ist allein
der Programmname „Festpreis-Garantie", und eine Eintragsbeschreibung sagt nie „garantiert",
mit oder ohne Garantie ([[copy-gate]], Abschnitt 1b).
Ratgeberseiten und der Ratgeberblock der Startseite entstehen mit der
**seo-content-engine**-Skill, wenn sie verfügbar ist. Stadtblöcke und Stadt-Fragen werden nie
mit der Skill erzeugt, nur von ihr geprüft.

Die gebauten Seiten mit denselben Seiten in `templates/master-reference/site/` vergleichen
(gleiche Abschnitte in gleicher Reihenfolge; aus ihrem Inhalt wird nie etwas übernommen,
schon weil er englisch und aus einer anderen Branche ist), dann die Merkmalsliste aus
[[design-seed]] durchgehen. `npm install && npm run build` muss ohne Warnung über fehlende
Daten durchlaufen.

Dann die gebauten Seiten prüfen: je Seite ein H1 und ein Titel, `lang="de"`, JSON-LD das
sich einlesen lässt und kein `aggregateRating` trägt, kein gebrochener interner Link, keine
`noindex`-Seite in der Sitemap, kein Platzhaltertext, Impressum und Datenschutz vollständig
und im Fußbereich verlinkt, Telefonnummern im deutschen Format ([[konventionen]]),
„Festpreis-Garantie 2026" mit den Türöffnungspreisen in den eigenen Zeitfenstern des Betriebs
(`garantie_stufen`) und der Anfahrt und, falls gesetzt, dem Ab-Preis der abgeschlossenen Tür, dem
Materialblock (Standardzylinder, Aufschlag je 5 mm) und der Zeile „Zylindertausch in derselben
Fahrt" (`garantie_zylindertausch`)
beziehungsweise „Noch keine Festpreis-Garantie" auf jedem Eintrag, die Kurzzeile
„Festpreis-Garantie · Türöffnung <garantie_tag> € · <Zeitfenster des günstigsten Preises>" (**ohne
„ab"**; auf der Stadtkarte bei zu langem Zeitfenster nur „Festpreis") auf jeder Stadtkarte eines
Betriebs mit Garantie ([[siegel-programm]]). `featuredPreview` muss im ausgelieferten Build `false` sein.

Ansehen: `preview-site.command` (Mac) oder `preview-site.bat` (Windows) in `site/`
doppelklicken. Nie auf `dist/index.html` verweisen, das zeigt ohne Server keine Gestaltung.

Ergebnis: `output/<slug>/site/` und `05-build-report.md` mit allem, was offen ist und was den
Start sperrt.

### Gate 6, Schlanker Start

[[launch-lean]] anwenden: starke Seiten in die Sitemap, dünne Einträge auf `noindex`, dann
nach Cloudflare Pages ausliefern und die Adressen gestaffelt einreichen. Prüfen, dass der
Build `404.html` und `_headers` mitbringt. Mit Wrangler ausliefern
(`npx wrangler pages deploy dist`); Ziehen und Ablegen bricht bei 1.000 Dateien ab. Das
Projekt einmal anlegen (`npx wrangler pages project create <name> --production-branch main
--force`), danach ohne `--force` ausliefern. Die Domain registriert der Betreiber, bei
Cloudflare melde sich der Betreiber an; du legst kein Konto an und gibst keine Zugangsdaten
ein. Das Verzeichnis liegt auf einem **eigenen Cloudflare-Konto**, getrennt von den
Schlüsseldienst-Websites ([[footprint-rules]]). Nach dem Ausliefern `scripts/check_live.py`,
und erst nach bestandener Prüfung die Staffel starten.

Ergebnis: `06-launch.md` mit dem Indexierungsplan, der geordneten Adressliste, den
Erweiterungsstufen und dem Termin der 30-Tage-Prüfung.

### Neu bauen bei Änderung

Verkaufter Platz, bestätigter Eintrag, neu erteilte oder entzogene Festpreis-Garantie
(`geprueft`, `geprueft_jahr`, `garantie_stufen` (Türöffnungspreise), `garantie_tag` (abgeleitet),
`garantie_anfahrt`, optional `garantie_abgeschlossen`, `garantie_zylinder`, `garantie_zylinder_5mm`,
`garantie_zylindertausch`, optional `garantie_kleinunternehmer`
und `garantie_siegel_url`/`garantie_siegel_frist`/`garantie_siegel_status` setzen oder leeren), geänderte
Garantiepreise, neue Stadt: CSV ändern, Gate 5 erneut laufen lassen, erneut ausliefern. **Nie eine erzeugte Seite von Hand bearbeiten.**

Für einen **verkauften oder gekündigten Platz** ist das ein Befehl, nicht Handarbeit an der CSV.
`scripts/verkauf.py` setzt die Spalte (`premium`/`featured=city`/`best_of_rank` je Stufe, aus dem
Datenlayer, nie die Garantie-Spalten), hält den Verkauf im Hauptbuch
`output/<slug>/verkauf-hauptbuch.csv` fest, baut, liefert aus und prüft mit `check_live.py`:

```
python3 scripts/verkauf.py --slug <eintrag-slug> --stufe premium|stadt|top
python3 scripts/verkauf.py --slug <eintrag-slug> --entfernen
python3 scripts/verkauf.py --liste
```

Es bricht ab (nicht nur Warnung), wenn das Stadt-Premium der Stadt schon vergeben ist oder ein
zweiter eigener Betrieb in der Stadt einen bezahlten Platz bekäme ([[footprint-rules]]), und wenn
der Slug auf keine oder mehrere Zeilen passt. `--help` ist maßgeblich.

Für die **Festpreis-Garantie** gilt dasselbe: `scripts/garantie.py` (nach dem Muster von
`verkauf.py`) erteilt, ändert und entzieht sie als Befehl, schreibt **nur** die Garantie-Spalten,
nutzt die Sperre aus `_listings_guard.py`, führt `output/<slug>/garantie-hauptbuch.csv`, baut,
liefert aus und prüft live. Vor dem Erteilen prüft es die sieben Voraussetzungen, soweit lesbar
(Telefon vorhanden → sonst Abbruch; ab 5 Bewertungen Schnitt ≥ 4,0 → sonst Abbruch, bei weniger
Bewertungen kein Riegel; **kein Pflicht-Anruf mehr**, die Nummer wird automatisch gegen den Eintrag
geprüft), verlangt die Türöffnungspreise als `--stufen '<JSON>'` (1–4 Zeilen `{zeit, preis}` in den
eigenen Zeitfenstern des Betriebs) und `--anfahrt` (Pflicht; abgeschlossene Tür und Material optional),
optional `--kleinunternehmer` (Betrieb berechnet keine MwSt. nach § 19 UStG → Preiszeile zeigt
„Endpreis" statt „inkl. MwSt.", setzt `garantie_kleinunternehmer`),
für Voraussetzung 7 entweder `--siegel-url` (Siegel schon eingebunden) **oder** `--frist-siegel [TAGE]`
(Standard 14; die Garantie wird jetzt erteilt, das Siegel binnen Frist eingebunden, `garantie_siegel_frist`
wird gesetzt, `siegel_pruefen.py` hält die Frist nach), und mit
`--bestaetigt` die von Hand geprüften (Impressum, kein Callcenter, Serviceversprechen):

```
python3 scripts/garantie.py --slug <eintrag-slug> --erteilen \
    --stufen '[{"zeit":"Mo–Fr 8–20 Uhr","preis":79},{"zeit":"Sa, So, Feiertag","preis":129}]' \
    --anfahrt 0 [--abgeschlossen 149] [--zylinder 39 --zylinder5mm 3] [--zylindertausch 49] \
    --siegel-url https://betrieb.de/ [--jahr 2026] --bestaetigt
# oder statt --siegel-url: --frist-siegel 14 (Siegel binnen 14 Tagen)
python3 scripts/garantie.py --slug <eintrag-slug> --aendern --stufen '[{"zeit":"Mo–Fr 8–20 Uhr","preis":95}]'
python3 scripts/garantie.py --slug <eintrag-slug> --entziehen
python3 scripts/garantie.py --liste
python3 scripts/garantie.py --slug <eintrag-slug> --siegel              # Einbaucode (<picture> webp+png, verlinktes Bild); Vorschau auch vor Erteilung
```

Dieselben Testschalter `--kein-deploy`/`--kein-bauen` wie bei `verkauf.py`, mit derselben lauten
Schlussmeldung. `--help` ist maßgeblich. Die vor der Siegel-Regel (2026-12-02) geführten eigenen
Betriebe sind ausgenommen und tragen `garantie_siegel_url` nicht nach; die Pflicht gilt nur für
neue Erteilungen. `scripts/siegel_pruefen.py` ruft je Garantie-Betrieb mit gesetzter
`garantie_siegel_url` diese Seite ab. **Maßgeblich ist der Link auf die Eintragsseite; das
Siegel-Bild aus `/siegel/` ist nur ein Hinweis** (seit 2026-12-20): steht der Link → `gefunden`,
auch wenn unser Bild nicht erkannt wird (der Betrieb darf es selbst hosten; fehlt es, nur KV
`siegel:<slug>` `hat_bild=false`). `fehlt` heißt: der Link fehlt. Das Ergebnis schreibt es in die
**geschützte Spalte `garantie_siegel_status`** (`gefunden` | `fehlt` | `unerreichbar:<n>`) — **nur**
über `scripts/garantie.py --siegel-status` (durch die Sperre, nie direkt in die CSV). **Daran hängt seit
2026-12-18 der Website-Link** eines Garantie-Betriebs ohne bezahlten Platz: **während die Schonfrist
(`garantie_siegel_frist`, 14 Tage) läuft, bleibt der Link IMMER sichtbar — auch bei `fehlt`**; erst nach
Fristablauf entscheidet der Status (`gefunden` sichtbar, `fehlt` aus, `unerreichbar` erst ab 3 Tagen in
Folge). Ausnahmen: Altbestand (ohne URL/Frist) und `link_follow`; bezahlte Plätze behalten den Link.
Die Garantie selbst bleibt; der **Entzug** läuft weiter nur von Hand (ein entfernter Link ist ein
Entzugsgrund nach Hinweis, [[siegel-programm]]). Ändert sich durch die Prüfung (oder durch Fristablauf) für mindestens
einen Betrieb die Link-Sichtbarkeit, baut `siegel_pruefen.py` danach **genau einmal**, liefert aus und
prüft live; sonst kein Neubau. `--siegel` zeigt den Einbaucode auch **vor** der Erteilung (Vorschau);
die Adresse zeigt bis zur Erteilung den neutralen Platzhalter „in Prüfung", der Betrieb kann das Bild
also schon einbinden, bevor `--erteilen` die `--siegel-url` verlangt.
`scripts/siegel_pruefen.py` läuft **täglich** per systemd-User-Timer (Units in
`scripts/systemd/`, installiert nach `~/.config/systemd/user/`, Ergebnis nur in die gitignorierte
`output/<slug>/siegel-pruefen.log`). Einrichten: `install -m644 scripts/systemd/siegel-pruefen.*
~/.config/systemd/user/ && systemctl --user daemon-reload && systemctl --user enable --now
siegel-pruefen.timer` (Pfade in den Units sind maschinenspezifisch).

**Eine Quelle für die operativen Spalten.** Die Build-`site/src/data/listings.csv` ist die
**alleinige Wahrheit** für die operativen Spalten: `geprueft`, `geprueft_jahr`, die
`garantie_*`-Preisspalten (`garantie_stufen`, `garantie_tag`, `garantie_anfahrt`,
`garantie_abgeschlossen`, `garantie_zylinder`, `garantie_zylinder_5mm`, `garantie_zylindertausch`), `garantie_siegel_url`,
`garantie_siegel_frist`, `garantie_siegel_status`, `garantie_kleinunternehmer`, `featured`,
`featured_cities`, `featured_seit`,
`premium`, `best_of_rank` und das reservierte `preisschutz`. Dorthin — und nur dorthin — schreiben
`verkauf.py` (Plätze) und `garantie.py` (Festpreis-Garantie). `03-listings-enriched.csv` bleibt die Wahrheit
für die **beschreibenden** Spalten (Beschreibung, Merkmale, Bewertungen, Scrape-Felder) und
trägt die operativen Spalten **nie**. Muss `listings.csv` neu aus enriched gebaut werden (ein
voller Neulauf oder `apply_exclusions.py`), **folgt** sie der bestehenden `listings.csv`:
`apply_exclusions.py` trägt die operativen Spalten per Slug aus ihr zurück (`merge_protected` in
`scripts/_listings_guard.py`) und ergänzt fehlende Spaltennamen, bevor es schreibt. Darum wird
die enriched-CSV **nie von Hand in den Build kopiert**; der Weg führt immer über
`apply_exclusions.py`.

**Die Sperre.** Jedes Skript, das `listings.csv` überschreibt (`apply_exclusions.py`,
`verkauf.py`, `garantie.py`, `add_socials.py`), ruft vor dem Schreiben `pruefe_kein_verlust` aus
`scripts/_listings_guard.py`. Würde eine **bleibende** Zeile einen gefüllten operativen Wert
verlieren (gefüllt → leer), **bricht der Lauf ab** und nennt die betroffenen Einträge und
Spalten; es wird nichts geschrieben. Ein geänderter, aber nicht geleerter Wert (neuer
Garantiepreis) und ein per [[conduct-exclusions]] ganz entfernter Eintrag lösen die Sperre
nicht aus; ein Ausschluss, der eine Garantie oder Buchung trug, wird als Warnung gemeldet. Neue
operative Spalten in die Liste `PROTECTED` in `scripts/_listings_guard.py` eintragen.

### Nach dem Start: der Mail-Worker

[[mail-worker]], wahlweise, auf Wunsch des Betreibers, nie Teil eines Gates. Ein Cloudflare
Email Worker gibt dem Verzeichnis eine echte Adresse: feste Empfangsbestätigung innerhalb
einer Minute, Einordnung durch Claude, eine Prüfseite mit „Senden" und „Übergehen". Er ändert
nie einen Eintrag und sendet nie von sich aus. Anfragen zur Festpreis-Garantie (Kategorie
`garantie_request`) verweist er auf `/festpreis-garantie/antrag/`, nennt nie Preise eines
Betriebs, die nicht in der CSV stehen, und verspricht nie eine Garantie. Die Texte stehen in
`output/<slug>/worker/src/templates.ts`.

### Nach dem Start: das Kontaktbuch

`scripts/kontakt.py` hält die Ansprache der Betriebe fest, macht aus den offenen Einträgen eine
versandfertige CSV je Kampagne und liest die Ergebnisse einer Versandplattform zurück — ohne
einen Eintrag zu ändern (es liest `listings.csv` nur, **versendet nichts**, baut und liefert
nichts aus). Vier **anhängende** Bücher neben der Build-CSV: `kontakt-hauptbuch.csv` (Datum, Slug,
Weg, Ergebnis, Notiz), `kontakt-sperrliste.csv`, `kontakt-kampagnen.csv` (Datum, Kampagne, Slug,
Status) und die gitignorierte `kontakt-ansprechpartner.csv` (von `impressum.py`). Ein gesperrter
Eintrag erscheint in keiner „noch zu kontaktieren"-Liste und in keinem Export; `--offen` lässt
auch die eigenen Betriebe und die schon kontaktierten weg.

```
python3 scripts/kontakt.py eintragen --slug <slug> --weg telefon|email|formular --ergebnis "…" [--notiz "…"]
python3 scripts/kontakt.py sperren --slug <slug> [--grund "…"]
python3 scripts/kontakt.py --offen [--bundesland "…"] [--stadt "…"] [--alle]
python3 scripts/kontakt.py --stand [--kampagne <name>]
```

**Versandfertige CSV je Kampagne.** `exportieren` säubert die Adressen (eine Hauptadresse je
Eintrag; formal ungültige, Domains ohne Mail-Server per MX-Prüfung, Portal-/Zentraladressen und
Mehrfachadressen fallen weg — bei einer Adresse an mehreren Einträgen bleibt nur der bestbewertete
Bezug; Freemailer bleiben drin), nimmt **nur Kernbetriebe** (`schluesseldienst_kern` **oder**
`tueroeffnung` bestätigt) und **nur Städte ohne Festpreis-Garantie und ohne bezahlten Platz**
(für den Pilot-Satz „noch kein Betrieb hat die Garantie"). Jede Zeile trägt `eintrag_url`, `platz`
und `anzahl` auf der Stadtseite, `bewertung`/`bewertungen`/`hat_bewertung`, `telefon` im Format
der Website und `telefon_national` (dieselbe Nummer in nationaler Schreibweise, `+49 177 3977646`
→ `0177 3977646`; `telefon` bleibt unverändert) sowie `vorname`/`nachname`/`anrede` aus dem
Impressum. Die Werte (platz, anzahl, …) kommen aus derselben Datenschicht wie der Build
(`site/dump-versand.mjs`) und stimmen mit `dist/` überein; `pruefen` belegt das an Stichproben.
Zusätzlich trägt jede Zeile `variante` (welcher Mailtext passt) und `stand` (der Exporttag
JJJJ-MM-TT).

**Anrede und Geschlecht** (`scripts/_geschlecht.py`, von `impressum.py` und `kontakt.py` geteilt):
`anrede` ist `Hallo Herr <Nachname>,` bzw. `Hallo Frau <Nachname>,`; ohne sicheren Namen **oder** ohne
sicheres Geschlecht neutral `Hallo zusammen,`. **Nie raten.** Das Geschlecht wird in dieser Reihenfolge
bestimmt: (1) aus dem Impressum-Text im Zwischenspeicher (`impressum-cache.json`, kein neuer Abruf),
nur verankert an der vollen Namensnennung „Vorname … Nachname" und nur, wenn unmittelbar davor ein
**zuverlässiges** Signal steht — „Herr"/„Frau" oder eine weibliche „…in"-Rollenform
(Inhaberin, Geschäftsführerin …). Die **männliche Grundform** (Geschäftsführer, Inhaber …) ist das
generische Maskulinum und zählt **nicht** als Signal (sie steht in deutschen Impressen auch für
Frauen); (2) sonst über den Vornamen gegen feste Listen eindeutig männlicher/weiblicher Vornamen
(deutsch und in Deutschland häufige türkische, polnische, russische, italienische, arabische); (3)
sonst unsicher → `Hallo zusammen,`. **Zwei Sicherungen:** widersprechen Impressum und Vornamen-Liste,
bleibt es neutral; ein Vor- oder Nachname, der ein Impressum-/Gewerbe-/Rechtsform-/Adresswort oder
kürzer als drei Buchstaben ist (`ist_echter_name`), gilt als kein Name → neutral. Mehrdeutige (Kim,
Sascha, Toni, Nicola, Andrea, Luca, Deniz, Robin, Simone, Gabriele, Nico …), unbekannte und abgekürzte
Vornamen gelten als unsicher. Titel (Dr., Dipl.-Ing.) stehen nicht in der Anrede; Nachnamen mit Zusatz
(von, van, de) werden vollständig übernommen; Platzhalter-Namen (Mustermann) bleiben neutral.
`exportieren` nennt am Ende, wie viele Zeilen Anrede Herr/Frau/neutral tragen, und listet die als
unsicher eingestuften Vornamen mit Anzahl (nur Vornamen), damit eindeutige in `_geschlecht.py`
nachgetragen werden können:

- `variante` ist `platz`, wenn der Eintrag eine Bewertung hat, die Stadtseite mindestens
  `PLATZ_HOOK_MIN_ANZAHL` (= 5) Einträge führt **und** die Bewertung mindestens
  `PLATZ_HOOK_MIN_BEWERTUNG` (= 4,0) beträgt — dann trägt der Mailtext den Platz-Aufhänger (ein
  hoher Platz bei schlechter Bewertung ist kein guter Aufhänger). Sonst `telefon`; fehlt dann das
  Telefon, fällt der Eintrag mit dem Trichter-Grund `keine_variante` aus dem Export. `exportieren`
  nennt am Ende, wie viele Zeilen je Variante.
- `stand` hält den Exporttag fest. Die Plätze gelten nur bis zum nächsten Neubau; `exportieren`
  weist darauf hin, nach einem Neubau neu zu exportieren und die alte Datei nicht zu versenden.

**Fremde Gewerbe (Trichter-Grund `fremdes_gewerbe`).** Die `locksmith`-Kategorie fängt auch
Schuhmacher, Gravurbetriebe, Baumärkte, Kaufhäuser, Tischlereien und Metallbau/Schlosserei (ohne
Schlüsseldienst) ein. `exportieren` erkennt solche Zeilen an Name oder Haupt-Kategorie (`type`)
über `ist_fremdes_gewerbe`. Die Konstante `FREMDES_GEWERBE_AUSSCHLIESSEN` steuert, was damit
geschieht: **`True` (Stand 2026-11-19, scharf)** nimmt die erkannten Zeilen vor der Obergrenze aus
dem Export heraus und zählt sie als Trichter-Grund `fremdes_gewerbe` („fremdes Gewerbe (entfernt)");
`False` lässt sie drin und zählt sie nur aus („darunter mutmaßl. fremdes Gewerbe"), damit der
Betreiber sie prüfen kann. Metall-Signale (Metallbau/Schlosserei) gelten nur ohne Schlüssel-/
Kernbezug als fremd, die klaren Signale (Schuh, Gravur, Baumarkt …) unabhängig davon. Der Betreiber
hat am 2026-11-19 entschieden, alle 28 bundesweit erkannten fremden Gewerbe auszuschließen.

Jeder Export trägt einen **Kampagnennamen** und eine **Obergrenze** (`--limit`); exportierte
Einträge werden als „vorgesehen" vermerkt und nicht ein zweites Mal exportiert. Die Obergrenze
schneidet **nach Score** ab (die bestbewerteten über alle Städte zuerst, damit späte Städte nicht
ganz wegfallen) und sortiert die Datei danach wie gehabt nach Bundesland, Stadt, Score.

```
python3 scripts/kontakt.py exportieren --kampagne <name> [--limit N] [--bundesland "…"] [--stadt "…"] [--out <pfad>] [--probe]
python3 scripts/kontakt.py pruefen [--anzahl 20] [--seed 0]     # Export gegen dist/ prüfen
python3 scripts/kontakt.py importieren --kampagne <name> --datei <ergebnisse.csv> \
    [--spalte-slug …] [--spalte-email …] [--spalte-status …] [--spalte-datum …]
```

Die **Import-Datei** (Ergebnis-CSV der Versandplattform) hat eine Zeile je Empfänger; `--datei`
erwartet Slug **oder** E-Mail (muss genau einen Eintrag treffen, sonst wird die Zeile als unklar
gemeldet, nicht geraten), einen Status (gesendet/geantwortet/unzustellbar/abgemeldet, Synonyme
werden abgebildet) und optional ein Datum. Jede Zeile wird ein Hauptbuch-Eintrag; „abgemeldet" und
„unzustellbar" kommen zusätzlich auf die Sperrliste. Unbekannte Spalten mit `--spalte-…` setzen;
das volle Format steht in `kontakt.py --help`. `--stand --kampagne <name>` zeigt je Kampagne:
exportiert, gesendet, geantwortet, abgemeldet, unzustellbar und die daraus entstandenen Anträge
(Hauptbuch) und Festpreis-Garantien (`garantie-hauptbuch.csv`).

Gitignoriert (Adressen bzw. regenerierbar): `kontakt-export*.csv` und `versand-mx-cache.json`.
Platzhalter-Namen aus Muster-Impressen („Max Mustermann") werden am Rand abgefangen und nie zu
einer persönlichen Anrede.

### Nach dem Start: Ansprechpartner aus dem Impressum

`scripts/impressum.py` liest je Domain **einmal** das Impressum (üblich `/impressum`, sonst über
den Link im Fußbereich) und zieht den Namen der verantwortlichen natürlichen Person heraus
(Inhaber, Geschäftsführer, „vertreten durch"). Es **sendet nichts**, **baut/liefert nichts** und
rührt `listings.csv` nicht an. Universum: Einträge mit Website, nicht owned **und E-Mail**
(ohne E-Mail kein Zweck). Es **rät nie** — kein Name aus E-Mail, Firmenname oder Bewertung; ohne
eindeutigen Fund bleibt das Feld leer. Fremde Impressen (Agentur/Portal/anderer Firmenname) und
**geteilte Domains** (mehrere Einträge auf einer Domain) bekommen keinen Namen. Einzelbuchstaben
im Namen fallen weg („Klaus D Mapara" → „Klaus Mapara").

Ergebnis (personenbezogen, **gitignoriert**): `output/<slug>/kontakt-ansprechpartner.csv`
(Slug, Vorname, Nachname, **Geschlecht** (`herr`/`frau`/leer, aus `_geschlecht.py` — Impressum-Text
vor Vornamen-Liste), Fundstelle, Abrufdatum); Zwischenspeicher `impressum-cache.json` (ebenfalls
gitignoriert, erlaubt Fortsetzen und erneutes Auslesen ohne neuen Abruf). Das Geschlecht wird aus dem
Cache-Text berechnet, ohne neuen Abruf; `--neu-lesen` aktualisiert Namen **und** Geschlecht offline.

```
python3 scripts/impressum.py --limit 30 --zeige 10   # Probelauf, zehn Treffer zeigen
python3 scripts/impressum.py                         # Rest nachholen (nutzt den Zwischenspeicher)
python3 scripts/impressum.py --neu-lesen             # Namen aus dem Text neu lesen, ohne Abruf
python3 scripts/impressum.py --stand                 # nur Zahlen
```

`scripts/kontakt.py exportieren` nimmt daraus `vorname`, `nachname` und die fertige `anrede`
(„Hallo Herr/Frau Nachname," bzw. ohne sicheren Namen oder sicheres Geschlecht „Hallo zusammen,") in
die versandfertige CSV; das Geschlecht berechnet der Export selbst aus `impressum-cache.json` und den
Vornamen-Listen in `_geschlecht.py` (siehe „Nach dem Start: das Kontaktbuch", Abschnitt Anrede).

### Nach dem Start: Freischalten per Freigabe (LeadHawk → KV → verkauf.py)

`scripts/freigabe_worker.py` schaltet bezahlte Plätze frei, wenn der Betreiber in LeadHawk auf
„Freigeben" klickt — über die KV `EINSENDUNGEN`, nie automatisch ohne diesen Klick. **Vertragsformat
mit LeadHawk** (verbindlich): LeadHawk schreibt `freigabe:<buchungs-KV-schlüssel>` mit
`{aktion: freischalten|entfernen, slug, stufe: premium|stadt|top, zeit}`; der Worker schreibt zurück
`ergebnis:<buchungs-KV-schlüssel>` mit `{status: erledigt|abgelehnt, grund, eintrag_url,
live_geprueft, zeit, probe}`.

Ein systemd-User-Timer (`scripts/systemd/freigabe.{service,timer}`, **alle 5 Minuten**) liest offene
`freigabe:`-Schlüssel, führt `scripts/verkauf.py` aus (**mit allen Sperren**: Platz frei/max. 3,
Footprint, eindeutiger Slug; bei Abbruch wird **nichts erzwungen**), baut, liefert auf main aus, prüft
live und schreibt `ergebnis:` zurück. Danach wird der `freigabe:`-Schlüssel als `verarbeitet` markiert
(**idempotent**, nie doppelt). Ein `flock` (`output/<slug>/freigabe.lock`) verhindert parallele Läufe;
die Queue wird streng sequentiell geleert (nie zwei Deployments gleichzeitig). Installieren:
`install -m644 scripts/systemd/freigabe.* ~/.config/systemd/user/ && systemctl --user daemon-reload &&
systemctl --user enable --now freigabe.timer`. Log: gitignorierte `output/<slug>/freigabe.log`.

```
python3 scripts/freigabe_worker.py                      # Produktionslauf (vom Timer benutzt)
python3 scripts/freigabe_worker.py --liste              # offene/erledigte Freigaben zeigen
python3 scripts/freigabe_worker.py --probe --nur <key>  # Trockenlauf gegen die VORSCHAU (kein main-Deploy):
#   verkauf.py --kein-deploy, Deploy auf --branch vorschau, Live-Prüfung gegen die Vorschau, ergebnis mit probe=true
```

**Probe-Schlüssel** (im `freigabe:`-Satz `probe: true`) werden vom **Produktionslauf übersprungen** und
nur mit `--probe` verarbeitet — so trennt der Testlauf (Speyer) die Produktion sauber ab.

**Token und Meldeweg.** Der Worker liest die KV über die Cloudflare-REST-API mit einem eigenen Token
(*Workers KV Storage: Edit*, IP-Filter auf den Server) aus
`~/.openclaw/secrets/die-besten-schluesseldienste/kv-schreiben.txt`; zum Ausliefern den Deploy-Token aus
`cloudflare.txt`. **Tokens werden nie ausgegeben** und in Ausgaben redigiert. Fehler gehen **nie still**:
über `/notify` (Mail, siehe unten) **und** einen `fehler:`-KV-Satz **und** das Log. Jede urllib-Anfrage
trägt eine eigene `User-Agent`-Kennung (die Standardkennung blockt Cloudflare mit 403).

**Meldeweg `/notify`** (Betriebsfehler per Mail) ist die **Pages-Function `/api/notify`**
(`site/functions/api/notify.ts`), **nicht** eine Worker-Route: Cloudflare Pages bedient die Domain und
übernimmt keine Worker-Route auf demselben Hostnamen (empirisch bestätigt, [[cloudflare-konto-grenzen]]).
Die Function prüft den Header `x-notify-secret` gegen das Pages-Secret `NOTIFY_SHARED_SECRET` (von Claude
erzeugt, in `secrets/notify-shared-secret.txt`) und sendet wie das Beanspruchen-Formular über das
Service-Binding `MAILER` (notify-worker, Email Routing) an `NOTIFY_TO` (bereits Pages-Variable). Kein
Dashboard-Schritt des Betreibers nötig; `scripts/freigabe_worker.py` liest den Endpunkt aus
`secrets/notify-url.txt` (`https://die-besten-schluesseldienste.de/api/notify`). Der notify-worker bleibt
für den internen Formular-/Buchungs-Mailpfad (Host `mailer.internal`) zuständig; seine frühere
öffentliche `/_freigabe-notify`-Variante und die Worker-Route sind damit überflüssig.

### Pflege

[[refresh-and-upkeep]]: keine Zugänge für Betriebe, jede Beanspruchung und jeder
Garantie-Antrag von Hand geprüft, bevor sich die CSV ändert. Eine Rechnung über dem
garantierten Preis führt zu Konfrontation und Entzug: Garantiespalten leeren, neu bauen. Einmal
im Jahr jede Festpreis-Garantie erneuern, mit Anruf, ob die Preise (Dienstleistung und Material) noch gelten
([[siegel-programm]]).

---

## 4. Technik

- **Astro, statische Ausgabe, Cloudflare Pages.** Kein Server, keine Datenbank in Fassung 1.
- Ein Projekt je Verzeichnis, `npm run build` erzeugt `dist/`.
- Jede Seite trägt vollständige Seitentechnik und JSON-LD nach [[schema]], echte
  `sitemap.xml`.
- Kein Google Analytics, keine Search Console auf dieser Domain ([[footprint-rules]]).
- `lang="de"`, Preise in Euro, Datum `TT.MM.JJJJ`, Komma als Dezimaltrennzeichen.
- Das Beanspruchungsformular geht an einen Formulardienst ohne eigenen Server oder, sobald
  eingerichtet, an `/claim` des Mail-Workers. Die Preisstufen sind **Stripe-Zahlungslinks**,
  eingetragen in `templates/featured-tiers.md`. Verkauft wird von Hand: Spalte `premium`,
  `featured` oder `best_of_rank` setzen, neu bauen.
- Einträge ohne Beanspruchung tragen keine Fotos. Fotos kommen vom Inhaber, mit der
  Beanspruchung oder einer bezahlten Stufe ([[page-types]]).
- Tatsachen stehen als sichtbarer Text. Keine Auf- und Zuklapper, keine Reiter für Fragen,
  Öffnungszeiten oder Merkmale.
- Jedes Verzeichnis ist das [[master-template]]: Aufbau, Seitensatz, Adressen, Navigation und
  Abschnittsfolge kommen aus `templates/astro/`. Genannte Websites sind nur Optikvorlagen
  ([[design-seed]]).
- Der Herausgeber steht auf „Über uns" mit `Organization`-Schema; der Geschäftsführer mit
  `Person`-Schema ([[publisher-entity]], [[authority-and-links]]).
- Das Garantie-Siegel wird als **zentral ausgeliefertes Bild** `/siegel/<slug>.webp` (mit
  PNG-Rückfall `/siegel/<slug>.png`) weitergegeben, als verlinktes Bild (`<picture>`) eingebunden,
  **ohne Preis und ohne Firmennamen**; erteilte Garantie → gültiges Siegel, sonst/nach Entzug die
  graue Variante „nicht mehr gültig" an derselben Adresse. Raster aus der Originalgrafik
  `templates/siegel/vorlage.png`, erzeugt mit `scripts`-fernem `templates/siegel/generate-raster.mjs`
  (`npm i sharp opentype.js`). Kostenlos, keine Stufe ([[siegel-programm]]).
- Die Spalte `preisschutz` ist reserviert und wird von nichts ausgewertet, bis der Betreiber
  die Stufe „Preisschutz" freigibt ([[konventionen]]).

---

## 5. Datenquellen

Zwei Wege in `input/listings-raw.csv`, gleiche Spalten ([[outscraper-columns]]), gleiches
Gate 2.

- **DataForSEO Business Listings API** (`scripts/fetch_dataforseo.py`, Vorgabe bei
  gespeicherter Anmeldung). Kategoriegenau: eine Kategorie in einem Gebiet kommt als die
  bewerteten Betriebe zurück. Die Anmeldung ist die DataForSEO-API-Anmeldung, einmal im
  eigenen Terminal gespeichert: `python3 scripts/connect_dataforseo.py`. Das Skript liest sie
  aus `~/.claude.json`, aus der Umgebung oder aus einem Claude-Desktop-Eintrag, nie aus einer
  Datei in diesem Ordner, und fragt sie nie im Gespräch ab. Es nennt die Kosten immer vor dem
  Abruf. `--find-category <wort>` listet die Kategorie-Kennungen, kostenlos. `--estimate`
  kostet etwa fünf Cent. Zu nennende Einschränkungen: die Datenbank hat kein Merkmal für
  Geschäftsaufgabe (Gate 2 löscht Zeilen ohne Aktualisierung seit zwölf Monaten), etwa ein
  offener Betrieb von zwanzig fehlt, ein Betrieb kann über eine Nebenkategorie erscheinen
  (Gate 2 behält diese Zeilen und berichtet sie, Gate 4 entscheidet), und E-Mail-Adressen
  brauchen eine Domainprüfung und einen Zustellversuch.
- **Outscraper-Export**: der Betreiber scrapt die Kategorie selbst und legt die CSV als
  `input/listings-raw.csv` ab.
- Die **DataForSEO-MCP-Werkzeuge** im Gespräch sind für Recherche und für die
  seo-content-engine-Skill, nicht für den Abruf.
- Kein Weg über erfundene oder Beispieldaten. Ein Build beginnt mit echten Einträgen oder
  wartet darauf.

---

## 6. Textwerkzeuge

- **`skills/seo-content-engine/`** wird in Gate 5 auf zwei Weisen gebraucht
  ([[copy-gate]]): ihr `scripts/lint_article.py` prüft jeden kurzen Block über
  `scripts/lint_copy.py`, ohne Zugang; ihr vollständiger achtstufiger Ablauf schreibt die
  artikelförmigen Seiten (Ratgeberseiten, der Ratgeberblock der Startseite) und braucht die
  DataForSEO-Anmeldung. Die Skill erkennt die Verbindung am Werkzeugnamen, also wird nie ein
  Zugang in diesen Ordner geschrieben; `references/credentials.md` bleibt leer.
- Die Skill nie auf Stadtblöcke anwenden. Sie schreibt je Lauf einen langen Artikel; sechzig
  Stadtseiten wären sechzig Läufe in der falschen Form. Der Stadtblock sind 500 bis 800 Wörter
  aus den Daten, von dir geschrieben, vom Gate geprüft.
- Die Wortlisten liegen in `skills/seo-content-engine/references/forbidden_words.txt` und
  `scripts/copy-bans.txt` und sind deutsch. Beide haben vier Blöcke: `[WORDS]` und `[PHRASES]`
  für die Werbefloskeln, `[RECHTSWOERTER]` und `[RECHTSWENDUNGEN]` für die Rechts- und
  Amtswörter (dazu seit dem 2026-11-03 der Stamm `garantie*`), die `lint_copy.py
  --erlaube-rechtswoerter` für `/festpreis-garantie/`, `/premium/`, `/agb/` und Ratgeberseiten
  zur Rechtslage zulässt; der Programmname „Festpreis-Garantie" ist überall frei
  ([[copy-gate]]). Ein Eintrag, der auf `*` endet, ist ein
  **Wortstamm** und trifft jede gebeugte Form: `lizenzier*` fängt „lizenziert", „lizenzierte"
  und „Lizenzierung". Neue Einträge deshalb als Stamm schreiben, nicht als Grundform.

---

## 7. Stand

Deutsche Fassung vom 2026-11-03, aus der englischen Fassung vom 2026-10-05 übertragen. Dieses
Verzeichnis ist noch nicht gebaut: es gibt keine deutschen Messwerte. Alle Zahlen in diesem
Wiki, die aus einem echten Lauf stammen, kommen aus dem **englischen Pilotprojekt** (einem
Verzeichnis für Poolbauer in Florida und einem Testlauf für Zaunbauer in Colorado) und sind
als solche gekennzeichnet. Sie sind Größenordnungen, keine Zielwerte, und über den deutschen
Markt sagen sie nichts.

Bekannte Lücken: gesperrte und per Skript aufgebaute Websites werden nicht mit einem Browser
nachgeholt; keine Qualifikation eines Betriebs wird je überprüft (in diesem Gewerbe gibt es
auch keine Lizenz, die zu prüfen wäre); die seo-content-engine-Skill ist noch in Prüfung.
