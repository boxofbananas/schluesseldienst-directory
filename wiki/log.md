---
title: Protokoll
type: log
status: current
updated: 2026-11-06
---

# Protokoll

Je Gate und je Änderung eine Zeile anfügen, neueste unten: Datum, was gelaufen ist, die
Zahlen, was auf Freigabe wartet.

- **2026-11-03** Deutsche Fassung des Blueprints erstellt, aus der englischen Fassung vom
  2026-10-05 übertragen. Kein Gate gelaufen, keine Daten abgerufen. Die Festlegungen:
  Verzeichnis **Die besten Schlüsseldienste** auf `die-besten-schluesseldienste.de`,
  Herausgeber DOM Holding GmbH (Geschäftsführer Daniel Merz, HRB 43586), Branche
  Schlüsseldienst (`locksmith`), `niche.schemaType` = `Locksmith`, wichtigste Stadt Mannheim,
  Build-Ordner `output/schluesseldienste-deutschland/`.
  **Drei Ortsebenen** statt zwei: Startseite → bis 16 Bundesländer → Städte → Einträge;
  `site-architecture`, `page-types`, `launch-lean` und `schema` entsprechend umgebaut, die
  URL-Tabelle in `konventionen` ist maßgeblich.
  **Gate 1 auf drei Fragen gekürzt:** eigene Telefonnummern, Optik, Freigabe des Datenabrufs
  mit Kostenangabe. Branchenwahl samt Bewertungsbogen, `check_vertical.py`, Nischenfinder,
  „VERTICAL FLAG" als Entscheidungsfrage, Wahl des Bundesstaats, Domain-Empfehlung und die
  Frage nach dem Herausgeber ersatzlos gestrichen.
  **Neue Wiki-Seite `framework/siegel-programm.md`** und überall verdrahtet
  (`monetization-slots`, `page-types`, `refresh-and-upkeep`, `authority-and-links`,
  `page-sections`, `master-template`, `featured-tiers.md`, `claim-form.html`, `index.md`):
  zwei Stufen, sechs veröffentlichte Prüfkriterien, Selbstauskunft plus Unterlagenprüfung und
  kein Test vor Ort, Jahreszahl und jährliche Erneuerung, Entzug bei belegten Beschwerden,
  nicht kaufbar; „Noch nicht geprüft" als nicht abschaltbarer Verkaufsanlass.
  **Recht in die Gates eingebaut:** Gate 5 erzeugt Impressum (§ 5 DDG) und
  Datenschutzerklärung (Art. 13 DSGVO) aus `site.json` und verlinkt beide im Fußbereich jeder
  Seite; ein Platzhalter in einer der beiden macht den Build unfertig. Keine Karte, kein
  externes Skript, keine externe Schrift ohne Einwilligung; Google Maps erst nach Klick.
  Preise in Euro, Stripe-Zahlungslinks unverändert. Die Faktensammlung benutzt
  Handwerkskammer, Gewerbeamt, Verbraucherzentrale, polizei-beratung.de und Stiftung
  Warentest; die US-Quellen (Lizenzbehörde, 811, Landesstatute) ersatzlos gestrichen.
  Schlüsseldienst ist kein zulassungspflichtiges Handwerk: „lizenziert", „zugelassen",
  „zertifiziert" sind verboten, ebenso „Innung", „Verband", „Kammer", „amtlich",
  „Verbraucherschutz", „getestet" in sichtbaren Texten (Verwechslungsgefahr mit einer
  amtlichen Stelle).
  **Branchenbesonderheit beschrieben** in `listings-cleaning` und in `CLAUDE.md` (Gate 2 und
  Gate 4): `locksmith` fängt Schuhmacher, Gravurbetriebe, Metallbauer und Baumärkte ein, dazu
  Kettenbetriebe mit vielen Adressen und Callcenter ohne Ortsbezug; Gate 2 löscht nichts, der
  Bericht macht es über vier Listen sichtbar, der Mensch entscheidet in Gate 4.
  **Footprint-Regeln geschärft:** je Stadt höchstens ein eigener Betrieb auf einem bezahlten
  Platz, eigenes Cloudflare-Konto, kein Google Analytics und keine Search Console; Merz
  Sicherheit in Mannheim mit Premium und Top-Platzierung zum öffentlichen Preis, als normaler
  Vorgang.
  **Preisstufen auf Euro umgestellt:** Premium-Eintrag 97 € im Jahr, Stadt-Premium 29 € im
  Monat, Top-Platzierung 250 € einmalig; Landkreis- und Bundesland-Stufe als später zu
  aktivieren vermerkt. Siegelschnipsel auf `/auszeichnung/[slug].svg` und
  `/firma/[bundesland]/[stadt]/[slug]/` umgestellt, Alternativtext und Siegeltext deutsch mit
  Jahreszahl.
  Messwerte: keine deutschen. Alle Zahlen aus echten Läufen sind als Erfahrung aus dem
  englischen Pilotprojekt (Poolbauer Florida, Zaunbauer Colorado) gekennzeichnet.
  **Wartet auf:** Freigabe der deutschen Fassung, dann Gate 1.
- **2026-11-03** Durchsicht der deutschen Fassung abgearbeitet, sechs Mängel behoben. Kein Gate
  gelaufen, keine Daten abgerufen.
  **1. Verbotslisten fingen keine gebeugten Formen.** `lint_copy.py` und
  `skills/seo-content-engine/scripts/lint_article.py` verstehen jetzt **Wortstämme**: ein
  Listeneintrag, der auf `*` endet, trifft jede Fortsetzung (`lizenzier*` → „lizenziert",
  „lizenzierte", „Lizenzierung"), in Wörtern und in jedem Teil einer Wendung, weiter
  umlauttolerant. Beide Listen auf Stämme umgestellt, die von `konventionen` verlangten Wörter
  `Verband`, `Kammer`, `Verbraucherschutz` und `offiziell geprüft` ergänzt. Belegt am Prüfsatz
  der Durchsicht: vorher **ein** Treffer (`staatlich`), jetzt acht
  (`lizenzier*` 2, `zugelassen*`, `zertifizier*`, `verband`, `amtlich*`, `getestet*`,
  `staatlich`, Wendung `staatlich anerkannt*`); „geprüft" und „nicht zulassungspflichtig"
  schlagen weiter nicht an.
  **2. Widerspruch zwischen Verbotsliste und Siegel-Seite gelöst.** Die Rechts- und Amtswörter
  stehen in beiden Listen in eigenen Blöcken `[RECHTSWOERTER]` und `[RECHTSWENDUNGEN]`, und
  `lint_copy.py --erlaube-rechtswoerter` lässt genau diesen Block für eine einzelne Seite zu;
  die Floskeln bleiben verboten. Gilt nur für `/siegel/`, `/agb/` und Ratgeberseiten zur
  Rechtslage, **nie** für Stadttexte, Eintragsbeschreibungen oder die Startseite; festgehalten
  in `copy-gate` Abschnitt 1a. `check_city_copy.py` kennt den Schalter nicht. Wortband
  `/siegel/` von 400–700 auf **700–1.200** (sechs Kriterien plus Serviceversprechen plus
  Aufklärung; Probebau 784 Wörter), auch in `page-types`. Band der Bundesland-Seite (300–500)
  ist richtig: `site.regionIntro` ist im Template leer, deshalb 227 Wörter im Probebau – das
  Band greift erst, wenn Gate 5 den Einleitungstext geschrieben hat.
  **3. Spaltenwerte richtiggestellt.** `featured-tiers.md`: `featured` = `city`, `county`,
  `state` statt `stadt`, `landkreis`, `bundesland` (der Code liest nur die englischen),
  Zahlungslinks `STRIPE_LINK_CITY` und `STRIPE_LINK_BESTOF` nach `site.json`, eine Schreibweise
  der Stufennamen festgelegt (Stadt-Premium, Premium-Eintrag, Top-Platzierung; „Premium-Platz"
  bleibt der allgemeine Begriff aus `konventionen`). Dieselbe Verwechslung im Wiki behoben:
  `monetization-slots` nennt die drei Werte, `outscraper-columns` und `listings-cleaning` nennen
  nicht länger Spalten `bundesland`/`bundesland_slug` (es gibt sie nicht; das Bundesland steht in
  `state`/`state_code`) und halten fest, dass Gate 2 `premium` und `best_of_rank` nicht anlegt.
  **4. Sitemap-Angaben an den Code angepasst.** `launch-lean`: zum Start in die Sitemap kommen
  von den Einzelseiten nur `/siegel/` und `/ueber-uns/`; `/siegel/antrag/`,
  `/eintrag-beanspruchen/`, `/premium/`, `/kontakt/`, `/impressum/`, `/datenschutz/`, `/agb/`
  sind `noindex` und bleiben draußen (`noindexPaths` in `load.mjs`, geprüft von
  `check_live.py`). `siegel-programm`: `/siegel/antrag/` ist `noindex`, nicht indexiert.
  **5. Falsche Aufrufe berichtigt.** `check_city_copy.py --write` erwartet einen **Pfad** –
  vollständiger Befehl in `CLAUDE.md` und `copy-gate`. Für `--city-sizes` ist festgelegt: die
  Datei `05-city-sizes.json` schreibt Gate 5 unmittelbar nach `node dump-cities.mjs` aus
  `05-cities.json` (Einzeiler steht in `copy-gate`); maßgeblich für die Größenklassen bleibt
  `check_city_copy.py` über die Zeile `intro band:` der Pakete. `make_worker_listings.py` hat
  eine Argumentbehandlung und bricht nicht mehr mit `IndexError` ab.
  **6. Betreiber-Hilfen auf Deutsch und auf dieses Projekt.** `make_city_packets.py`
  (`--bundesland` statt `--state`, Vorgabe Deutschland statt eines einzelnen Landes, Zeile
  `bundesland:` je Stadt, deutsche Kreisnamen), `make_local_preview.py` (Argumentbehandlung,
  deutsche Beispielpfade), `fetch_sites.py` (deutsche Unterseitenwörter des Gewerbes,
  `Accept-Language: de`, deutsche Branchenbücher als „keine eigene Website"),
  `make_batches.py`, `run_batches.py` (deutsche Aufgabentexte) und `mail_worker.py` auf Deutsch
  umgestellt. Die **Paketschlüssel bleiben englisch** (`city:`, `intro band:`,
  `description band:`, `directory:`), weil `check_city_copy.py` und die Anweisungsdateien sie
  lesen; Begründung steht als Kommentar in beiden Skripten.
  **Zwei Fehler, die dabei auffielen und mitbehoben wurden:** `run_batches.py` suchte in der
  Prüfausgabe fest nach `failing: 0`, das nur `merge_enriched.py` schreibt – damit galt **jeder**
  Stadttextstapel als durchgefallen; die Markierung steht jetzt je Modus (`durchgefallen: 0` für
  `city-copy`). Und `mail_worker.py` las `site.json → state.name`, das es in der dreistufigen
  Fassung nicht gibt (`KeyError` beim Einrichten des Workers); es nimmt jetzt `country.name`
  („Deutschland") für die Worker-Variable `STATE_NAME`, deren Name englisch bleibt.
  **Wartet auf:** Freigabe der deutschen Fassung, dann Gate 1.
- **2026-11-03** **Prüfzeichen → Festpreis-Garantie.** Umgebaut, weil ein Prüfzeichen eine
  Eigenschaft des Betriebs beschreibt, eine Garantie aber ein Versprechen an den Kunden ist, und
  nur das Zweite dem Betrieb Kunden bringt: Der Preis steht öffentlich, vor dem Anruf, bei
  einem Dritten, der ihn bei Verstoß wegnimmt – das kann ein einzelner Betrieb nicht nachbauen.
  Vertrag: Abschnitt „Festpreis-Garantie" in `konventionen`. Umgesetzt: `siegel-programm` neu
  geschrieben (Dateiname und Wikilink bleiben, Titel „Festpreis-Garantie"); Adressen
  `/festpreis-garantie/` und `/festpreis-garantie/antrag/` überall; Spalten `garantie_tag`,
  `garantie_nacht`, `garantie_anfahrt` und die reservierte Spalte `preisschutz` in
  `clean_listings.py` (leer angelegt), `merge_enriched.py` (`EXTRA`, durchgereicht),
  `outscraper-columns` und `listings-cleaning`; Garantie-Antrag in `claim-form.html` mit den
  drei Preisen als Pflichtfeldern und den festen Feldnamen des Astro-Codes; Garantie-Nachweis in
  `featured-tiers.md` („Festpreis-Garantie {{JAHR}} · Türöffnung ab {{GARANTIE_TAG}} €",
  kostenlos, keiner Stufe zugeordnet); Mail-Worker-Kategorie `garantie_request`; Wortlisten:
  Stamm `garantie*` und die Garantie-Wendungen in den Rechtsblock, Ausnahme für den
  Programmnamen „Festpreis-Garantie" in `lint_copy.py` (`PROGRAMMNAME`), Regel in `copy-gate`
  Abschnitt 1b, `/premium/` neu in der Prüftabelle mit Schalter; `CLAUDE.md`, `README.md` und
  alle Wiki-Seiten auf die neue Wortwahl („Festpreis-Garantie 2026" mit drei Preisen /
  „Noch keine Festpreis-Garantie"). `make_worker_listings.py` nimmt `geprueft` nicht mit, also
  auch keine Preise; der Worker behandelt Einträge mit Garantie nicht gesondert. Offen:
  `templates/astro-skeleton.md` ist über die Garantie-Zeilen hinaus veraltet (englische
  Dateinamen, die im Template nicht mehr existieren). **Wartet auf:** Freigabe, dann Gate 1.
- **2026-11-03** **Gate 1 begonnen.** Build-Ordner `output/schluesseldienste-deutschland/`
  angelegt, `01-umfang.md` erstellt. Frage 1 (eigene Betriebe) beantwortet: 21 Websites, davon
  10 mit Telefonnummer; Erkennung in Gate 2 über `--owned-domains` und `--owned-phones` (beide
  per `--help` als vorhanden bestätigt); Merz Sicherheit in Mannheim ist die Hauptfirma,
  bezahlter Platz zum öffentlichen Preis erst nach dem Start. Frage 2 (Optik): Vorgabe, Marken
  des Templates unverändert.
  **Fehler in `fetch_dataforseo.py` behoben:** Der Länderfilter benutzte das von DataForSEO
  ungültige Feld `address_info.country` und ließ jeden `--estimate`/Lauf mit
  `40501 Invalid Field: 'filters'` scheitern. Gültig ist `address_info.country_code` mit
  ISO-Code; gegen die offizielle Filterliste geprüft (alle übrigen Filter – `domain`,
  `address_info.region`, `category`, `rating.votes_count` – sind gültig). Behoben über die
  Tabelle `COUNTRY_CODES` und die Funktion `country_code(name)`, Docstring nachgezogen. Danach
  Schätzung bestätigt: **3.102 `locksmith`-Einträge bundesweit, Abruf etwa 1,16 $**, ≥ 456
  Städte, keine Branchen-Warnung. Auffällig: `address_info.region` kommt im deutschen Bestand
  leer (Bundesland-Zuordnung erst in Gate 2).
  Frage 3 (Datenabruf): „1, abrufen" freigegeben. Abruf gelaufen: **3.102 Zeilen** nach
  `input/listings-raw.csv`, gemeldete Kosten **1,1771 $**, 1.266 Städte, 861 mit E-Mail,
  `last_updated_time` 2023-05-24 bis 2026-10-07. `01-umfang.md` steht auf
  `wartet-auf-freigabe`. **Wartet auf:** Freigabe von `01-umfang.md`, dann Gate 2.
- **2026-11-03** **Gate 1 freigegeben, Gate 2 gelaufen.** `clean_listings.py` auf
  `input/listings-raw.csv` mit `--category "locksmith"` (englisches Kategorie-Label in den Daten,
  nicht „Schlüsseldienst“ – der Abholbericht schlug fälschlich das deutsche Label vor),
  `--chain-addresses 3` (Spec: „Namen an mehr als drei Adressen“; der Vergleich im Skript ist
  strikt `>`), beiden owned-Schaltern (10 Nummern, 21 Domains).
  Ergebnis: **3.102 → 2.912 behalten** (93,9 %); verworfen 102 veraltet, 88 Dubletten; 1.008 dünn;
  2 eigene Zeilen; `02-listings-clean.csv`, `02-domains.txt` (2.029), `02-clean-report.md`.
  **Zwei Datenmängel behoben (vom Betreiber freigegeben):**
  (1) **Bundesland fehlte komplett** – DataForSEO liefert für DE kein `region`; `clean_listings.py`
  leitete es nicht aus der PLZ ab. Autoritativen **GeoNames-PLZ-Datensatz** (CC BY 4.0) nach
  `scripts/data/geonames-de-plz.tsv` gevendert (23.295 Zeilen, 10.814 PLZ; `scripts/data/README.md`)
  und `clean_listings.py` erweitert (`load_plz_index`, `assign_from_plz`, `_pick_city`): Bundesland
  aus der PLZ, deutscher Name aus dem Kürzel (nicht aus GeoNames’ teils englischem Namen).
  Ergebnis: **2.911/2.912 zugeordnet**, nur 64760 Oberzent offen (GeoNames-Lücke, für Gate 4
  markiert). Der Rhein-Neckar-Dreiländerrand löst exakt auf (RP/BW/HE).
  (2) **Städtenamen englische Exonyme** (Munich/Cologne…) und 300 leer – aus PLZ/`address`-Feld auf
  Deutsch normalisiert: 349 Exonyme ersetzt, 300 gefüllt; Stadtstaaten BE/HH auf eine Stadt gezogen
  (Berlin 163, Hamburg 77), Bremen bleibt Bremen+Bremerhaven; 2 leere PLZ aus `address` nachgezogen.
  **Verteilung:** NW 666, BY 409, BW 376, NI 237, HE 213, BE 162, SN 154, RP 119, BB 97, SH 96,
  MV 78, HH 77, ST 77, TH 72, SL 46, HB 30. 1.257 Städte, 216 ab 3 Einträgen (halten 1.614 Zeilen).
  **Gate-4-Listen im Bericht:** fremde Gewerbe (Metallbau 240, Schuhmacher 87, Baumärkte 32,
  Gravur 19, Kfz 10), 841 nur über Nebenkategorie, Ketten (OBI 22, PM Service 9 u. a.).
  **Wichtiger Befund für den Betreiber:** von 21 eigenen Betrieben erscheinen nur **2** überhaupt
  in den Google-Daten (Merz Sicherheit Mannheim; eine Ludwigshafener Zeile über Telefon) – die
  übrigen 19 haben kein bewertetes Google-Profil unter `locksmith` und wurden nicht etwa verworfen.
  **Wartet auf:** Freigabe von `02-listings-clean.csv`, dann Gate 3.
- **2026-11-03** **Gate 2 freigegeben; eigene Betriebe nachgetragen; Gate 3 begonnen.**
  `add_own_listings.py` (Regeln [[eigene-betriebe]]) trug 12 eigene Betriebe nach (1 Dublette
  übersprungen): **2.912 → 2.924**, alle owned/thin/ohne Bewertung/ohne Garantie.
  **Umfang Gate 3 geändert (Betreiber):** nicht BW/RP/HE + 30 Städte, sondern **alle Einträge mit
  Belegbasis**. Belegklassifikation: **2.672 mit Textgrundlage** (Maps-Text oder lesbare Website),
  **252 ohne jeden Beleg → bleiben Grundeinträge** (nicht anreichern).
  Merkmalsdatei `03-attributes.json` aus `scripts/examples/` kopiert (14 Merkmale, Kern
  `schluesseldienst_kern`, 6 `service`-Blöcke = die sechs Leistungsseiten). Websites gelesen
  (`fetch_sites.py`), Belege gebaut (`build_evidence.py`, ~2,2 Mio. Token, 761/Eintrag).
  **Stapelläufer rechnet über das Claude-Abo** des Betreibers (kein API-Key), Verbrauch zählt
  gegen das Wochenkontingent; `run_batches.py` protokolliert jetzt die **echten Token** je Stapel.
  **Vier Skriptkorrekturen in Gate 3:**
  1. `fetch_sites.py` dekodierte latin-1/1252-Seiten als UTF-8 und packte gzip nicht aus → 48
     Cache-Dateien mit Mojibake/Binär. Neu: `_decode` (UTF-8 zuerst, tolerant gegen wenige
     Fehlbytes, dann deklarierte Kodierung, dann cp1252) und `_decompress` (gzip/deflate nach
     Header oder Magic-Bytes). Betroffene neu geholt: 48 → 1 (Rest ist eine Mojibake-Stelle in der
     Meta-Angabe der Quelle selbst).
  2. `make_batches.py` stürzte an Zeilen ohne Bewertung ab (`int('')`); rendert jetzt
     „rating: none" für die nachgetragenen eigenen Betriebe.
  3. `run_batches.py`: Token-Protokollierung (siehe oben).
  4. **Sechs Textregeln** vom Betreiber verlangt, in `enrichment-instructions.md` geschärft und als
     harte Prüfungen in `merge_enriched.py` verankert (lassen den Zusammenbau scheitern): keine
     Preise/Prozent, keine Bewertung/Sterne im Text, keine Kontaktdaten (Telefon, E-Mail,
     Straße+Nr.), keine Leseransprache (Sie/Ihr/Imperativ), nichts aus Karriere-/Partnerbereichen,
     keine Google-Ausstattungsmerkmale als Fließtext. Die alte Regel, die die Bewertungszeile
     verlangte, und die Erlaubnis für Website-Preise wurden entfernt.
  **Probeläufe auf Sonnet:** 40er-Stapel (erst mit Preisen, verworfen), dann 20er-Stapel mit den
  geschärften Regeln: **20/20 bestanden, 0 Verletzungen**, 997.766 Token / 0,975 $ (~50k Token,
  ~4,9 ct je Eintrag). Hochrechnung voller Lauf (2.672): **~130 $-Äquivalent**, überwiegend
  Cache-Reads, ~2,5–3 h bei 3 Läufern.
  **Für Gate 4 vermerkt:** Eintrag „Sicherheitsberater für Mechanische Nachrüstung…" (Goslar) ist
  ein keyword-gefüllter Google-Name; der echte Firmenname laut eigener Website ist „Schlüsseldienst
  Meineke" – Beispiel für schlechte Eintragsnamen, die Gate 4 prüft.
  **Wartet auf:** Freigabe des 20er-Probestapels, dann voller Gate-3-Lauf über die 2.672.
- **2026-11-04** **Gate 3 voll gelaufen.** 20er-Probestapel freigegeben, dann 86 Stapel (2.652
  Einträge) auf Sonnet im Hintergrund, Monitor mit 5-%-Abbruchregel (griff nicht). Ergebnis:
  **86/86 bestanden, 0 durchgefallen, 0 Wiederholungen.** Verbrauch **123,06 $-Äquivalent,
  131,96 Mio. Token, 4,6 ct/Eintrag, 3 h 12 min** – deckt sich mit der Hochrechnung (~130 $).
  `merge_enriched.py --basic-unanswered` schrieb `03-listings-enriched.csv`: **2.924 Zeilen,
  2.672 angereichert, 252 Grundeinträge** (ohne Beleg, jedes Merkmal „keine Angabe"). Dünne
  Einträge 1.020 → 741. Merkmalszählung u. a. **schluesseldienst_kern: 1.432 wahr / 507 falsch /
  733 keine Angabe** – die 507 (darunter 75 mit primärer Kategorie `Locksmith`) sind die
  Kernarbeits-Entscheidung für Gate 4. Bericht `03-enrich-report.md` geschrieben (Website-Status,
  Verbrauch vs. Hochrechnung, Merkmalszählung, core=false nach Kategorie, 737 Läufer-Notizen
  zusammengefasst, offene Punkte: 507 core=false, schlechte Namen wie Goslar/„Meineke", 252
  Grundeinträge, Vermittler). **Wartet auf:** Durchsicht `03-cache/review.md` + Freigabe, dann
  Gate 4.
- **2026-11-04** **Gate 3 freigegeben, Gate 4 begonnen.** Betreiber-Korrektur zu den 507
  `kern=false`: zwei Gruppen. **431 fremde Gewerbe ausschließen** (`04-exclusions.csv`), **76
  locksmith-Kategorie behalten** als Grundeinträge (75 `Locksmith` + 1
  `emergency_locksmith_service`; Liste `04-keep-locksmith-review.md` zur Ausreißer-Durchsicht).
  Behalten nach Ausschluss: **2.493**. Zahlen für die Entscheidungstabelle gerechnet:
  Stadt-Mindestzahl 2 → 380 Seiten/1.755 Einträge, 3 → 170/1.335; `foldMaxKm` 30 → 310
  eigenständige Ortsseiten, 50 → 98 (+4 ohne Koordinaten); dünn nach Ausschluss 675 (nicht dünn
  1.818); Sitemap zum Start 2.324 (foldMaxKm 30) bzw. 2.112 (50). Bundesländer-Reihenfolge nach
  Einträgen (NW 582 … HB 25), alle 16 mit Seite. `04-plan.md` (Entwurf) mit Entscheidungstabelle
  und Vorschlägen (Mindestzahl 3, foldMaxKm 50, sechs Leistungsseiten) geschrieben.
  **Wartet auf:** Entscheidungen zu Mindestzahl/foldMaxKm (und Durchsicht Keep-Liste, Ketten,
  Callcenter), dann Gate 5.
- **2026-11-04** **Gate-4-Entscheidungen (Betreiber):** Stadt-**Mindestzahl 2**, **foldMaxKm 30**.
  Begründung: Notdienst fährt 20–30 km, bei 50 km erschienen Betriebe aus 45 km auf fremden
  Stadtseiten. Neu gerechnet mit Mindestzahl 2: **380 Stadtseiten**, und bei foldMaxKm 30 nur
  **80** eigenständige 1-Eintrag-Ortsseiten (die 310 galten für Mindestzahl 3 – korrigiert).
  Sitemap zum Start **2.224** (die 80 Ortsseiten zunächst draußen). **Gate-6-Regel:** die 80
  1-Eintrag-Ortsseiten starten außerhalb der Sitemap, nach der 30-Tage-Prüfung tranchenweise
  frei – in `06-launch.md` festgehalten. Bestätigt: jede Stadt ab 2 Einträgen bekommt eine eigene
  Seite (Nürnberg 22, Fürth 8, Mannheim 19, Ludwigshafen a. Rh. 5, Heidelberg 7; getrennt von
  Namensnachbarn). Für Gate 5 vermerkt: Template-Mindestzahl ist 3 – auf 2 parametrisieren.
  **Wartet auf:** Durchsicht Keep-Liste (76) und Kandidatenlisten Ketten/Callcenter, dann Gate 5.
- **2026-11-04** **Gate 4: drei Listen gerechnet, Datenstand steht.** Keep-Liste (75 Locksmith)
  nach Betreiber-Regeln vorsortiert: **alle 75 → Gruppe B (behalten)** (irgendwo Schloss-/Schlüssel-
  Bezug), 0 Gruppe A, 0 Gruppe C; `04-keep-sorted.md`. **Ketten** (`04-chains.md`): 42 Gruppen
  gleichen Namens in ≥2 Städten, aber **0 Standorte** erfüllen die Ausschlussregel (geteilte
  Domain+Nummer und keine prüfbare Anschrift) – alle haben eigene Nummer oder Anschrift.
  **Callcenter** (`04-callcenter.md`): Daten sind sauber (0 Postfach, 7 ohne Straße, 3×0800),
  Vorwahl-Prüfung datenintern (Heimvorwahl je Stadt); nur **2 Kandidaten** mit ≥2 Merkmalen
  (beide nur „keine Straße + Mobil", echte Einmannbetriebe ohne Straßenangabe), kein owned; der
  1 `emergency_locksmith_service` ohne Merkmal → bleibt. **Template** `site.json` auf
  `cityFloor: 2`, `foldMaxKm: 30` gesetzt. Datenstand: **431 ausgeschlossen, 2.493 behalten**.
  **Wartet auf:** Entscheidung 9 (2 Callcenter-Kandidaten) und 10 (4 Orte ohne Koordinaten),
  dann Gate 5.
- **2026-11-04** **Gate 4 abgeschlossen; vier Betreiber-Nachträge.** (1) **Callcenter:** Merkmal
  „keine Straße" (und „nur Mobil ohne Straße") gestrichen – Service-Area ist Normalfall, Google
  blendet die Anschrift aus. Verbliebene Merkmale: Vorwahl≠PLZ, Postfach/Packstation/c-o, nur
  0800, Nummer in mehreren Städten. Ergebnis **0 Kandidaten**; `04-callcenter.md` neu. (2)
  **Koordinaten im Skript:** `add_own_listings.py` geokodiert jetzt über Nominatim (1 Anfrage/s,
  eigener User-Agent) mit Rückfall auf den PLZ-Mittelpunkt aus dem GeoNames-Datensatz; neue
  Spalte `geo_precision` (exact/plz), PLZ-Mittelpunkte zeigen später die Ortsfläche. Vendorter
  Datensatz um lat/lon erweitert; `clean_listings.py` setzt `geo_precision=exact` für
  Scrape-Zeilen. Pipeline neu gelaufen: alle **12 eigenen Betriebe exakt geokodiert**; die 4
  1-Eintrag-Orte falten innerhalb 30 km (Sinsheim→Kraichtal, Lampertheim→Viernheim,
  Frankenthal→frankenthal-pfalz, Bensheim→Heppenheim); 80 eigenständige Ortsseiten unverändert.
  (3) **Stadtseiten-Sortierung** in `konventionen` festgehalten: nach bezahlten Plätzen →
  Garantie → Festnetz mit passender Ortsvorwahl → Rest (je Gruppe nach Bewertung); Mobil oder
  Mehrstadt-Nummer zählt nicht als Ortsbezug (ersetzt „Garantie verändert die Reihenfolge
  nicht"). (4) **Festpreis-Garantie-Voraussetzung 2** verschärft: Festnetz mit passender
  Ortsvorwahl, Mobil allein genügt nicht – in `konventionen`, `siegel-programm`, der
  `/festpreis-garantie/`-Seite und beiden Antragsformularen (Pflichtfeld). Datenstand fix:
  **431 ausgeschlossen, 2.493 behalten.** **Wartet auf:** Freigabe der Voraussetzungsliste, dann
  Gate 5.
- **2026-11-04** **Vier weitere Betreiber-Nachträge.** (A) **Voraussetzung 4** gelockert: „liegen
  mind. 5 Google-Bewertungen vor, Schnitt ≥ 4,0; sonst entscheiden die übrigen Voraussetzungen"
  (Garantie = Preissicherheit, nicht Bekanntheit). In `konventionen`, `siegel-programm`,
  `/festpreis-garantie/`-Seite (+ Abschnitt „nicht geprüft": keine Aussage über Bekanntheit) und
  beiden Formularen (Google-Profil jetzt optional). (B) **Ortsnamen-Normalisierung** in
  `clean_listings.py` (`city_base`/`canonicalize_cities`): amtliche Zusätze fallen beim Vergleich
  weg, Varianten derselben Stadt < 5 km bekommen die häufigste Schreibweise; `add_own_listings.py`
  übernimmt die Scrape-Schreibweise (reuse der Normalisierung). Ergebnis: **1 Scrape-intern**
  (Königstein i.Ts. ← Falkenstein), **1 eigener** (Frankenthal → Frankenthal (Pfalz)) – die
  Daten waren schon sauber. `merge_enriched.py` toleriert jetzt verwaiste Antworten (Slug durch
  Umbenennung geändert) unter `--basic-unanswered`; der eine betroffene eigene Eintrag
  (Frankenthal) wird Grundeintrag (regeneriert beim nächsten Vollbau). Pipeline neu: **2.670
  angereichert, 254 Grundeinträge**. (C) **Mittelstadt-Schwelle (Vorschlag, noch nicht
  umgesetzt):** Einwohner aus GeoNames cities5000 (Feature P, Name + Bundesland). Schwelle 20.000
  → **+180** Stadtseiten (alle 1 Eintrag), 30.000 → **+84**; Sinsheim (37.036) fällt sonst auf
  Kraichtal (14.416), Bensheim (41.124) ganz. Würden wie die 80 Ortsseiten behandelt (Start außer
  Sitemap, Tranchen). **Wartet auf:** Freigabe der Mittelstadt-Schwelle (20k/30k/keine), dann
  Gate 5.
- **2026-11-04** **Mittelstadt-Regel: 20.000 gewählt und umgesetzt.** Datensatz
  `scripts/data/de-city-population.tsv` (GeoNames cities5000, CC BY 4.0) vendored; `clean_listings.py`
  und `add_own_listings.py` schreiben die Spalte `population`; `site.json` trägt
  `cityMinPopulation: 20000`; `load.mjs` gibt einer Stadt unter der Mindestzahl mit
  `population ≥ cityMinPopulation` eine eigene Seite und setzt alle Stadtseiten mit `count ≤ 1`
  auf `noindex` (Start außerhalb der Sitemap, Tranchen). `launch-lean`, `06-launch.md` und
  `04-plan.md` angeglichen. Seitenbild (simuliert): **381 Stadtseiten ≥ 2 Einträge**, **260
  eigenständige 1-Eintrag-Seiten** (66 Entfernung, 180 Einwohner, 14 beides), 475 gefaltet;
  Start-Sitemap ~2.225, Tranchen 260 + 675 dünne. **Gate 4 abgeschlossen.** Verifikation der
  `load.mjs`-Logik erfolgt mit `npm run build` in Gate 5. **Wartet auf:** Start von Gate 5.

- **2026-11-04 — Stadttext-Probestapel (20 Städte, 2 Modelle) + Welle-1-Stichprobe.** Faktenblatt
  mit 5 belegten Branchenfakten gefüllt (HWK/Handwerksordnung, Verbraucherzentrale, K-EINBRUCH,
  Stiftung Warentest). 20 gemischte Städte je einmal auf **Sonnet** (2,94 $, 14,7 ct/Stadt, alle
  bestanden) und **Haiku** (1,05 $, 5,3 ct) geschrieben. Größengewichtet auf 729 Seiten: Sonnet
  ~86 $, Haiku ~30 $. **Unterscheidbarkeit:** Sonnet 0 fast-gleiche Sätze; Haiku 4 Schablonen über
  12 der 20 Städte (ein Faktenblatt-Satz fast wörtlich, zwei Bewertungszeilen, ein Verzeichnis-
  Meta-Satz). Herkunft: beide ~70–76 % stadteigene Wörter, nur ~5 % Faktenblatt. **`check_city_copy.py`
  um einen Fast-gleich-Durchgang erweitert** (Jaccard ≥ 0,75, ≥3 Städte) – den alten Exakt-Vergleich
  bestand Haiku trotz Schablonen. **Empfehlung: Stadttexte auf Sonnet.** Welle-1-Stichprobe aus den
  breiten Kategorien bestätigt: `kern≠true` aus security/safe-Kategorien gehört per Gate-4-Ausschluss
  heraus. Nebenfund: 9 Städte ohne Bundesland (ausländische Grenzorte, u. a. Basel mit 9 Einträgen).
  Bericht: `berichte/2026-11-04-stadttext-probe.md`. **Wartet auf:** Entscheidungen des Betreibers.

- **2026-11-04 — Grenzorte, Textregel für 180 breite Einträge, Gegenprobe.** (1) 18 Einträge in 7
  ausländischen Grenzorten (Basel 6, Binningen/Kreuzlingen/Münchenstein, Słubice, Forbach,
  Spicheren) gedroppt; Oberzent auf Hessen korrigiert; „Unbekannt" (Schlüsseldienst Leipzig Herrmann,
  ohne Adresse) zur Entscheidung vorgelegt. (2) Textregel des Betreibers (Türöffnung im Text
  maßgeblich, nicht `kern`) per LLM auf alle 180 Einträge der Kategorien Alarm/Tresor angewandt:
  **135 ausschließen, 45 behalten**, in `04-exclusions.csv`. 25 Divergenzen zu `kern` (17×
  kern=true→ausschließen, 8× kern≠true→behalten) vorgelegt. Eichfälle ast/Stürmer/Reiher richtig
  getroffen. (3) Gegenprobe der 431 Gate-4-Drops: alle sauber, die 115 „Türöffnung"-Erwähnungen sind
  sämtlich Verneinungen. `04-exclusions.csv` nun **595 Drops**. Sonnet für Stadttexte freigegeben,
  aber **noch nicht gestartet** — wartet auf Durchsicht der Divergenzen. Bericht:
  `berichte/2026-11-04-breite-kategorien-und-grenzorte.md`.

- **2026-11-04 — Textregel ergänzt (Selbstbezeichnung) und neu angewandt.** Betreiber: Gruppe B (8)
  bestätigt behalten; Gruppe A 12/17 bestätigt, 5 zu hart. Regel ergänzt: Selbstbezeichnung als
  „Schlüsseldienst" (Name/Text) zählt als Beleg, ebenso Havarie-/Not-/Schlossnotdienst (nicht
  Tresor); Ausnahme bei Verneinung/Abgrenzung/Drittbezug. Begründung im Wiki
  (`directory-overview.md` Punkt 3): „Schlüsseldienst" ist im Deutschen die Aussage, Türen zu öffnen.
  Ergänzte Regel per LLM auf alle 135 Ausschlüsse angewandt: **18 kommen zurück** (13 davon waren in
  der Divergenzliste unsichtbar, kern=keine Angabe). 180-Bilanz 63/117. `04-exclusions.csv` 578.
  Leipzig Herrmann gedroppt. B+M Halle = 5 echte Filialen, keine Dublette. Bericht:
  `berichte/2026-11-04-textregel-ergaenzt-rueckkehrer.md`.

- **2026-11-04 — Stadttexte auf Sonnet erzeugt (792 Seiten).** Ausschlüsse (578) angewandt →
  3.809 Einträge, 792 Stadtseiten; Oberzent unter Hessen. Sonnet-Hauptlauf 69,99 $, 8,9 ct/Stadt,
  85 min, 111/112 im 1. Versuch; Nachläufe ~2,2 $; `city-copy.json` 792/792, 0 Durchfaller.
  **Slug-Kollision behoben** (friedberg/halle/senden): `make_city_packets.py` schlüsselt jetzt nach
  vollem `key`, vorhandene Pakete/Antworten umgeschlüsselt. **Near-Dup-Prüfung subquadratisch**
  gemacht (invertierter Index/Prefix-Filter) und 16+1 Schablonen neu geschrieben.
  Bericht: `berichte/2026-11-04-stadttexte-sonnet-fertig.md`.

- **2026-11-04 — Bewertungszahlen, Slug-Audit, Verhaltens-Ausschlüsse (Analyse + Härtung).**
  (1) 775/792 Stadttexte nennen datenstämmige Zahlen im Fließtext. Harte Regel in
  `city-copy-instructions.md` ergänzt (keine Bewertungsschnitte/-zahlen, Eintragszahlen je Stadt,
  km; qualitative Rangaussagen erlaubt), widersprüchliche Stellen umgeschrieben; Prüfung in
  `check_city_copy.py` ergänzt (meldet 775 durchgefallen). Gezielter Umschreib-Lauf wartet auf
  Freigabe (~5–12 $, Probe zuerst). (1c) Nur 4 Eintragsbeschreibungen mit Zahl, alle DataForSEO.
  (2) Slug-Audit: Eintrags-Slugs eindeutig; Stadtebene per vollem `key` behoben; keine zweite Stelle.
  (3) Vier Verhaltens-Drops identifiziert (Herzog/Mannheim, Kurt/Nürnberg, Schlüssel One/Erlangen+Fürth),
  warten auf Bestätigung + Vorgänge; Wiki `framework/conduct-exclusions.md`. Bericht:
  `berichte/2026-11-04-bewertungszahlen-kollision-ausschluesse.md`.

- **2026-11-04 — Datenstand abgeschlossen + Gate 5 gestartet.** Vier Verhaltens-Drops angewandt
  (`verhalten_betreiber`), Mannheim/Nürnberg/Erlangen/Fürth neu erzeugt (ohne die Betriebe,
  zahlenfrei, alle behalten ihre Seite). 3.805 Einträge, 792 Stadtseiten, `check_city_copy` 792/792.
  **Gate 5:** `npm run build` läuft durch (4634 Seiten), Rechtstexte erzeugen aus site.json,
  Schriften selbst gehostet, Maps nur nach Klick, kein aggregateRating, Sitemap ohne noindex-Seiten,
  featuredPreview=false. **Startsperren** (in `05-build-report.md`): (1) contact.formEndpoint fehlt
  (PFLICHT), (2) Stripe-Links fehlen, (3) Ratgeber leer, (4) Anwaltsprüfung Rechtstexte + USt-IdNr./
  Telefon offen, (5) fünf Schweizer Grenzorte noch im Datenstand (Entscheidung). Bericht:
  `output/schluesseldienste-deutschland/05-build-report.md`.

- **2026-11-04 (Nachtlauf):** Autonomer Lauf, sieben Punkte erledigt. Grenzorte: 5 Schweizer Orte
  (Allschwil, Arlesheim, Oberwil, Riehen, Siegershausen) gedroppt, kein weiterer Auslandsort übrig
  → 3.800 Einträge / 787 Stadtseiten. Impressum: USt-IdNr. und Telefon als bewusst leer entschieden
  (kein Blocker mehr). Formularannahme als Cloudflare Pages Function gebaut (`/api/claim`), PFLICHT-
  Sperre weg; Cloudflare-Bindungen (KV `EINSENDUNGEN`, `send_email` `SEB`) bleiben als Betreiber-
  Klicks offen. Linkcheck: 0 gebrochene/leere interne Links, keine noindex-Verlinkung. Screenshots:
  12 Seiten × 1440/390 px unter `berichte/screenshots/`. Textgate: Startseite, Bundesländer,
  „Über uns" bestanden; Stadttexte 787/787. **Fünf Ratgeberseiten** aus den zugelassenen Quellen
  geschrieben (nicht mit der seo-content-engine-Skill, da deren SERP-Basis die Quellenregel
  verletzt), alle durch `lint_copy.py --erlaube-rechtswoerter`; 0 $ externe Kosten. Berichte:
  `berichte/2026-11-04-morgenbericht.md`, `output/schluesseldienste-deutschland/05-build-report.md`.

- **2026-11-05:** Darstellungsfehler behoben. Sterne (★/☆) und Häkchen (✓) waren Schriftzeichen
  außerhalb des Latin-Auszugs und erschienen als Kästchen → Inline-SVG (`components/Star.astro`,
  `Check.astro`). `latin-ext` zusätzlich eingebunden, damit europäische Namen (ẞ, Š, İ, ş) rendern;
  Emoji/fremde Schriften werden in `load.mjs` (`sanitizeGlyphs`) aus Freitext entfernt; neue
  Build-Prüfung `scripts/check-glyphs.mjs` als `postbuild` scheitert bei jedem Zeichen außerhalb
  latin+latin-ext. Startseite ohne die 787er-Stadtliste (Verweis „Alle Städte" auf `/verzeichnis/`),
  Höhe 8.430 px (1440). Suchfeld-Platzhalter gekürzt; U+FEFF in load.mjs (Regex, gewollt) auf Escape
  umgestellt. Nebenbei: Öffnungszeiten zeigten „[object Object]" (DataForSEO-Array), `normalizeHours`
  repariert. Bericht: `berichte/2026-11-05-darstellungsfehler-und-startseite.md`.

- **2026-11-05 (Eintragsseite):** „Leistungen und Angaben" zeigt nur noch bestätigte Merkmale
  (Wert true); nicht bestätigte werden weggelassen, „Keine Angaben zu …"-Zeile raus; ohne
  bestätigtes Merkmal entfällt der ganze Abschnitt. **2.394** Einträge zeigten bisher die Fehlanzeigen-
  Liste; **1.453** (38 %) haben nach der Änderung keinen Merkmals-Abschnitt (1.403 ohne jedes bekannte
  Merkmal = fehlende Website-Beleggrundlage) → Frage an Daniel, ob Gate-3-Erkennung/Abdeckung
  nachgebessert wird (offen, nicht angefasst). Bewertungsschlagwörter (`reviews_tags`, u. a.
  „damage (45)") ersatzlos entfernt; nirgends sonst gerendert, bleibt in den Daten. `normalizeHours`:
  vorhandener leerer/`null`-Tag → „Geschlossen" (DataForSEO schreibt Ruhetag als `"sunday": null`).
  Städtezahl: 577 = indexierte Städte (≥2 Einträge), 787 = inkl. 210 kleinerer Orte; Verweise sagen
  jetzt „Alle Städte" (ohne Zahl). Bericht:
  `berichte/2026-11-05-eintragsseite-merkmale-schlagwoerter.md`.

- **2026-11-05 (Vorlage, zur Entscheidung):** Von den 1.453 Einträgen ohne bestätigtes Merkmal sind
  **204** indexiert (= thin=false) und **1.249** noindex (= thin=true) — exakte Überdeckung, also
  kein Startproblem. 204 liegt auf Daniels „unter-200"-Grenze. Vorgelegt (nicht umgesetzt): Zuordnung
  Google-`subtypes` → Merkmale, nur eindeutige (Locksmith→kern, Key duplication→schluessel_nachmachen,
  Emergency locksmith→kern, Burglar alarm→einbruchschutz); rettet 125 der 204, global +503/+315/+60.
  Dazu Empfehlung zur leeren rechten Hälfte der Stadtseiten (Sprungliste statt Karte). Entscheidung
  offen. `berichte/2026-11-05-merkmalserkennung-subtypes-vorlage.md`.

- **2026-11-05 (subtypes angewandt + Sprungliste):** Geprüft: kein Skript/Build liest
  `core`/`schluesseldienst_kern` für Aufnahme/Ausschluss/Sichtbarkeit; `apply_exclusions.py`
  droppt nur per `slug` aus dem eingefrorenen `04-exclusions.csv`. Änderung daher in der
  angereicherten CSV, `listings.csv` reproduziert (4.387→587 drop→3.800). 04-exclusions 587 → 587,
  Build 3.800 → 3.800, kein ausgeschlossener Eintrag zurück. Eindeutige subtypes → Merkmal
  angewandt, konservativ (nur keine-Angabe→wahr, `falsch` bewahrt: 9 kern, 2 nachmachen). Neu wahr:
  +496 kern, +313 nachmachen, +60 einbruchschutz; 809 Einträge mit ≥1 neuem Merkmal, 125 der 204
  gerettet. Herkunftssatz im Hinweiskasten ergänzt. Leistungsseiten: nur Einbruchschutz ändert sich
  (1.261→1.321), Stichprobe 10 alle korrekt; Türöffnung 1.572 unverändert. Stadtseiten:
  Sprungliste „Betriebe in <Stadt>" (Anker `#b-<slug>`) ab 8 Betrieben, sonst aus; Mannheim 20,
  Tuttlingen/Emden ohne. Bericht: `berichte/2026-11-05-subtypes-merkmale-angewandt-sprungliste.md`.

- **2026-11-05 (Gate 6, Teil 1 – Deploy):** Auf Cloudflare Pages ausgeliefert, Projekt
  `schluesseldienste-deutschland`, Produktionszweig `main`, Adresse
  https://schluesseldienste-deutschland.pages.dev/. whoami ok (Konto Domholdinggmbh, keine
  IP-/Rechtefehler, IPv4-first). KV-Namespace `EINSENDUNGEN` angelegt (id in wrangler.toml) und
  **über wrangler gebunden** — kein Dashboard nötig. `send_email` wird von Pages in der Konfig NICHT
  unterstützt (auskommentiert); gehört ins Dashboard und ist erst für den Mail-Worker nötig.
  `check_live.py` gegen pages.dev: alle 22 Prüfungen bestanden, Sitemap 2.807 Adressen. pages.dev
  sendet `X-Robots-Tag: noindex` (live bestätigt) → kein Doppelinhalt, kein Problem. Domain/Sitemap/
  Suchmaschinen bewusst noch nicht. Bericht: `berichte/2026-11-05-gate6-deploy-pages-dev.md`.

- **2026-11-05 (Gate 6, Teil 1 korrigiert):** KV-Namespace `EINSENDUNGEN` zuerst angelegt, echte id in
  wrangler.toml, dann Build/Deploy. `send_email` recherchiert: Pages Functions unterstützen es NICHT
  (Doku listet 12 Binding-Typen ohne E-Mail; wrangler lehnt es ab) → Binding auskommentiert, ohne
  ausgeliefert; Einsendungen gehen in KV, Daniel liest im Dashboard. KV zur Laufzeit als gebunden
  bestätigt. **Bug gefunden+gefixt:** `functions/api/claim.ts` `seite()` nutzte `Response.redirect`
  mit relativem Pfad → 1101 bei jedem Formular-POST; jetzt relativer `Location`-Header (live: 303
  bestätigt). `cloudflare:email` nur noch Typ-Import + dynamisch. Benachrichtigungswege im Bericht
  (KV+Dashboard jetzt; Mail-Dienst oder eigener Worker + Email Routing später; Ziel = Daniels
  verifiziertes Postfach, nicht info@). check_live alle bestanden, Sitemap 2.807. pages.dev noindex
  live bestätigt. Bericht: `berichte/2026-11-05-gate6-deploy-korrigiert-sendemail-kv.md`.

- 2026-11-05 WO-5: (1) Apex-Domain ans Pages-Projekt angehängt – Status pending, „CNAME record
  not set"; Token ist Pages-beschränkt, kann DNS nicht setzen → Daniel setzt den CNAME (Dashboard,
  ein Klick) oder gibt DNS/Rules-Token; www→Apex + check_live gegen echte Domain stehen aus.
  (2) Merz `premium=true` (Mannheim) → Kennzeichen „Premium-Eintrag", AES ohne Platz; kein Band
  (Band liest nur `featured`); Platz 1 durch Score 5,0/355, nicht manuell. (3) „Über uns" neu:
  Mission zuerst, Serviceversprechen + Verbraucherzentrale-Quelle, DOM Holding ein Satz + Schema,
  Startseite ohne Holding, Fuß behält sie; Gate bestanden. (4) `schluesseldienst-josef-mannheim`
  ausgeschlossen (verhalten_betreiber); Mannheim-Text per Pipeline neu, ohne Lücke; Nachbarn
  sauber. (5) Drei Überschriften A/B/C gebaut und verglichen; A/B mit Branchenzeile über der H1
  gate-fähig, jetzige Fassung wiederhergestellt/live. Neuer Build auf pages.dev ausgeliefert.
  Bericht: `berichte/2026-11-05-domain-merz-ueberuns-josef-ueberschriften.md`.

- 2026-11-05 Nachtrag: Merz zusätzlich `featured=city` → Premium-Band der Mannheimer Seite (ab
  29 €, Stadt-Preis steht schon in `tiers.city`). Dabei Fund+Behebung: `homeFeatured` zog
  state+county+city → ein Stadtplatz wäre auch im Startseiten-Band erschienen; jetzt speist **nur
  `featured=state`** das Startseiten-Band (load.mjs), Preis-Prop → `tiers.state.price`
  (DirectoryHub). Startseiten-Band damit ohne eigenen Betrieb und ohne Preis-Label. Preis für die
  Startseiten-/Bundesland-Stufe gehört in `tiers.state` (site.json) + /premium/ (Zeile erscheint
  bei gesetztem Preis). Ausgeliefert `8992ce52`.

- 2026-11-05 Folgerunde: (1) Hook-Screenshots A/B/C + Band-Bilder ins Repo
  (`berichte/screenshots/hook-{a,b,c}-1440.png`, `band-mannheim.png`, `band-startseite.png`),
  Überschriften als Text im Bericht. (2) Entscheidung: Startseiten-Band nicht bepreisen
  (`tiers.state` ohne Preis, keine `country`-Stufe) bis Zahlen nach der 30-Tage-Prüfung; Begründung
  + Trennungs-Warnung „Bundesland ≠ Startseite" in [[monetization-slots]] („Das Startseiten-Band"),
  Stadt-Premium-Zeile dort korrigiert (Startseite raus). (3) `check_live.py` um drei Prüfungen für
  den Domain-Umzug erweitert: www→Apex-Weiterleitung (301/308), TLS-Zertifikat, Sitemap-Hosts =
  echte Domain (kein pages.dev); greifen nur gegen die echte Domain. Lauf gegen pages.dev weiter
  grün (Sitemap 2806).

- 2026-11-05 Startseiten-Überschrift festgelegt: Fassung B. Augenbraue „Schlüsseldienste in
  Deutschland" (CSS `.eyebrow`, `--action`) über H1 „Damit die Rechnung keine Überraschung
  wird." (allein „keine Überraschung" in Bernstein); Unterzeile „… seinen Preis für Türöffnung
  und Anfahrt vorher nennt …". A/C entfallen. Augenbraue in `design.eyebrows` festgehalten
  (konkret, einzige der Site), global.css-Kommentar + [[page-sections]] (Begründung: Startseite
  ist kein Notfall-Einstieg, Publikum = Marke + Verkauf) aktualisiert. Textgate bestanden,
  ausgeliefert `6c99409f`. Seitenkopf-Bilder `berichte/screenshots/startseite-kopf-{1440,390}.png`.
  Offen (nicht vorbereitet): Domain (Daniels DNS, dann check_live), Festpreis-Garantie eigener
  Betriebe (Daniels Preise, dann geprueft/geprueft_jahr + Preisspalten).

- 2026-11-05 Voraussetzung 2 der Festpreis-Garantie: zwei im `output/`-Build verbliebene
  Alt-Fassungen (öffentliche Seite + Antragsformular) auf den Wiki-Wortlaut korrigiert; Ursache war
  Template-vs-Build-Drift (2026-11-04-Edit traf Wiki + `templates/`, nicht den `output/`-Baum).
  Maschinenprüfung vorgeschlagen (Stale-/Required-Phrase-Wächter übers ganze Repo, Single-Source der
  Listen in site.json, Template↔Build-Parität) — nicht gebaut. Bericht
  `berichte/2026-11-05-voraussetzung2-fix-material-preis.md`.
- 2026-11-05 Festpreis-Garantie um das Material präzisiert: Dienstleistung (drei Preise) vs. Material
  bei abgeschlossener Tür (neue Spalten `garantie_zylinder`, `garantie_zylinder_5mm`, Standardzylinder
  + Aufschlag je 5 mm; Variante A, zwei feste Spalten) vs. defekte Tür (Ab-Preis, vor Arbeitsbeginn
  beziffert, keine Spalte). Preissemantik in **`konventionen.md` Z. 128–155** geändert (alter Wortlaut
  im Bericht zitiert): „drei Standardpreise" → Dienstleistung + Material. Serviceversprechen auf fünf
  Punkte, Preisblock der Eintragsseite in zwei beschriftete Gruppen + Fußnote (Karte/Nachweis
  unverändert). Alle drei Antragsformulare, `load.mjs`, die Pipeline-Skripte und ~20 „drei Preise"-
  Stellen im Wiki angeglichen; Log-Historie unangetastet. Textgate: neue Preistexte sauber (drei
  vorbestehende Treffer der Rechtsseite unberührt). Ausgeliefert `cb47edd7`. Screenshot
  `berichte/screenshots/preisblock-material-5zahlen.png`.

- 2026-11-05 Template-vs-Build gemessen: 25 Dateien auseinander (`templates/astro/src` vs.
  `output/.../site/src`, ohne data/), **alle Build-voraus, null Template-voraus**. Befund als
  [[template-build-drift]] festgeschrieben (zwei Sorten: allgemeine Verbesserungen → ins Template
  beim nächsten Verzeichnis; projekteigener Inhalt bleibt verschieden). Für dieses Verzeichnis ist
  der Build die Wahrheit. **Sperre gebaut:** `scripts/init_site.py` legt `output/<slug>/site/` aus
  dem Template an und bricht ab, wenn der Ordner existiert (nur `--force`, legt vorher ein Backup
  an); Gate 5 in CLAUDE.md darauf verdrahtet (kein Hand-`cp`). Rückport, Paritätsprüfung und
  geteilter Code bewusst **nicht** gebaut — nach dem Start.

- 2026-11-05 **Domain live (Apex).** Apex-CNAME `die-besten-schluesseldienste.de` →
  `schluesseldienste-deutschland.pages.dev` (proxied) per DNS:Edit-Token angelegt; Domain springt
  auf aktiv, HTTP 200, TLS gültig bis 01.02.2027. `check_live.py --expect-urls 2806` **bestanden
  bis auf die www-Weiterleitung** (2806 Adressen, alle auf die Hauptdomain, pages.dev noindex).
  **www nicht gebaut:** Token hat kein Rules-Recht (Redirect-Regel), ein www-Eintrag ohne Regel
  gäbe 404 — www bleibt NXDOMAIN. Daniel: Token um *Zone → Dynamic Redirect* erweitern oder
  Dashboard-Vorlage. **Ratgeber (5 Seiten) geprüft:** sprachlich gut, aber viele konkrete
  Preis-/Rechtszahlen stehen **nicht** im `05-fact-sheet.md` (unbelegt); kein Lizenz-/Firmenname;
  Änderungen vorgelegt, nicht ausgeführt. **Mobil 390 px:** Ratgeber-Quellen-URLs + Startseiten-Band
  laufen horizontal über, Premium-Kartenrand asymmetrisch, Tippflächen klein — gemeldet, nichts
  geändert. `.gitignore` um `site.backup-*` ergänzt. Bericht
  `berichte/2026-11-05-domain-live-ratgeber-pruefung-mobil.md`.
- **2026-11-05** — Ratgeber-Zahlen bereinigt: jede unbelegte Geldzahl, jedes Aktenzeichen und
  die Innungs-/Verbandswerte raus, nur VZ (~100/~180 €) und Warentest (65–415 €) bleiben;
  der Widerspruch „167,60–209,50" vs „167,60/177,00" als erfundene, nach `konventionen`
  unzulässige Innungs-Preisliste aufgeklärt und gestrichen. **Zahlenprüfung** gebaut
  (`lint_copy.py --facts`, Gate `zahlen_im_faktenblatt`): Euro/Prozent/Jahr/Aktenzeichen einer
  Ratgeberseite müssen im `05-fact-sheet.md` stehen, Normen/mm/112/110/KfW ausgenommen; alle 5
  Seiten bestehen. **Mobil 390 px** vier Befunde behoben (Tippflächen ≥44 px, Ratgeber-URL-Umbruch,
  Startseiten-Band, Premium-Kartenrand), kein Überlauf mehr, gebaut aber nicht ausgeliefert.
  www weiter blockiert (Token ohne Dynamic-Redirect-Recht). Bericht
  `berichte/2026-11-05-ratgeber-zahlen-mobil-fixes.md`.
- **2026-11-05** — Stripe-Vorbereitung. **/danke/** gebaut (noindex, nicht in Sitemap, nicht im
  Fuß; `/danke/` zu `noindexPaths` in `load.mjs`), bereit als Weiterleitungsziel. **Brutto-Preise:**
  `tiers.vatNote` „inkl. 19 % USt." in `site.json` als eine Quelle, gedämpfte Unterzeile auf
  /premium/ (3 Stufen) und im Premium-Band (freie Karte + Fußzeile). Zwei Netto-Sätze auf Brutto
  gedreht (/premium/ „Preise und Vertragspartner", AGB B3: „Alle Preise sind Bruttopreise …19 %"),
  B2B-Verkaufsbeschränkung in AGB Teil B ausdrücklich. **Eintragsseiten: kein Preis** (Entscheidung,
  Begründung in `monetization-slots.md`). Gebaut, ausgeliefert, live bei 1440/390 px geprüft.
  Stripe-Links kommen später von Daniel, nicht vorbereitet. Bericht
  `berichte/2026-11-05-stripe-vorbereitung-danke-brutto.md`.
- **2026-11-06** **Festpreis-Garantie: Grundpreis + Zuschläge statt zwei Pauschalpreisen.**
  `garantie_tag` = Grundpreis werktags (Bedeutung bleibt), `garantie_nacht` **stillgelegt**
  (nicht umbenannt; Migrations-Riegel in beiden `load.mjs` bricht bei gefüllter Zelle ab), zwei
  neue sprechende Spalten `garantie_zuschlag_abend` und `garantie_zuschlag_nacht`. Zeitfenster
  lückenlos: Grundpreis Mo–Fr 7–20, Zuschlag abend Mo–Fr 20–24 + Sa/So/Feiertag 7–24, Zuschlag
  nacht täglich 0–7 — höchstens ein Zuschlag, nicht addiert. Preisblock jetzt drei Gruppen
  (Dienstleistung · Zuschläge mit Zeile „Zuschläge werden nicht addiert" · Material). Stadtkarte
  und Nachweis unverändert („Türöffnung ab `<garantie_tag>` €"). Angeglichen: beide `load.mjs`,
  beide `Garantie.astro`, `global.css`, `listings.csv` (migriert), beide Antragsformulare,
  `claim.ts`, `clean_listings.py`/`add_own_listings.py`/`merge_enriched.py`, `konventionen.md`,
  `siegel-programm.md` und die übrigen Wiki-/Doku-Seiten. Gebaut (4629 Seiten, Riegel grün),
  ausgeliefert, Preisblock bei 390/1440 px mit geflaggtem Fremdeintrag geprüft (danach
  zurückgesetzt), `check_live.py` bestanden außer bekannter www-Umleitung. Noch kein Preis
  eingetragen. Stripe-Links ohne Zuordnung, nicht vorbereitet. Bericht
  `berichte/2026-11-06-garantie-grundpreis-zuschlaege.md`.
- **2026-11-06** **Stripe-Links eingetragen, erste Festpreis-Garantie (Mannheim).** Die drei
  Zahlungslinks in `site.json` zugeordnet (premium 97 € → …1VK02, bestOf 250 € → …1VK00,
  city 29 € → …1VK01); auf `/premium/` Preis für Preis geprüft, kein vertauschter Link. Die
  `/danke/`-Weiterleitung setzt Daniel je Link in Stripe selbst (Payment Link → After payment →
  Redirect → `/danke/`). **Garantie** für Merz Sicherheit (5,0/355) und AES Schlüsseldienst
  Mannheim (keine Bewertungen, Voraussetzung 4: übrige entscheiden): `geprueft=true`,
  `geprueft_jahr=2026`, `garantie_tag=89`, Zuschläge +30/+40, Anfahrt 0, Zylinder 39/+3. Beide
  Eintragsseiten mit vollem Preisblock, beide Stadtkarten mit „Türöffnung ab 89 €". Nebenbefund
  behoben: `FeaturedBand` zeigte keine Garantie-Zeile (Merz erster Betrieb mit Premium-Platz +
  Garantie) → `<Garantie mode="card">` eingefügt; dabei Template-Drift des `FeaturedBand`
  (fehlende `vatNote`/`Star` aus Aufgabe B) auf die Build-Fassung geglättet. Mannheimer
  Reihenfolge belegt die Regel: Merz oben allein über den bezahlten Platz, AES (owned +
  geprueft, score 0) ganz unten (#18). Gebaut, ausgeliefert, live geprüft außer www-Umleitung.
  Bericht `berichte/2026-11-06-stripe-links-und-erste-garantie-mannheim.md`.
- **2026-11-06** **Festpreis-Garantie für 16 weitere eigene Betriebe** (Heidelberg, Hockenheim je
  2; Ludwigshafen, Schwetzingen, Worms, Weinheim, Speyer, Wiesloch, Waghäusel, Frankenthal,
  Bensheim, Sinsheim, Neustadt, Landau). Überall `geprueft=true`, 2026, Zuschläge +30/+40,
  Anfahrt 0, Zylinder 39/+3; Grundpreis gestaffelt: 89 € (6), 99 € (7), 119 € (3). Zuordnung
  über Name **und** Ort (zwei Orte mit je zwei eigenen Betrieben), jede Zeile eindeutig. Geprüfte
  Betriebe gesamt jetzt 18. **Nicht eingetragen** (Voraussetzung 2, keine Telefonnummer): Ried
  Schlüsseldienst Viernheim, Türklar Schlüsseldienst Leimen, Lampertheimer Schlüsseldienst. Vor
  Auslieferung alle 16 Grundpreise im Build gegen die Vorgabe geprüft (0 Fehler, 119-€-Orte
  stimmen), nach Auslieferung je Stadt live die „Türöffnung ab … €"-Zeile mit richtigem Betrag,
  Preisblock-Stichprobe Sinsheim (119 €). `check_live.py` grün außer www-Umleitung. Bericht
  `berichte/2026-11-06-garantie-16-eigene-betriebe.md`.
- **2026-11-06** **www-Weiterleitung eingerichtet** (301, Pfad und Query erhalten). Token hat jetzt
  „Dynamic URL Redirect · Edit". Über die Cloudflare-API: www hatte keinen DNS-Eintrag → proxied
  CNAME `www` → `schluesseldienste-deutschland.pages.dev` angelegt; Redirect-Regel in der Phase
  `http_request_dynamic_redirect` (Ausdruck `http.host eq "www.…"`, 301, Ziel
  `concat("https://die-besten-schluesseldienste.de", http.request.uri.path)`,
  `preserve_query_string: true`). Live mit `curl -I` geprüft: nackte www-Startseite, `/mannheim/`,
  tiefe Stadtseite und Adresse mit Abfrageparameter — je 301 mit erhaltenem Pfad/Query.
  `check_live.py`: alle Prüfungen bestanden, www-Zeile grün. (Lokaler Resolver hielt noch 30 min
  negativen Cache; Prüfung über die echten Cloudflare-Anycast-IPs geführt, öffentliches DNS löst
  www bereits auf — reine Propagationsfrage, kein Konfigurationsmangel.) Konfiguration liegt in
  Cloudflare, keine Repo-Code-Änderung. Bericht `berichte/2026-11-06-www-weiterleitung.md`.
- **2026-11-06** **Gate 6 begonnen — Ist-Stand und `06-launch.md`** (noch nichts an der Sitemap
  geändert). Build 4646 Seiten, Sitemap 2806 (Startseite 1, Vertrauensseiten 2, Bundesländer 16,
  Stadtseiten 577 von 787, Leistungsseiten 7, Ratgeber 6, Eintragsseiten 2197 von 3799); noindex
  1840 (1602 dünne Einträge, 210 Einzeleintrag-Stadtseiten, 18 `/auszeichnung/`, ~11
  Formular-/Pflichtseiten). `featuredPreview` im ausgelieferten Build nachweislich **false** (0
  Vorschau-Karten, 804 „Dieser Platz ist frei"); 404.html und _headers (pages.dev-noindex)
  vorhanden. **Befund:** 17 der 18 Garantie-Betriebe stehen auf noindex (thin & !claimed &
  !optimized in `load.mjs:550`); nur Merz Sicherheit Mannheim in der Sitemap. Plan schreibt die
  `geprueft`-Ausnahme (`&& !l.geprueft`) als den Start sperrende Vorbedingung fest (Sitemap dann
  2806 → 2823), noch nicht umgesetzt. Indexierungsplan ohne Search Console/Analytics (Sitemap via
  robots.txt, IndexNow/Crawler Hints, Cloudflare-Auswertung), geordnete Adressliste (18
  Garantie-Seiten vorgezogen), vier Erweiterungsstufen, 30-Tage-Prüfung Starttag+30. Bericht
  `berichte/2026-11-06-gate6-schlanker-start.md`.
- **2026-11-06** **Garantie-Ausnahme mit Inhaltsschranke umgesetzt + Start-Checks.** Inhaltsprüfung
  der 18 Garantie-Seiten: 9 praktisch leer (0 Wörter, 0 Merkmale — AES Mannheim, I-S-E Hockenheim,
  Mein Weinheim, Merz Ludwigshafen/Speyer/Worms, Rheinpfalz Frankenthal, Riegelklar Schwetzingen,
  Sperber Heidelberg), 9 mit Inhalt (120–134 Wörter). `load.mjs` (Build + Template):
  `thin && !claimed && !optimized && !(geprueft && description)` — eine geprüfte Seite entgeht der
  Sperre nur mit Beschreibung. Sitemap 2806 → **2814** (+8; Merz Sicherheit war schon drin); 9
  Garantie-Seiten indexiert, 9 leere bleiben noindex. Live bestätigt (robots-Meta + Sitemap),
  `check_live.py` mit 2814 alle bestanden. `launchDate`/`datePublished` auf Staffel-Starttag
  **2026-11-09** gesetzt (30-Tage-Prüfung 2026-12-09). Einwilligungs-Check mit leerem Browserprofil:
  Startseite, Stadtseite, Eintragsseite laden ohne Klick **keine** externe/Google-Anfrage; Karte
  erst nach Klick (`maps.googleapis.com`), Schriften selbst gehostet. Startsperren in `06-launch.md`
  abgehakt. Bericht `berichte/2026-11-06-garantie-ausnahme-und-start-checks.md`.
- **2026-11-06** Die **neun leeren Garantie-Seiten** über den Gate-3-Weg angereichert (sie kamen
  über `eigene-betriebe.csv` nach, nie durch Gate 3). Belege allein aus den eigenen Websites
  (kein Export-Text): `fetch_sites`, `build_evidence`, `make_batches` (1 Stapel, 9 Einträge,
  ~14.800 Token), inline beantwortet (kein Extra-API-Aufwand statt ~36 Cent über Sonnet).
  Dieselben Gate-3-Regeln ohne Ausnahme, **kein werblicher Ton** für die eigenen Betriebe; alle
  neun Satzanfänge 0-mal bei den bestehenden 2.197. `merge_enriched.py`: nach einer Nachbesserung
  (Wortspanne, „am Telefon"/„nach eigener Darstellung" raus, Sperber-Anfahrt mit Trace,
  Ludwigshafen-Gewerbe auf „keine Angabe") **9/9 bestanden**. Felder in Site-CSV und
  `03-listings-enriched.csv` übertragen, Garantie-Spalten unberührt, neu gebaut und ausgeliefert.
  **Sitemap 2814 → 2823** (genau die neun), `check_live.py` mit 2823 grün, jede Seite live
  `index, follow`. Alle 18 Garantie-Betriebe tragen jetzt Inhalt. Bericht
  `berichte/2026-11-06-garantie9-anreicherung.md`.
- **2026-11-06** **Ähnlichkeitsprüfung der 18 Garantie-Beschreibungen gegeneinander** (die
  Zusammenführung hielt die neun neuen nur gegen die 2.197, nicht untereinander). Methode von
  `check_city_copy.py`: Sätze ab neun Wörtern, Name/Stadt entfernt, Jaccard der Wortmengen,
  Schwelle 0,75. **Genau ein Muster über der Schwelle**: der Schlusssatz „ein Monteur ist … in
  etwa einer halben Stunde vor Ort" (Frankenthal, Ludwigshafen, Worms wörtlich, Speyer als
  Variante) – die einzigen Paare ≥0,75, nächsthöchstes 0,67. Nur diese vier neu geschrieben, je
  mit einer Anfahrts-Tatsache aus dem eigenen Paket; dabei auch „Anfahrtskosten … nach Ort
  gestaffelt" (3×) auf 1× gesenkt. Generische Fachausdrücke (24h, Zylinder ziehen) unverändert,
  keine über 0,75. Nachkontrolle: **kein Paar mehr ≥0,75** (Max 0,67), `merge_enriched.py` 9/9.
  Vier Beschreibungen in beide CSVs übertragen (Merkmale/Garantie unberührt), neu gebaut und
  ausgeliefert, Sitemap unverändert 2823, `check_live` grün, die vier live mit neuem Text.
  Bericht `berichte/2026-11-06-garantie18-aehnlichkeitspruefung.md`.
- **2026-11-06** **Starttag der Staffel auf heute gesetzt.** `site.json` `launchDate`
  2026-11-09 → **2026-11-06** (vom Schema als `datePublished` genutzt). Neu gebaut (4647 Seiten),
  ausgeliefert; `datePublished` im gebauten **und** im Live-Schema = 2026-11-06. `check_live.py`
  mit 2823 alle bestanden. `06-launch.md` angeglichen: Starttag 2026-11-06, erste 30-Tage-Prüfung
  **2026-12-06**, Punkt „Staffel auslösen" als erledigt markiert (offen beim Betreiber nur noch
  der IndexNow-Ping). Bericht `berichte/2026-11-06-staffelstart-heute.md`.
- **2026-11-06** **Benachrichtigung bei Formulareingang gebaut.** `functions/api/claim.ts` schrieb
  bisher nur in KV; Pages kann kein `send_email`. Weg: schlanker Worker `notify-worker/` mit
  `send_email`-Binding, den die Function per Service-Binding `MAILER` aufruft — **kein
  Drittanbieter, kein API-Schlüssel** (deckt sich mit Datenschutz Ziffer 5, „ohne weiteren
  Dienstleister"). KV-Schreiben bleibt zuerst, Versand über `waitUntil(env.MAILER.fetch(...))` im
  Hintergrund, Function antwortet immer 303 → `?gesendet=1`. Absender Verzeichnis-Domain, Empfänger
  Daniels gewöhnliche Adresse als Pages-**Secret** `NOTIFY_TO` (nie im Repo, überdauert Deploys).
  Worker ausgeliefert (kein öffentliches Ziel), `MAILER`-Binding an der Produktion per API
  bestätigt. **Live geprüft:** echte Absendung an `/api/claim` → 303, `?gesendet=1`, KV-Eintrag
  `beansprucht:2026-11-06T11-00-52:s2c8` (gelesen, dann gelöscht). **Offen beim Betreiber** (Konto,
  nicht von mir ausführbar): Email Routing aktivieren, gewöhnliche Adresse als Destination
  verifizieren, `NOTIFY_TO`-Secret setzen; „Mail angekommen" danach. Bericht
  `berichte/2026-11-06-formular-benachrichtigung.md`.
- **2026-11-06** **Live-Mailtest beider Formularpfade bestanden.** Daniel hat Email Routing
  aktiviert, seine Adresse als Destination verifiziert, `NOTIFY_TO` als Pages-Secret gesetzt.
  Worker (mit Erfolgs-/Fehler-Logzeile, ohne Empfängeradresse) und Pages neu ausgeliefert (Secret
  greift erst mit Deploy). Je eine echte Absendung an `/api/claim` mit mitlaufendem
  `wrangler tail`. **Beanspruchung:** 303, `?gesendet=1`, KV `beansprucht:…12-15-31:go1t`, Tail
  `EMAIL.send ok` / Status 200. **Garantie-Antrag:** 303, `/festpreis-garantie/antrag/?gesendet=1`,
  KV `garantie:…12-15-31:tasj`, Tail `EMAIL.send ok` / Status 200. Genau zwei Tail-Ereignisse, beide
  ohne Exception — Email Routing hat beide Nachrichten zur Zustellung angenommen (Nachweis aus den
  Worker-Logs, nicht vermutet). Beide Testeinträge aus KV gelöscht. Bericht
  `berichte/2026-11-06-mailtest-live.md`.
- **2026-11-06** **Herausgeber aus dem Seitentext genommen, bis auf die Pflichtstellen.** „DOM
  Holding GmbH" und „Daniel Merz" aus Fuß (Fließtext + „Herausgegeben von"-Zeile, Behörde-Satz
  bleibt), Ratgeber-Byline (→ Marke), Über-uns-Fließtext (Daniel raus, Firma bleibt) und den zwei
  Art.-13-Hinweisen („(Daniel Merz)" raus, Firma bleibt) entfernt. Zusätzlich Kontakt- und
  Danke-Seite (Firmenname raus); AGB bleibt (Rechtsseite). Impressum, Datenschutz sowie
  Organization- und Person-Schema unverändert — Daniel Merz nur noch als Geschäftsführer im
  Person-Schema. JSON-LD geprüft (0 kaputte Blöcke, publisher/herausgeber/Person lösen auf),
  gebaut, ausgeliefert, check_live.py mit 2823 bestanden, live gegengeprüft. Bericht
  `berichte/2026-11-06-herausgeber-aus-seitentext.md`.
- **2026-11-10** **scripts/verkauf.py — ein Befehl für verkaufte Plätze.** Setzt die Spalte je
  Stufe (premium→`premium=true`, stadt→`featured=city`, top→`best_of_rank=1–3`, aus dem
  Datenlayer, nie die Garantie-Spalten), hält Verkauf/Ende im Hauptbuch
  `output/<slug>/verkauf-hauptbuch.csv` fest, baut, liefert aus, prüft mit check_live.py.
  `--liste` zeigt den Ist-Zustand mit „seit". Zwei Prüfungen brechen ab: Stadt-Premium je Stadt
  nur einmal; höchstens ein eigener Betrieb je Stadt auf bezahltem Platz ([[footprint-rules]]).
  Slug auf keine/mehrere Zeilen → Abbruch mit Treffern, nie geraten. Probelauf (--liste,
  Abbrüche, --entfernen auf Testwert mit Scratch-Hauptbuch, danach CSV zurückgesetzt) ohne
  Live-Änderung. Aufruf in CLAUDE.md eingetragen. Bericht
  `berichte/2026-11-10-verkauf-skript.md`.
- **2026-11-10** **Stadt-Premium: drei Plätze je Stadt, Reihenfolge nach Buchung.** `featured=city`
  bis zu dreimal je Stadt; neue CSV-Spalte `featured_seit` (Buchungsdatum), `load.mjs`
  (`orderFeaturedBand`) ordnet das Band danach (früheste oben, fehlendes Datum wird gemeldet),
  `FeaturedBand.astro` zeigt je freiem Platz eine Frei-Karte. `scripts/verkauf.py`: Sperre erst ab
  dem vierten Stadt-Platz (nennt die drei Halter), setzt/leert `featured_seit`, Footprint streng
  (zweiter eigener Betrieb bricht ab, [[footprint-rules]] geschärft), meldet fehlende Daten, laute
  „NICHT AUSGELIEFERT"-Meldung bei `--kein-deploy`/`--kein-bauen`. Merz Mannheim im Hauptbuch auf
  2026-11-06 datiert. `/premium/` umgeschrieben (bis zu drei, nach Buchung; Textgate bestanden).
  Live geprüft: Mannheim Merz oben + 2 frei, Leipzig 3 frei, check_live 2823 bestanden. Bericht
  `berichte/2026-11-10-stadt-premium-drei-plaetze.md`.
- **2026-11-10** **Premium-Band: eine Frei-Karte je Stadt, und Rückport ins Template.** (1) Hinter
  den verkauften Plätzen steht wieder höchstens **eine** „Dieser Platz ist frei"-Karte, nicht eine
  je offenem Platz (`FeaturedBand.astro`) — sonst würden 787 Stadtseiten zu Anzeigenseiten. Live
  geprüft: Mannheim Merz + 1 Frei, Leipzig 1 Frei, lokal drei verkauft → 0 Frei; check_live 2823
  bestanden, ausgeliefert. (2) Rückport nach [[template-build-drift]]: `FeaturedBand.astro`
  (Textzeile) und `premium.astro` (ganz, generisch) → Template == Build; `load.mjs` hunkweise
  (`orderFeaturedBand`, `featuredSince`). `featured_seit` liest das Template tolerant.
  template-build-drift.md fortgeschrieben (Abschnitt + Sorte-A-Zeile, 2026-11-10). Bericht
  `berichte/2026-11-10-premium-band-eine-freikarte-und-template-rueckport.md`.
- **2026-11-10** **Rückport ins Template: sanitizeGlyphs und normalizeHours.** Die zwei
  Fehlerbehebungen hunkweise nach `templates/astro/src/lib/load.mjs` ([[template-build-drift]]):
  `sanitizeGlyphs`+`GLYPH_OK` (auf name/address/street/description) und die
  Öffnungszeiten-Behandlung in `normalizeHours` (DataForSEO-Array → Text, leerer Tag →
  „Geschlossen"). `featured=state`-Band **bewusst draußen** — Entscheidung dieses Verzeichnisses,
  keine Korrektur; ebenso unangetastet BOM-Regex und `/danke/`-noindex, offen bleibt
  fonts.css-latin-ext. Verbleibender Diff = nur die drei ausgelassenen Hunks; node --check grün;
  normalizeHours funktional getestet. template-build-drift.md fortgeschrieben (zwei als ✓
  zurückportiert, featured=state als bewusst nicht portiert mit Grund). Build unverändert, kein
  Deploy. Bericht `berichte/2026-11-10-template-rueckport-glyph-oeffnungszeiten.md`.
- **2026-11-10** **fonts.css im Template auf Build-Stand (latin-ext).** Die vier
  latin-ext-Importe (@fontsource/roboto + roboto-slab) nach `templates/astro/src/styles/fonts.css`
  zurückportiert; `fonts.css` ist Template == Build. Damit ist das Glyph-Thema vollständig
  zurückportiert. template-build-drift.md: Sorte-A-Zeile „Glyph-Bereinigung + latin-ext" als ✓
  vollständig markiert, Prosa ergänzt.
- **2026-11-12** **Design-Pilot 1 (Branch `design/pilot1`, nicht freigegeben).** Sichtbarer
  Gestaltungs-Pilot für Startseite und Mannheimer Stadtseite, Desktop und mobil, auf den bestehenden
  Marken (Farben/Schriften unverändert) plus vier aus den PNG-Referenzen abgeleitete Marken
  (`--card-radius`, `--card-shadow`, `--space-section`, `buttonRadius`=Pille). Zweispaltiger Hero mit
  Übersichtskarte aus echten Daten; zweigeteilter Stadt-Ergebnisbereich mit Orientierungsspalte und
  Zeilenkarten; Suche als Pille mit Lupe und sichtbarer Beschriftung; Fokusring; zugängliches mobiles
  Menü (Checkbox). Vergleich gegen den Ausgangsstand: 0 Abweichungen bei Titel/Description/Canonical/
  robots/H1/JSON-LD über alle 4647 Seiten, Linkziele erhalten, Sitemap 2823; kein Überlauf 320–1440;
  Textgate bestanden. Kein Deploy, kein Merge nach main, kein Rückport. Bericht
  `berichte/2026-11-12-design-pilot1.md`, Rückgabe `design-pilot1/rueckgabe-henry.md`.
- **2026-11-12** **Teil A (main, live):** Stadtseiten-Liste richtig sortiert und vollständig.
  `sortListings` setzt jetzt die volle Konventions-Reihenfolge um (bezahlt → Festpreis-Garantie
  `geprueft` → [Ortsbezug, nicht umgesetzt: keine Vorwahl↔PLZ-Referenz] → Rest); Git-Verlauf zeigt,
  die Gruppen 2/3 waren nie im Code. Band-Einträge stehen zusätzlich in der Liste und Sprungliste
  (A2), Sprunganker nur auf der Listenkarte (keine doppelten id), `maxCardsPerCity` zählt sie mit.
  Bundesland-Seiten (nur Städte-Liste) und Startseite (nationales Band leer) unverändert. Mannheim
  live: Merz, AES, Key Walter. Gebaut, mit wrangler ausgeliefert, `check_live.py` 2823 grün.
  Rückport ins Template, 04-plan (Entscheidung A2). Bericht
  `berichte/2026-11-12-stadtseiten-sortierung-und-band.md`.
- **2026-11-12** **Design-Pilot 1 freigegeben (Teil B, main, live).** `main` (Teil A) in
  `design/pilot1` geholt (Stadtseite auto-gemergt: A2 + Pilot-Layout beide; `04-plan.md` doppelte
  Überschrift von Hand zusammengeführt). Screenshot-Prüfung von acht Seitentypen (Desktop 1440 +
  mobil 390): keine Pilot-Brüche, kein Überlauf 320–1440, Menü klappt überall. Ein vorbestehender
  Befund (nicht Pilot): `public/search.js` zeichnet die Sterne der Suchergebnisse als Textzeichen
  `★`/`☆` (Tofu, auf `main` zeichengleich) — Merge nicht blockiert, als eigener Fix offen.
  `design/pilot1` → `main` (Fast-Forward), gebaut, mit wrangler ausgeliefert, `check_live.py` 2823
  grün; live geprüft (Startseite, Mannheim = Merz/AES/Key Walter, Merz-Eintrag ohne Fremd-Host vor
  Karten-Klick, beide Formulare, Suche 1 Treffer). Gestaltung hunkweise ins Template zurückportiert
  (pilot-eigene Hunks Fork `11f8445`→`2c1e118`; aufgeschobene Vor-Pilot-Drift außen vor); dabei den
  vorbestehenden, nicht mehr baubaren Template-Zustand behoben (`FeaturedBand` brauchte das nie
  mitportierte `Star.astro` — jetzt mit dabei). `template-build-drift.md`-Eintrag „Design-Pilot 1"
  auf freigegeben/portiert gesetzt. Worktree `blueprint-pilot1` entfernt, Branch steht. Berichte
  `berichte/2026-11-12-design-pilot1-freigabe.md`.
- **2026-11-12** **Sortierung offengelegt, Premium aus Stufe 0, /suche/-Sterne (main, live).**
  (1) Die neue Reihenfolge (bezahlte Plätze → Festpreis-Garantie → Rest) wird jetzt genannt:
  sichtbare Zeile unter „Die besten …" auf der Stadtseite (Textgate ohne --erlaube-rechtswoerter
  bestanden), Ersatz-Vorspann berichtigt, Absatz auf /festpreis-garantie/, lede auf /premium/
  berichtigt. Weitere Fundstellen genannt, nicht geändert (Bundesland-lede, FeaturedBand,
  Stadtseiten-Meta-Description); Über uns, Startseiten-Liste, Leistungsseiten, FAQ, Ratgeber geprüft
  und korrekt. (2) `l.premium` aus `sortListings` Stufe 0 entfernt (Stufe 0 = Stadt-Premium +
  Top-Platzierung); Build und Template. Mannheim unverändert (Merz hält Stadt-Premium über
  `featured='city'`), kein reiner Premium-Eintrag in der CSV. (3) `public/search.js` zeichnet die
  Sterne jetzt als Inline-SVG wie Star.astro (beide Render-Pfade), Build und Template; live geprüft
  (SVG-Sterne, kein Tofu). Gebaut, ausgeliefert, check_live.py 2823 grün. Bericht
  `berichte/2026-11-12-sortierung-offenlegen.md`.
- **2026-11-12** **Offenlegung abgeschlossen: drei Reststellen + Template-Nachtrag (main, live, cfbc517b).**
  Die drei genannten Stellen berichtigt, überall die Reihenfolge der Sortierzeile (bezahlte Plätze →
  Festpreis-Garantie → Rest nach Bewertung): Bundesland-lede, FeaturedBand-Frei-Karte und die
  Stadtseiten-Meta-Description. Meta-Description Mannheim 265 → 148 Zeichen (unter Googles ~160;
  on-page-rules gibt keine Description-Länge vor, nur Titel ≤ 60); der bestbewertete Betrieb entfällt,
  um unter 160 zu bleiben. Textgate an den gebauten dist-Seiten: Stadt (Mannheim) und Bundesland (BW)
  BESTANDEN ohne --erlaube-rechtswoerter; /premium/ BESTANDEN mit Flag; /festpreis-garantie/
  DURCHGEFALLEN nur an vorbestehenden Punkten (Build-Datei == HEAD, mein Absatz fügt 0 Gedankenstriche
  hinzu). Template-Nachtrag: alle Copy-Änderungen der vorigen Runde fehlten im Template (Sortierzeile,
  Ersatz-Vorspann, Meta, Festpreis-Absatz, /premium/-Sätze) und wurden mit den drei Stellen
  nachgetragen; Template baut grün, Build und Template gleicher Stand. check_live.py 2823 grün,
  Live-Stichprobe bestätigt. Bericht berichte/2026-11-12-offenlegung-abschluss.md.
- **2026-11-12** **Neue Stadtseiten-Meta, /festpreis-garantie/ durchs Textgate, Wiki-Zeile (main, live, 5eaf0d86).**
  (1) Stadtseiten-Meta neu gefasst: die Reihenfolge-Formel raus aus dem Suchtreffer, stattdessen Zahl +
  Stadt (ohne Bundesland, ohne Spitzenbetrieb) plus „Wer nennt vorab seinen Preis für die Türöffnung, wer
  nicht?". Gilt auf jeder Stadtseite. Über alle 787 gemessen: kürzeste 133 (Hof), längste 156 (Neustadt
  a.d.W.), 0 über 160. Textgate Mannheim ohne --erlaube-rechtswoerter BESTANDEN. Frageform statt Aussage,
  weil die Aussageform bei den längsten Namen die 160 riss. Build und Template. (2) /festpreis-garantie/
  durchs Textgate (mit Flag): 11 Gedankenstriche durch Satzbau ersetzt (5 Zeitbereiche 7–20/0–7 → „bis",
  6 frei stehende → Komma/Satzteilung); Branchenwort ins H1 (der Linter prüft den ersten Block = H1) und
  in den ersten Absatz; Zitat „ab 49 Euro" (verbotene Lockangebot-Floskel, forbidden_words.txt:122)
  sinnerhaltend zu „niedriger Lockpreis am Telefon" umformuliert. Tatsachen unverändert. Build und
  Template, beide BESTANDEN. (3) wiki/seo/on-page-rules.md:85 (nicht framework/) auf die Reihenfolge
  gebracht: Kartenabschneidung „bezahlter Platz, dann Festpreis-Garantie, dann Bewertung". check_live.py
  2823 grün, Live-Stichprobe bestätigt. Bericht berichte/2026-11-12-meta-und-festpreis-textgate.md.
- **2026-11-12** **Widerspruch zur Platzierung auf /festpreis-garantie/ aufgelöst (main, live, 68d052dc).**
  Der Abschnitt über bezahlte Sichtbarkeit sagte „wer eine Garantie hat, bekommt dadurch keinen besseren
  Platz", der Reihenfolge-Absatz sagt das Gegenteil. Neu an beiden Stellen (festpreis und premium): Wer
  zahlt, bekommt keine Garantie; wer die Garantie hat, bekommt keinen der bezahlten Plätze; die Garantie
  hebt einen Betrieb vor die ohne Garantie, aber nie über einen bezahlten Platz, und ist nicht käuflich.
  Site-weite Suche: zwei echte Treffer (festpreis, premium.astro:52) berichtigt; agb.astro:37 nur
  gemeldet, nicht geändert (nur „nicht kaufbar", kein Widerspruch); antrag:190, ueber-uns:47, site.json-FAQ
  geprüft und korrekt. Build und Template; Textgate beider Seiten mit Flag BESTANDEN; check_live.py 2823
  grün. Bericht berichte/2026-11-12-widerspruch-platzierung.md.
- **2026-11-12** **Zwei Mannheimer Einträge entfernt (Betreiberentscheidung, main, live, 9f0ec5a5).**
  Ausschluss nach [[conduct-exclusions]] mit dem Code verhalten_betreiber in 04-exclusions.csv (beide
  Slugs trafen genau eine Zeile), danach die zwei Zeilen CSV-sicher aus listings.csv entfernt (Garantie-
  und Verkaufsdaten intakt). Fundstellen: nur der Mannheim-Stadttext in city-copy.json nannte die beiden
  (Intro + zwei FAQ); alles andere (Eintragsseiten, Kartenliste, Suchindex, Sitemap, Kennzahlen) erzeugt
  sich aus listings.csv neu. Ein gleichnamiger, eigener Betrieb in Essen (tuerengel-schluesseldienst-24-7-
  essen) bleibt samt Essen-Stadttext unberührt. Mannheim-Stadttext auf dem vorgesehenen Weg neu (frisches
  17er-Paket, check_city_copy --only bestanden, --write, Textgate Mannheim BESTANDEN); nur Mannheim
  geändert, 786 Städte identisch. Neu gebaut: Mannheim 17 Einträge (2 geprüft, 4,8 aus 1.593), Spitze
  Merz/AES/Key Walter, beide Eintragsseiten weg, kein interner Link mehr, Sitemap 2823 -> 2821.
  Ausgeliefert, check_live.py 2821 grün, beide Adressen 404, Suche findet die beiden nicht mehr.
  06-launch.md auf 2821 nachgezogen. Bericht berichte/2026-11-12-mannheim-zwei-ausschluesse.md.

- 2026-11-13 — listings.csv als alleinige Quelle der operativen Spalten festgelegt und gegen
  Überschreiben gesichert. Ausmaß: enriched (4387×80) vs Build-listings.csv (3797×82) — 18
  Garantien (geprueft + 6 Preisspalten) und Merz' Mannheimer Platz (featured=city, premium=true,
  featured_seit) stehen nur im Build, enriched hat sie leer; Schema-Divergenz (abend/nacht-Zuschlag
  vs garantie_nacht, featured_seit). Neues Modul scripts/_listings_guard.py: merge_protected()
  trägt die operativen Spalten beim Neulauf per Slug aus der bestehenden CSV zurück,
  pruefe_kein_verlust() bricht ab, wenn eine bleibende Zeile einen gefüllten Wert verlöre, und
  nennt die Einträge. Verdrahtet in apply_exclusions.py (Rücktrag + Sperre + Warnung bei Ausschluss
  mit Garantie), verkauf.py und add_socials.py. Probe: Vollneulauf in eine Kopie — 3797 Zeilen, alle
  18 Garantien identisch, Merz-Platz erhalten; Gegenbeweis: ohne Rücktrag bricht die Sperre ab und
  nennt 18 Einträge. Quelle+Sperre in CLAUDE.md festgehalten. Nebenbefund: lint_copy.py auf
  city-copy.json — die 725 Durchfaller behebt --city-sizes mit einer nach <bundesland>/<stadt>
  verschlüsselten Größenkarte (725 -> 0), nichts geändert, Vorschlag zur Aufnahme in copy-gate offen.
  Kein Deploy. Bericht berichte/2026-11-13-listings-quelle-und-sperre.md.

- 2026-11-13 — --city-sizes fest ins Textgate für city-copy.json aufgenommen. lint_copy.py bekam
  --cities <05-cities.json>: baut die Größenkarte regionSlug/slug -> count bei jedem Lauf frisch
  (keine zu pflegende, veraltende 05-city-sizes.json mehr) und erzwingt beim Lauf auf city-copy.json
  eine Größenquelle — fehlt sie, FEHLER/Abbruch; fehlt eine Stadt aus city-copy.json in der Karte,
  ABBRUCH, der sie nennt (kein stiller Rückfall auf die generische Wortspanne). Der eigentliche
  Fehler hinter den 725 Durchfallern: die bisher vorgeschriebene 05-city-sizes.json war nach dem
  bloßen slug verschlüsselt statt bundesland/stadt und traf nichts. copy-gate, CLAUDE.md (Gate 5)
  und page-types auf --cities umgestellt. Voller Textgate-Lauf über city-copy.json: 787 bestanden,
  0 durchgefallen (die 725 waren Fehlalarme; keine echten Befunde), deckungsgleich mit
  check_city_copy.py. Kein Deploy. Bericht berichte/2026-11-13-textgate-city-sizes-fest.md.

- 2026-11-13 — Zwei Änderungen (Build + Template, Deploy ff729a59, check_live 2821 grün).
  (1) Mannheim fest auf die Startseite: neue Liste site.json pinnedCities (Stadtschlüssel
  regionSlug/slug), DirectoryHub garantiert diese Städte in der 20er-Auswahl, Gesamtzahl bleibt 20,
  Rest nach Eintragszahl. Mannheim lag mit 17 auf Rang 21 (Bonn hält Rang 20, alphabetisch davor);
  nach dem Pin steht Mannheim an Stelle 20, Bonn weicht (live geprüft). (2) Der gefolgte Link folgt
  der Festpreis-Garantie, nicht der Bezahlung: auf der Eintragsseite und in SocialLinks jetzt
  linkRel — geprueft -> rel="noopener" (Website + Profile ohne nofollow), bezahlter Platz ohne
  Garantie -> rel="sponsored", sonst nofollow; owned wird nicht gelesen. Build: Website-Links ohne
  nofollow 2 -> 36 (= 18 Einträge x 2, alle geprüft), sponsored 0 (Merz ist geprüft), Rest nofollow.
  Texte: /premium/ „alle Links ohne nofollow" gestrichen (sponsored statt nofollow; ohne nofollow
  nur mit Garantie), /festpreis-garantie/ Satz ergänzt (Garantie -> Link ohne nofollow). Textgate
  gebaut: /premium/ BESTANDEN (auf 396 Wörter gekürzt), /festpreis-garantie/ Inhalt BESTANDEN,
  einzig die weiche Obergrenze 1200 überschritten (1512, vorbestehend, +24 durch den Satz) — nicht
  umgeschrieben, Empfehlung den copy-gate-Richtwert dieser Seite anheben. Weitere Fundstellen der
  alten Regel: featured-tiers.md und monetization-slots.md geändert; AGB nur gemeldet (kein
  Follow-Versprechen, A3 deckt sich mit sponsored); die rulebeschreibenden Wiki-Seiten (on-page-rules,
  site-architecture, page-types, siegel-programm, authority-and-links, footprint-rules, README)
  genannt, nicht geändert (Quelle ist konventionen). Regel nicht in konventionen eingetragen, Wortlaut
  vorgeschlagen (Daniel ändert die Datei frei). Bericht berichte/2026-11-13-mannheim-pin-und-follow-garantie.md.
- **2026-11-13** **Website-Links nur für geprüfte, freigeschaltete und zahlende Einträge (main, live, 0c5579bc).**
  Betreiberentscheidung. Neue Spalte `link_follow` (wahr/leer) in `site/src/data/listings.csv`, in
  `PROTECTED` von `_listings_guard.py` aufgenommen, einmalig aus `owned=true` geseedet → 21 Einträge
  auf `true`. Regel in `load.mjs` (`websiteRel`): geprüft oder `link_follow` → gefolgter Link ohne
  nofollow/sponsored; bezahlter Platz ohne beides → `rel="sponsored noopener"`; alle übrigen → **kein**
  Website- und kein Profil-Link (leerer `websiteRel`), `owned` wird nicht gelesen. Eintragsseite:
  Website-Link (2×) und `SocialLinks` an `websiteRel` gekoppelt; Verkaufshinweis im Beanspruchen-Kasten
  bei Einträgen ohne Link (Verweis auf /festpreis-garantie/ und /premium/). JSON-LD an Regel 2
  angeglichen (Betreiberwahl, erst Option 2, dann korrigiert auf Option 1): `url` = Website nur bei
  `websiteRel`, sonst eigene Eintragsseite; `sameAs` nur bei `websiteRel`. Nachher im Build: 42
  sichtbare Website-Links (21×2) `noopener`, 0 sponsored, 0 nofollow, 3776 Einträge ohne Link; JSON-LD
  21 extern / 3776 intern, `sameAs` nirgends (qualifizierte Einträge ohne Socials). Texte: /premium/
  (Link gehört zu jeder bezahlten Stufe, als bezahlt gekennzeichnet; auf 394 Wörter getrimmt, Textgate
  bestanden), /festpreis-garantie/ (unverändert, bestanden), /eintrag-beanspruchen/ (Link kommt mit
  Garantie/Premium), FAQ „Kostet ein Eintrag Geld?" in site.json, Startseite bestanden. Wiki: on-page-rules,
  site-architecture, page-types, siegel-programm, authority-and-links, monetization-slots, README,
  featured-tiers.md geändert; footprint-rules: Ausnahme offen eingetragen (einzige Ausnahme = Link-
  Freischaltung über `link_follow`, 2026-11-13); copy-gate Garantie-Band auf 700–1.600 angehoben. AGB
  nur gemeldet. konventionen nicht eingetragen, Wortlaut vorgeschlagen. Live-Stichprobe (Merz, AES, Ried
  Viernheim ohne Garantie, Key Walter + Atilla Mannheim fremd, AOS Hamburg fremd) bestätigt die Regel.
  check_live 2821 bestanden. Bericht berichte/2026-11-13-website-links-geprueft-freigeschaltet-zahlend.md.
- **2026-11-13** **Link-Regel: drei Abschlüsse (main).** (1) Absatz „Website- und Profil-Links auf
  Eintragsseiten" auf ausdrückliche Betreiberfreigabe in `wiki/konventionen.md` eingetragen (nach
  „Darstellung im Eintrag", vor „Stadtkarte"), mit Datum 2026-11-13; sonst nichts an der Datei. (2) AGB
  auf Umfang eines Eintrags / einer bezahlten Stufe durchgesehen (nichts geändert): nur **B1,
  Premium-Eintrag** passt nicht mehr vollständig — „Verlinkung … **ohne Suchmaschinen-Einschränkung**"
  trifft einen bezahlten Platz ohne Garantie/`link_follow` nicht, der jetzt `rel="sponsored"` (also
  gekennzeichnet) trägt; A3, B5, B7, Teil-B-Einleitung bleiben stimmig. (3) Ab jetzt wird `main` nach
  jedem Commit gepusht, ohne Aufforderung. Kein Deploy (reine Text-/Regelarbeit).
- **2026-11-13** **AGB B1 (Premium-Eintrag) an die Link-Regel angepasst (main, live, ee8524e7).**
  Betreiberfreigabe für genau diese Stelle. „Verlinkung … ohne Suchmaschinen-Einschränkung" →
  „… als bezahlte Platzierung gekennzeichnet", plus Satz, dass ein Link ohne diese Kennzeichnung
  allein mit der Festpreis-Garantie verbunden und nicht Gegenstand dieser Bedingungen ist (Build und
  Template). Standdatum im Build fest auf 13.11.2026 (Template behält `{buildDateDe}`). /premium/,
  featured-tiers.md und AGB beschreiben den Premium-Eintrag jetzt deckungsgleich. Textgate /agb/ mit
  `--erlaube-rechtswoerter`: Wörter/Floskeln/Rechtswörter bestanden; einziger Befund 2 Gedankenstriche
  in den vorbestehenden Überschriften „Teil A —"/„Teil B —", nicht angefasst (nur gemeldet). check_live
  2821 bestanden. Bericht berichte/2026-11-13-agb-b1-premium-link-berichtigt.md.
- **2026-11-13** **Rückweg für Anträge: garantie.py, kontakt.py (main, kein Deploy).** (1)
  `scripts/garantie.py` nach dem Muster von `verkauf.py`: erteilen/ändern/entziehen/--liste,
  schreibt nur die Garantie-Spalten, nutzt `_listings_guard.py`, führt
  `garantie-hauptbuch.csv`, baut/liefert/prüft; Vorprüfung der sechs Voraussetzungen, soweit
  lesbar (Telefon, Bewertungsschnitt), `--bestaetigt` für die von Hand zu prüfenden; Testschalter
  und laute Schlussmeldung wie verkauf.py. (2) `scripts/kontakt.py` + anhängendes
  `kontakt-hauptbuch.csv` und `kontakt-sperrliste.csv`: eintragen/sperren/--offen/--stand; `--offen`
  ohne eigene, ohne gesperrte, ohne kontaktierte, filterbar nach Bundesland/Stadt. (3)
  Bestandsaufnahme (nur Zahlen, keine Adressen): 3797 Einträge, 97 % Telefon, 30 % E-Mail, 968
  Sammelpostfächer, 114 Mehrfach-Adressen; je Bundesland im Bericht. (4) Antwortwege von info@
  (Empfehlung: eigenes mailbox.org-Postfach ~3 €/Monat, getrennt von Websites und LeadHawk; Worker
  mit Resend/Cloudflare Email Sending als zweiter Weg) — nichts eingerichtet. Probeläufe für
  garantie.py und kontakt.py auf einer Kopie (`--kein-bauen`, nichts ausgeliefert); die 18
  bestehenden Garantien überlebten. Aufrufe in CLAUDE.md festgehalten. Bericht
  berichte/2026-11-13-rueckweg-fuer-antraege.md.
- **2026-11-13** **Ansprechpartner aus dem Impressum (main, kein Versand, kein Deploy).**
  `scripts/impressum.py`: liest je Domain einmal das Impressum (üblich `/impressum`, sonst
  Startseite + Fußlink), zieht die verantwortliche natürliche Person heraus (Inhaber,
  Geschäftsführer, „vertreten durch"), rät nie (kein Name aus E-Mail/Firmenname/Bewertung).
  Universum: Website, nicht owned und E-Mail = 1.144 Einträge auf 1.073 Domains; 60 geteilte
  Domains nicht abgerufen. Ergebnis: gefunden 558, nicht gefunden 554 (fremdes Impressum 23,
  geteilte Domain 131, keine Person lesbar 400), nicht abrufbar 32. Ergebnis und Cache
  personenbezogen und gitignoriert (`kontakt-ansprechpartner.csv`, `impressum-cache.json`).
  Drei Regeln: fremde Impressen/geteilte Domains aussperren (Besitzprüfung über Domain/Firmenname/
  Nachname, Ort ausgenommen); Einzelbuchstaben weg („Klaus D Mapara" → „Klaus Mapara"); Anrede
  „Hallo Vorname Nachname," bzw. „Guten Tag,". Export in `kontakt.py` (`--offen --export`) bekommt
  `vorname`/`nachname`/`anrede` und **nur Kernbetriebe** (`schluesseldienst_kern` oder
  `tueroeffnung` bestätigt): von 1.144 anschreibbaren bleiben 728, 416 fallen weg (Haupt-Kategorien
  im Bericht); 348 der 728 mit persönlichem Namen. `listings.csv` und Verzeichnis unverändert.
  Bericht berichte/2026-11-13-ansprechpartner-impressum.md.

- **2026-11-14 — Den Export versandfertig gemacht.** `kontakt.py` um `exportieren`, `pruefen`,
  `importieren` und `--stand --kampagne` erweitert; neuer Datenschicht-Helfer
  `site/dump-versand.mjs` liefert platz/anzahl/eintrag_url/Bewertung/Telefon genau so, wie die
  Seite sie zeigt (geprüft an Stichproben gegen `dist/`, 0 Abweichungen). Adressen gesäubert
  (Hauptadresse je Eintrag, MX-Prüfung, Portal-/Zentral- und Mehrfachadressen raus, Freemailer
  drin), nur Kernbetriebe, nur Städte ohne Garantie/bezahlten Platz. National von 3.797 Einträgen
  640 versandfertig, davon 331 mit persönlicher Anrede. Kampagnen mit Name und Obergrenze
  (vorgesehen → nicht zweimal exportiert); Plattform-Ergebnisse zurücklesen (abgemeldet/unzustellbar
  → Sperrliste, Unbekanntes gemeldet, nie geraten). Platzhalter-Namen aus Muster-Impressen
  („Max Mustermann") am Rand abgefangen. `listings.csv` und Verzeichnis unverändert, nichts
  versendet/ausgeliefert. Bericht berichte/2026-11-14-versand-export.md.

- **2026-11-14 — Versand-Export um die Mail-Variante ergänzt.** Neue Spalten `variante`
  (`platz`/`telefon`: Platz-Aufhänger nur mit Bewertung und ab `PLATZ_HOOK_MIN_ANZAHL`=5 Einträgen
  der Stadtseite, sonst Telefon; ohne Telefon neuer Trichter-Grund `keine_variante`) und `stand`
  (Exporttag) in der Export-CSV; `exportieren` nennt die Stückzahl je Variante und weist darauf hin,
  nach einem Neubau neu zu exportieren. `--limit` schneidet jetzt nach Score ab (beste über alle
  Städte zuerst, dann Datei-Reihenfolge nach Bundesland/Stadt/Score). National 639 versandfertig
  (330 mit Namen; platz 460, telefon 179, 1 keine_variante), Bayern 91 (50 mit Namen; platz 79,
  telefon 12). `pruefen` grün (Seeds 0/1/2, 0 Abweichungen). Kein Versand, kein Deploy,
  `listings.csv` unverändert, Live-Bücher leer. Bericht berichte/2026-11-14-versand-variante.md.

- **2026-11-16 — Sende-Postfach für die Outreach-Mails geplant (nur Prüfung, nichts gesetzt).**
  DNS der Zone nur gelesen (Cloudflare-API, Token mit DNS-Leserecht; Token nicht ausgegeben).
  Stand: Wurzel-MX/SPF/DKIM = Cloudflare Email Routing (trägt `info@`→Gmail und den legacy-Weg des
  Worker-Versands), **kein DMARC**, **keine cf-bounce-Records**. Kernbefund: Wurzel-MX kann nur auf
  einen Anbieter zeigen — Email Routing (info@ + Worker) braucht ihn auf Cloudflare, mailbox.org-
  Empfang bräuchte ihn auf mailbox.org. Empfehlung **Variante A: Sende-Postfach auf eine Subdomain**
  (`vorname@send.die-besten-schluesseldienste.de`, MX→mxext1–4.mailbox.org), Wurzel unangetastet →
  nichts bricht; Variante B (nackte Wurzel) bräche info@ und Worker. Exakte DNS-Liste (SPF/DKIM-
  CNAMEs/DMARC p=none) und Klick-Schritte (mailbox.org, LeadHawk) im Bericht, noch nicht gesetzt.
  Belegt mit Cloudflare- und mailbox.org-Doku. Bericht berichte/2026-11-16-sende-postfach-plan.md.

- **2026-11-16 — Günstigere Postfächer geprüft (nur Recherche, nichts gekauft).** Spacemail
  (Spaceship) und lima-city „Mini" gegen mailbox.org verglichen, je Anbieter mit Doku-Beleg
  (Subdomain/externe DNS, MX/Nachweis-TXT, IMAP/SMTP, DKIM, Versandgrenze, AGB, Preis). Alle drei
  erfüllen technisch 1–3 (externe Domain mit DNS bei Cloudflare, Wurzel unberührt). Günstigster, der
  1–3 erfüllt: **Spacemail** (~11–14 €/Jahr vs. lima-city ~34–42 €, mailbox.org ~36 €) — Empfehlung,
  aber mit zwei Vorbehalten: Spacemails AUP ist bei unaufgefordertem Versand die strengste (Punkt 5,
  $500/Spam-Mail), und die Subdomain-Nutzung ist vor Kauf zu bestätigen; bei strengerer Gewichtung
  von Punkt 5 ist lima-city Mini (AGB schweigt, inkl. MwSt) die ruhigere Wahl, braucht aber eine
  Support-Rückfrage zur reinen Mail-Subdomain. Nichts gekauft, keine DNS-Änderung. Bericht
  berichte/2026-11-16-postfach-vergleich.md.
- **2026-11-16 — Sende-Postfach gesetzt, Schritt 1–2 (Variante A, Subdomain `post`, mailbox.org).**
  Freigabe des Betreibers umgesetzt. (1) Token darf DNS schreiben: `/user/tokens/verify` meldet zwar
  Code 1000 (zonen-gebundener Token ohne `/user/*`-Zugriff — kein Fehler), aber DNS-Read und der
  Nachweis-Write laufen mit `success`. (2) Nur den mailbox.org-Nachweis-TXT auf
  `378adbc96caa4222432e51447fec7706b0c5cdd1.post…` gesetzt (DNS-only, TTL Auto); löst von außen auf
  1.1.1.1 und 8.8.8.8 auf. Wurzel (MX→Cloudflare, SPF, DKIM cf2024) unberührt, Vorher-Zustand im
  Bericht festgehalten. Schritt 3–5 (MX/SPF/DKIM/DMARC der Subdomain, dig-Kontrolle, Formular-Test)
  warten auf „verifiziert". Randnotiz: Platte war 100 % voll, nur den npm-Download-Cache geleert.
  Bericht berichte/2026-11-16-sende-postfach-setzen.md.
- **2026-11-16 — Sende-Postfach Schritt 3–5 gesetzt (nach „verifiziert").** (3) Für `post.` vier MX
  `mxext1–4.mailbox.org` Prio 10, SPF `include:mailbox.org`, vier DKIM-CNAMEs `MBO0001–4._domainkey`,
  DMARC `p=none` mit rua auf `dmarc@post.…` — alle DNS-only, je `success` (Prioritäten/Ziele vorher
  gegen kb.mailbox.org geprüft). (4) dig auf 1.1.1.1 und 8.8.8.8: alle `post.`-Einträge lösen auf,
  DKIM-CNAMEs folgen bis zum echten mailbox-Schlüssel; Wurzel (MX route1–3, SPF `_spf.mx.cloudflare`,
  DKIM cf2024, kein `_dmarc`) Vorher = Nachher, unberührt. (5) Formular-Test an `…/api/claim`: 303
  `?gesendet=1`, Worker-Tail `schluesseldienste-claim-notify` zeigt `mailer.internal/send Ok` +
  `notify: EMAIL.send ok` — Benachrichtigung kommt weiter durch, Absender Verzeichnis-Domain,
  Empfänger NOTIFY_TO, Test-KV-Einträge wieder gelöscht. Offen nur beim Betreiber: Postfach in der
  mailbox Suite freischalten, IMAP/SMTP in LeadHawk. Bericht berichte/2026-11-16-sende-postfach-setzen.md.
- **2026-11-19 — Versand-Export: drei Anpassungen (nur Code, keine Daten, nichts versendet).**
  (1) Variante `platz` jetzt nur ab Bewertung ≥ 4,0 — neue Konstante `PLATZ_HOOK_MIN_BEWERTUNG`
  (= 4,0) neben `PLATZ_HOOK_MIN_ANZAHL`; darunter `telefon`, weil ein hoher Platz bei schlechter
  Bewertung kein guter Aufhänger ist (Rohwert `ratingRaw` aus `dump-versand.mjs`). (2) Fremde
  Gewerbe: neue `ist_fremdes_gewerbe` (Name/`type` → Schuhmacher, Gravur, Baumarkt, Kaufhaus,
  Tischler/Schreiner, Reinigung, Fahrrad; Metallbau/Schlosserei nur ohne Schlüssel-/Kernbezug).
  Trichter-Grund `fremdes_gewerbe` **vorbereitet, nicht scharf**: `exportieren` zählt die erkannten
  Zeilen nur aus, `FREMDES_GEWERBE_AUSSCHLIESSEN=True` würde sie entfernen. Bundesweit 638
  versandfertig, davon 28 mutmaßlich fremd (Liste im Bericht) — Betreiber entscheidet. (3) Neue
  Spalte `telefon_national` (`+49 177 3977646` → `0177 3977646`, Helfer `zu_national`); `telefon`
  bleibt. Probe Bayern erneut (`--probe`): versandfertig 91 unverändert, Variante platz 79→76,
  telefon 12→15 (drei unter 4,0, u. a. „Schuhmacher Lehel" 1,8). CLAUDE.md und Bericht
  berichte/2026-11-19-versand-export-anpassungen.md ergänzt.
- **2026-11-19 — Fremde Gewerbe scharf geschaltet (`FREMDES_GEWERBE_AUSSCHLIESSEN = True`).**
  Entscheidung des Betreibers: alle 28 bundesweit erkannten fremden Gewerbe (Schuhmacher, Tischler/
  Schreiner, Baumärkte, Reinigungen, Fahrradläden …) raus aus dem Versand. Der Trichter-Schritt
  entfernt sie nun vor der Obergrenze (Grund `fremdes_gewerbe`). Probe (`--probe`, nichts exportiert,
  nichts vermerkt): national 638 → 610 versandfertig (28 entfernt; platz 425, telefon 185), Bayern
  91 → 88 (3 entfernt; platz 74, telefon 14). CLAUDE.md auf den scharfen Stand gebracht; eine
  stale Bayern-Zahl im Bericht vom selben Tag (4 → 3) korrigiert.
- **2026-11-19 — Versand-Anrede nach Geschlecht (nie geraten).** Neues Modul `scripts/_geschlecht.py`
  (von `impressum.py` und `kontakt.py` geteilt): Anrede jetzt „Guten Tag Herr <Nachname>," / „Guten
  Tag Frau <Nachname>,", ohne sicheren Namen ODER ohne sicheres Geschlecht „Guten Tag,". Geschlecht
  in fester Reihenfolge: (1) Impressum-Text aus `impressum-cache.json` (kein neuer Abruf), nur von
  einer Zeile mit dem Nachnamen — „Herr"/„Frau" oder Funktion (Inhaber/Inhaberin,
  Geschäftsführer/Geschäftsführerin); (2) Vorname gegen feste Listen eindeutiger m/w-Namen (deutsch +
  häufige türkische/polnische/russische/italienische/arabische); (3) sonst unsicher → neutral.
  Mehrdeutige (Kim, Sascha, Andrea, Luca, Deniz, Robin, Simone, Gabriele …), unbekannte und
  abgekürzte Vornamen bleiben neutral. Titel nicht in der Anrede, Nachname-Zusatz (von/van/de) voll,
  Platzhalter (Mustermann) neutral. Neue Spalte `geschlecht` in der (gitignorierten)
  `kontakt-ansprechpartner.csv`; der Export berechnet das Geschlecht aber selbst aus dem Cache, ohne
  Abruf. Probe (`--probe`, nichts exportiert, nichts vermerkt): national 610 versandfertig → 226 Herr,
  25 Frau, 359 neutral (Quelle über alle Namen: 266 Impressum, 182 Vornamen-Liste, 109 unsicher);
  Bayern 88 → 35 Herr, 6 Frau, 47 neutral. Liste der unsicheren Vornamen ausgegeben (zum Nachtragen).
  CLAUDE.md ergänzt.
- **2026-11-19 — Anrede nachgeschärft (Nachtrag-Namen, zwei Sicherungen, Wortlaut, nichts geraten).**
  (1) Vornamen-Listen in `_geschlecht.py` ergänzt: 37 männliche (Abidin … Veli) und 2 weibliche
  (Margarita, Anita); Nico/Kani/Rasad/Erdjan als mehrdeutig markiert. (2a) Widerspruch Impressum ↔
  Vornamen-Liste → neutral. (2b) `ist_echter_name`: Vor-/Nachname, der ein Impressum-/Gewerbe-/
  Rechtsform-/Adresswort oder < 3 Buchstaben ist, gilt als kein Name → neutral; dieselbe Prüfung
  schärft die Extraktion in `impressum.py` (per `--neu-lesen` offline neu ausgelesen, kein Abruf).
  Zusätzlich: Impressum-Erkennung an die volle Namensnennung „Vorname … Nachname" verankert (ein
  Streutreffer des Nachnamens in Werbetext löst nichts mehr aus), und die **männliche Grundform**
  (Geschäftsführer/Inhaber) zählt nicht mehr als Signal — generisches Maskulinum, stand sonst fälschlich
  für Frauen (Evelyn, Ina, Nesrin …). Zuverlässig bleiben „Herr"/„Frau" und die weiblichen
  „…in"-Formen. (3/4) Wortlaut: „Hallo Herr/Frau <Nachname>,", neutral „Hallo zusammen,". Probe
  (`--probe`, nichts exportiert/vermerkt): national 610 → 217 Herr, 30 Frau, 363 neutral; Bayern 88 →
  34 Herr, 6 Frau, 48 neutral. Sichtprüfung im Chat: nur noch 9 rein über Impressum aufgelöste Namen
  (4 Herr, 5 Frau), alle mit „Herr"/„Frau"/„…in". CLAUDE.md ergänzt.
- **2026-12-02 — Festpreis-Garantie: siebte Voraussetzung „Siegel einbinden".** Freigabe des
  Betreibers für `konventionen.md` und `siegel-programm.md`. Der Betrieb bindet das verlinkte
  Garantie-Siegel sichtbar auf seiner eigenen Website ein (sachlich „Siegel einbinden", kein
  Linktausch); ohne Siegel keine Erteilung, bei späterer Entfernung Entzug nach Hinweis. Umgesetzt
  in `konventionen.md`, `siegel-programm.md`, `/festpreis-garantie/` und `/festpreis-garantie/antrag/`
  (sechs → sieben Voraussetzungen, Pflicht-Checkbox `siegel_einbindung`). `garantie.py --erteilen`:
  neuer Pflichtschalter `--siegel-url`, neue Spalte `garantie_siegel_url` (in `GARANTIE_SPALTEN` und
  `PROTECTED`, von `clean_listings.py` leer angelegt). Neues `siegel_pruefen.py` ruft die Siegel-Seite
  ab und meldet, ob der Eintrags-Link dort steht (nur Meldung, kein Entzug). Die 18 Altbestands-Garantien
  (alle eigene Betriebe) sind ausgenommen, Pflicht nur für neue Erteilungen. Build ohne Daten-Warnung,
  Lint `/festpreis-garantie/` bestanden. **Kein Deploy** (steht unter Freigabe). CLAUDE.md nachgezogen.
  Bericht: `berichte/2026-12-02-festpreis-garantie-siegel-voraussetzung.md`.
- **2026-12-02 — Deploy nach Freigabe + `garantie.py --siegel`.** Die Siegel-Voraussetzung ist
  live: `npx wrangler pages deploy dist` (Projekt schluesseldienste-deutschland, Branch main,
  4645 Dateien). `check_live.py` grün (Sitemap 2821, alle 26 Prüfungen bestanden); `/festpreis-garantie/`
  zeigt live „Die sieben Voraussetzungen", der Antrag die Siegel-Checkbox. `kontakt-kampagnen.csv`
  (nur Slug/Status) jetzt versioniert. Neuer Befehl `garantie.py --slug <slug> --siegel` gibt den
  Garantie-Nachweis als reinen HTML-Schnipsel (Link auf die Eintragsseite, kein Bild) aus.
- **2026-12-02 — Löschwunsch, Eintrag entfernt.** Slug `michael-barthmann-befestigungstechnik-marktoberdorf`,
  Code `loeschwunsch_betreiber` in `04-exclusions.csv` (action `drop`), auf `kontakt-sperrliste.csv` gesetzt.
  `listings.csv` um die Zeile gekürzt (Garantie-Bestand 18 unverändert), neu gebaut, deployt, `check_live.py`
  grün: Eintragsseite 404, Stadtseite Marktoberdorf führt ihn nicht mehr, Sitemap 2821 (Eintrag war noindex).
- **2026-12-02 — enriched-Schema bereinigt.** `03-listings-enriched.csv` (gitignoriert): Spalte
  `garantie_nacht` entfernt (in allen Zeilen leer, stillgelegt). `garantie_zuschlag_abend/nacht` und
  `garantie_siegel_url` standen nicht in enriched (operative Spalten gehören nur in `listings.csv`).
  Probe `apply_exclusions.py` auf Kopien gegen die Live-`listings.csv`: 3796=3796 Zeilen, Slug-Mengen
  identisch, Garantie-Bestand 18=18, kein `garantie_nacht`, Spalten-Set identisch, **0 Zell-Unterschiede**;
  nur die Spaltenreihenfolge weicht ab (datenneutral, `load.mjs` liest nach Namen). `listings.csv`
  unverändert, kein Deploy. Bericht: `berichte/2026-12-02-enriched-schema-bereinigt.md`.
- **2026-12-03 — Garantie-Siegel: Vorschau, Beispiel-Abschnitt, Wochentimer.** (1) `garantie.py --siegel`
  gibt den Nachweis jetzt auch vor der Erteilung aus (`--tag <grundpreis> [--jahr]`, Vorschau, schreibt
  nichts; erteilt → Preis/Jahr aus CSV). (2) Abschnitt „So sieht das Siegel aus" mit Anker `#siegel` auf
  `/festpreis-garantie/` (Beispiel-Siegel, aktuelles Jahr, kein Link/Schema/Sitemap-Eintrag); Link darauf
  beim Siegel-Häkchen in `/festpreis-garantie/antrag/`. (3) `siegel_pruefen.py` läuft wöchentlich per
  systemd-User-Timer (`scripts/systemd/`, Ergebnis nur in die gitignorierte `siegel-pruefen.log`).
  Lint `/festpreis-garantie/` bestanden (1688 W.), Build sauber, deployt, `check_live.py` grün.
- **2026-12-04 — Garantie-Siegel als zentrales Bild, Garantie-Seite neu gestaltet.** (1) Vier
  Siegel-Varianten als pfadbasiertes SVG (Roboto 700 in Pfade) nach der Vorlage, in
  `templates/siegel/` samt Generator und README (Jahreswechsel per Argument). (2) Zentrale
  Auslieferung wie ProvenExpert: Endpoints `/siegel/<slug>.svg` und `-quer.svg` je Eintrag,
  gültiges bzw. graues Siegel je Garantiestand, nicht in der Sitemap, Cache 1 Tag; `garantie.py
  --siegel [--form rund|quer]` gibt den Einbaucode (verlinktes Bild, ohne Preis/Namen) aus;
  `siegel_pruefen.py` prüft Link **und** Bild aus `/siegel/`. (3) `/festpreis-garantie/` neu im
  Design-Piloten (Hero mit Siegel, Vorteils-Karten, vier Schritte, Voraussetzungen als Checkliste,
  Serviceversprechen/Deckung als Karten, `#siegel`-Schau rund+quer, rechtlicher Teil sichtbar),
  Inhalt vollständig. konventionen.md, siegel-programm.md, CLAUDE.md angepasst (Freigabe). Build
  sauber, Lint bestanden (1761 W.), Screenshots geprüft. **Noch nicht ausgeliefert — Deploy wartet
  auf Freigabe.**
- **2026-12-04 — Alten Preis-Nachweis abgeschafft, Siegel-Footprint-Regel.** `/auszeichnung/[slug]/`
  und `/auszeichnung/[slug].svg` (Nachweis mit Preis) aus dem Build entfernt; `/auszeichnung/*` und
  `/badge/*` leiten per 301 auf das neue, preisfreie `/siegel/`-Bild. So existiert kein Siegel mit
  Preis mehr; eingebundene Alt-Adressen zeigen automatisch das neue Siegel. Sitemap unverändert 2822
  (die Nachweisseiten waren `noindex`; mit dem Elterncommit gegengeprüft, identische URL-Menge — die
  früher genannte 2821 war ein veralteter Stand). siegel-programm.md: eigene Betriebe binden das
  Siegel höchstens auf einer Unterseite ein, nie seitenweit ([[footprint-rules]]). Build sauber,
  dist 12.244 Dateien (< 20.000 Cloudflare-Grenze).
- **2026-12-04 — Siegel kleiner, Nachweis-Seiten umgeleitet, Garantie-Eintrag indexierbar, Wiki nachgezogen.**
  (1) Siegel-SVG mit svgo + ganzzahligen Koordinaten (PREC=0) verkleinert, jede Variante unter 30 KB
  (rund 45→23, quer 41→23, quer-ungültig 41→22, ungültig 37→19, kompakt 19→11 KB); kein Rasterbild,
  rein vektoriell, optisch unverändert. `generate.mjs` erzeugt künftig die kleine Fassung (`npm i
  opentype.js svgo`). (2) Die alten Nachweis-**Seiten** `/auszeichnung/[slug]/` leiten per 301 auf die
  jeweilige Eintragsseite (aus den Daten erzeugt), nur die **Bilder** gehen auf `/siegel/`. (3) In
  `load.mjs` ist jede Eintragsseite mit `geprueft=true` indexierbar (mit oder ohne Beschreibung), weil
  das Siegel darauf verlinkt; aktuell 0 neue Seiten (alle 18 Garantie-Betriebe haben schon eine
  Beschreibung), die Regel greift bei künftigen. (4) Sechs Wiki-Seiten (page-sections, site-architecture,
  launch-lean, page-types, authority-and-links, master-template) sowie index.md auf das zentrale
  `/siegel/`-Bild nachgezogen (Freigabe nur für die /auszeichnung/-Stellen).
- **2026-12-04 — Siegel auf die Originalgrafik (Raster) umgestellt.** Der generierte Vektor-Siegel war
  optisch unbrauchbar (schiefe Ringschrift, PREC=0-Verzerrung). Neu: `templates/siegel/generate-raster.mjs`
  (sharp + opentype.js) erzeugt aus `templates/siegel/vorlage.png` (Daniels Originalsiegel, transparent)
  vier Dateien — `siegel.webp`/`siegel.png` (gültig) und `ungueltig.webp`/`ungueltig.png` (entsättigt,
  aufgehellt, schräges Band „nicht mehr gültig" in Roboto als Pfad). Qualität automatisch gesenkt bis
  webp < 40 KB, png < 80 KB. Endpunkte jetzt `/siegel/<slug>.webp` und `.png` je Eintrag; die alten
  `.svg`- und `-quer`-Endpunkte, der SVG-Generator und die quer-Variante sind entfernt/stillgelegt.
  Einbaucode `garantie.py --siegel` gibt `<picture>` (webp + png-Rückfall) aus (kein `--form` mehr);
  `siegel_pruefen.py` sucht das Bild als `.webp`/`.png`; `/festpreis-garantie/` #siegel zeigt das neue
  Bild (quer-Beispiel raus). `/auszeichnung/`- und `/badge/`-Bildumleitungen gehen auf
  `/siegel/<slug>.png`. Wiki (konventionen, siegel-programm, page-sections, site-architecture,
  launch-lean, page-types, master-template, authority-and-links) und CLAUDE.md auf webp/png nachgezogen.
- **2026-12-04 — /festpreis-garantie/ Siegel-Darstellung aufgeräumt.** Vorlage unverändert (vorlage.png
  = input/…2026.png, identische SHA); siegel.webp/.png sind reiner Downscale 1254²→640² (fit:contain,
  keine Farb-/Beschnitt-/Formänderung). Hero-Siegel steht jetzt pur und transparent (Hintergrund,
  Rahmen, border-radius und Schatten entfernt), ca. 240 px, vertikal zur Textspalte zentriert. Abschnitt
  #siegel zweispaltig: links Siegel (200 px), rechts „So binden Sie es ein" mit Beispiel-Einbaucode
  (`<picture>` webp+png) im Codeblock samt Kopier-Knopf; am Handy untereinander, Codeblock scrollt in
  der Spalte (kein horizontaler Seiten-Scroll). Build sauber, Textgate bestanden.
- **2026-12-04 — Neue Siegel-Vorlage + /festpreis-garantie/ Text entschärft.** Daniels überarbeitete
  Grafik als `templates/siegel/vorlage.png` übernommen (2000 px, transparent, quadratisch; Ecken Alpha 0;
  Texte geprüft: „Festpreis-Garantie", „2026", „geprüft von die-besten-schluesseldienste.de", kein Preis/
  Firmenname/Tippfehler). Alte Vorlage → `vorlage-alt.png`, SVG → `vorlage.svg` (Archiv).
  Neu erzeugt: siegel.webp 38 KB, siegel.png 33 KB, ungueltig.webp 38 KB, ungueltig.png 29 KB.
  **Öffentlicher Text** auf /festpreis-garantie/ (Wiki-Regeln unverändert, Siegel bleibt technisch ein
  verlinktes Bild): #siegel-Einleitung ohne „verlinkt auf Ihren Eintrag", Einbaucode-Block + Kopier-Knopf
  entfernt (Code kommt über `garantie.py --siegel`), rechts drei Nutzen-Sätze; Voraussetzung 7 und
  Schritt 3 nur noch „sichtbar eingebunden"; Karte „Link auf Ihre Website" bleibt.
- **2026-12-04 — Produktion ausgeliefert (Stand c5a3932 + Logs).** `wrangler pages deploy dist --branch=main`
  nach die-besten-schluesseldienste.de; 0 neue Dateien (12.244 bereits aus den Vorschau-Deploys hochgeladen).
  `check_live.py --expect-urls 2821`: **alle Prüfungen bestanden.** Live geprüft: /festpreis-garantie/ 200
  (Siegel im Hero und in #siegel), gültiges Siegel 38 KB webp / 33 KB png beim Garantie-Betrieb, graues Siegel
  29 KB png ohne Garantie, /auszeichnung/<slug>/ → 301 Eintragsseite, /auszeichnung/<slug>.svg → 301
  /siegel/<slug>.png, /siegel/ nicht in der Sitemap. **Korrektur zur Zählung:** die Sitemap führt **2821**
  echte Seiten-URLs; das früher genannte „2822" war ein Zählfehler (mein `grep` über `sitemap-*.xml` zählte
  die eine Selbstreferenz der sitemap-index.xml mit). `--expect-urls` ist künftig **2821**.

- **2026-12-08** Antragsformulare optisch angeglichen und Produktion ausgeliefert. `/eintrag-beanspruchen/`
  in den Antrag-Stil gebracht (Navy-Hero mit gelbem Akzent, drei nummerierte Karten, große Felder,
  gelber Knopf, Erfolgskarte); Datenschutz-Checkbox repariert (Checkbox absolut positioniert, der
  „Datenschutzerklärung"-Link fließt inline) — dieselbe Reparatur auf `/festpreis-garantie/antrag/`.
  Feldnamen, `action=/api/claim`, Methode und versteckte Felder unverändert; Textgate bestanden
  (beanspruchen ohne Flag, antrag mit `--erlaube-rechtswoerter`). Intro der Beanspruchen-Seite:
  „(ohne nofollow)" und „(als bezahlt gekennzeichnet)" gestrichen. `claimed` in `PROTECTED`
  (`_listings_guard.py`) aufgenommen; `claimed=true` für `tuerengel-schluesseldienst-24-7-essen`
  gesetzt (Beanspruchung geprüft, Telefon eindeutig) → „Vom Inhaber bestätigt" live bestätigt.
  Veraltetes „je Stadt einmal" in `featured-tiers.md` und im Kopfkommentar von `verkauf.py` auf die
  geltende Regel korrigiert (Stadt-Premium und Top-Platzierung bis zu drei je Stadt). Produktion
  (main) ausgeliefert, `check_live.py --expect-urls 2821` bestanden; beide Formulare live mit TEST
  geprüft (je 303 → `?gesendet=1`).

- **2026-12-08** Zwei Beanspruchungen bestätigt (nur Vorschau). Neues `scripts/beanspruchung.py`
  (Muster `verkauf.py`): `--bestaetigen/--entziehen/--liste` setzt `claimed`, Hauptbuch
  `beanspruchung-hauptbuch.csv`, Sperre `pruefe_kein_verlust`, `--branch` für Vorschau; rührt nur
  `claimed`. **München** (`schluesseldienst-muenchen-mario-pichelmaier-muenchen`): Domain der
  E-Mail (schluesseldienst-muenchen.de) und Haupttelefon passen, Platz 2/75, Kernbetrieb, aus
  Kampagne bayern-01, Impressum vorhanden → claimed=true (nur beanspruchen). **Stuttgart**
  (`sieben-schwaben-schluesseldienst-stuttgart`): Telefon im Eintrag = Mobil des Inhabers, Adresse
  passt, Platz 28/36, Kernbetrieb → claimed=true; Datenkorrektur (enriched + Build, chirurgisch):
  Haupttelefon auf Festnetz 0711 25278906 (Mobil nach phone_1), Website auf die vom Inhaber
  genannte Adresse, Inhabername aus der öffentlichen Beschreibung entfernt. In beiden Städten
  Stadt-Premium frei (0/3) und keine Festpreis-Garantie vergeben. `apply_exclusions.py` bewusst
  NICHT benutzt: es ordnet in diesem Stand alle Spalten um (3796 Zeilen Churn) und die Live-CSV
  folgt nicht seiner Spaltenordnung — daher chirurgische Korrektur in Build UND enriched.
  `herrmann-sicherheitstechnik-e-k-fuerth` steht nicht in `kontakt-sperrliste.csv` (nichts zu
  entfernen). Vorschau ausgeliefert, beide Eintragsseiten live geprüft.

- **2026-12-08** Produktion ausgeliefert (main). `check_live.py --expect-urls 2821` bestanden.
  Live geprüft: „Vom Inhaber bestätigt" bei tuerengel-schluesseldienst-24-7-essen,
  schluesseldienst-muenchen-mario-pichelmaier-muenchen und
  sieben-schwaben-schluesseldienst-stuttgart; Stuttgart zeigt die Festnetznummer
  +49 711 25278906 und keinen Inhabernamen mehr.

- **2026-12-09** Aufnahmewunsch „SchlüsselBlitz Schlüsseldienst Essen" geprüft und aufgenommen.
  Prüfung: Impressum auf der eigenen Domain deckt sich mit der Einsendung (Firma, Anschrift
  Stauderstraße 82 45326 Essen, Inhaber, Telefon, E-Mail-Domain), lokale Adresse in
  Essen-Altenessen, ausdrücklich kein Callcenter. Kein Google-Profil in der
  DataForSEO-Business-Listings-Suche auffindbar (Name und Domain je 0 Treffer, rund 2 Cent) —
  gewertet als Abrufverzug/neuer Betrieb, nicht als Zweifel. Aufgenommen mit neuem
  `scripts/neuer_eintrag.py` (Muster `add_own_listings.py`, aber owned=false): Daten nur aus
  Einsendung/Impressum, **ohne Bewertung** (kein Profil), 24-Stunden-Öffnung, Kernleistungen als
  Merkmale, Nominatim-Koordinaten (exakt), Inhabername nicht öffentlich. `claimed=true` über
  `beanspruchung.py`. Slug `schluesselblitz-schluesseldienst-essen`, Hauptbuch
  `neueintrag-hauptbuch.csv`, Sperre `pruefe_kein_verlust`. /eintrag-beanspruchen/ um einen
  Eintrags-Finder erweitert (Suche nach Name/Stadt aus `search-index.json` im Browser, kein
  externes Skript, füllt `listing_slug`; Option „noch nicht gelistet" zeigt einen Hinweis;
  Feldnamen unverändert). Textgate der Seite bestanden. Produktion ausgeliefert (main),
  `check_live.py --expect-urls 2822` bestanden, Formular live mit TEST geprüft (303),
  „Vom Inhaber bestätigt" und Telefon live auf der neuen Eintragsseite, Finder-Logik gegen den
  Live-Index geprüft.

- **2026-12-09** Eintragsseite: Auf bestätigten Einträgen (claimed=true) ersetzt ein Inhaber-Kasten
  den Beanspruchen-Kasten. Ohne Festpreis-Garantie: „Ihr Eintrag ist bestätigt" mit zwei sachlichen
  Wegen — Festpreis-Garantie beantragen (kostenlos, Antrag mit vorbelegtem Eintrag) und
  Premium-Plätze ansehen (/premium/). Mit Garantie: nur der Premium-Hinweis. Nicht beanspruchte
  Einträge unverändert. Der Beanspruchen-Button verschwindet damit von bestätigten Einträgen.
  Mein Kasten nutzt nur den freien Programmnamen „Festpreis-Garantie", keine verbotenen Wörter
  (gegen einen nicht beanspruchten Eintrag gegengeprüft). Auf main ausgeliefert, an den vier
  bestätigten Einträgen (München, Sieben Schwaben, Türengel, SchlüsselBlitz) und an einem
  Kontroll-Eintrag live geprüft.

- **2026-12-09** SEO-Jargon aus sichtbaren Texten entfernt. Im Kasten „Ist das Ihr Betrieb?"
  der Eintragsseiten „(ohne nofollow)" und „(als bezahlt gekennzeichnet)" gestrichen (Satz sonst
  gleich). Projektweite Suche nach sichtbarem „nofollow": zusätzlich auf /premium/ und
  /festpreis-garantie/ bereinigt (Jargon durch Klartext ersetzt: „diesen Link tragen nur Einträge
  mit Festpreis-Garantie oder einem bezahlten Platz"). Gleiche Änderungen in templates/astro.
  Die ehrlichen Offenlegungssätze „Plätze sind als bezahlt gekennzeichnet" (FAQ, Stufen, Antrag)
  bleiben — sie sind kein Jargon, sondern Transparenz. Textgate /premium/ und /festpreis-garantie/
  bestanden, auf main ausgeliefert, live geprüft (kein sichtbares nofollow mehr).

- **2026-12-09** „Vom Inhaber bestätigt" als eigenes Abzeichen aufgewertet (claimed=true). Eintragsseite:
  grüne Pille mit Haken direkt unter dem H1, dazu der Satz „Die Angaben wurden vom Inhaber selbst
  geprüft." Stadtseiten/Listen (Card.astro): dieselbe Pille klein auf der Karte (nur Haken + Text).
  Eigenes Grün, bewusst anders als die goldene Festpreis-Garantie (anderes Symbol, keine
  Qualitätsaussage, keine Verwechslung). Nicht beanspruchte Einträge unverändert, kein
  „nicht bestätigt". Kein externes Symbol-Paket, kein JavaScript (Inline-SVG-Haken, CSS-Pille).
  Gleiche Änderungen in templates/astro. Badge-Text gegen die Sperrlisten geprüft (sauber;
  „geprüft" einzeln ist erlaubt). Gebaut, nur Vorschau ausgeliefert (--branch vorschau).
  Screenshots Eintragsseite und Stadtkarte München (Desktop und 390 px) geprüft.

- **2026-12-09** Produktion ausgeliefert (main): Abzeichen „Vom Inhaber bestätigt" (grüne Pille,
  Eintragsseite unter H1 mit Erklärsatz, Stadtkarten klein) jetzt live, zusammen mit der zuvor
  schon ausgelieferten nofollow-Bereinigung (im Build enthalten). `check_live.py --expect-urls 2822`
  bestanden. Live geprüft: München-Eintrag trägt die grüne Pille und „Die Angaben wurden vom Inhaber
  selbst geprüft."; Stadtseite München zeigt das Abzeichen klein auf der Karte; kein sichtbares
  nofollow auf Eintrag, Stadtseite, /premium/ und /festpreis-garantie/; der Kasten „Ist das Ihr
  Betrieb?" auf nicht beanspruchten Einträgen ohne die Parenthesen.

- **2026-12-09** Eintrags-Finder auf /eintrag-beanspruchen/ erweitert: kombinierte Eingaben.
  Die Eingabe wird in Wörter geteilt; jedes Wort muss im Namen oder in der Stadt vorkommen
  (Umlaute und Groß-/Kleinschreibung egal), sodass „blitz essen" den Eintrag findet. Gebaut,
  Textgate bestanden, auf main ausgeliefert, Wortlogik gegen den Live-Index geprüft.

- **2026-12-12** `STRIPE_WEBHOOK_SECRET` als Pages-Secret gesetzt (Wert nie ausgegeben) und neu
  ausgeliefert. Webhook live geprüft: ohne Signatur 400, falsche Signatur 400, gültig signiertes
  aber nicht behandeltes Ereignis 200 „ignoriert" (nichts gespeichert) — die HMAC-Prüfung greift.
  Testbuchung des Betreibers (Speyer) kam an.

- **2026-12-12** Beanspruchung KiLiT Hattingen (schluesseldienst-hattingen-kilit-hattingen) bestätigt:
  Domain kilit.de deckt sich mit der Website im Eintrag (Telefon in der Einsendung ist eine
  Festnetznummer, im Eintrag steht eine Mobilnummer — nicht geändert, da keine Korrektur gewünscht).
  Keine Bewertung, Hattingen ohne Garantie/Stadt-Premium. claimed=true über beanspruchung.py.
  Korrekturen chirurgisch in enriched + Build: Öffnungszeiten Mo–Sa 08:00–18:30 (vorher 07:30),
  Sonntag geschlossen; Adresse Raabestraße 19, 45525 Hattingen stimmte, keine Änderung; Merkmal
  notdienst_24h auf falsch, „24-Stunden-Notdienst" aus Beschreibung, Chips, Stadtkarte und der
  Leistungsseite entfernt (Eintrag steht nicht mehr auf /leistungen/notdienst/), Notdienst nur noch
  neutral („Verfügbarkeit telefonisch erfragen"). Auf main ausgeliefert, check_live --expect-urls 2823
  bestanden (claimed hebt die noindex-Sperre des dünnen Eintrags, Sitemap 2822 → 2823). Live geprüft:
  „Vom Inhaber bestätigt", 08:00–18:30, Sonntag geschlossen, kein 24h.

- **2026-12-12** Stripe-Benachrichtigungsmails in `functions/api/stripe.ts` verbessert: Betreff und
  Fließtext mit klarer Handlungsanweisung oben (Buchung → Platz prüfen + `verkauf.py --stufe`,
  Kündigung → `--entfernen` zum Datum/sofort, Verlängerung → nichts zu tun), dann Links auf
  Eintrag/Stadtseite/Zahlung (Stripe-Dashboard)/LeadHawk. Stufe aus dem Produkt (`metadata.tier`,
  sonst Spitzname/Intervall/`mode`), nie aus dem Betrag. Firma/Stadt/URLs über den Slug aus der
  eigenen `search-index.json`; Kündigung/Verlängerung bekommen den Slug aus der beim Buchen
  angelegten KV-Zuordnung `submap:<abo-id>`. `invoice.paid`/`subscription_create` (Erstzahlung) wird
  nicht mehr gemeldet. Footprint-Hinweis bei eigenem Betrieb (optionale Pages-Variable `OWNED_SLUGS`),
  deutliche Meldung bei fehlendem Slug. Reine Mail-Funktionen lokal gegen sieben Fälle getestet; live
  mit einem signierten `invoice.paid`/`subscription_create` geprüft → 200 „ignoriert (Erstzahlung)",
  nichts gespeichert; ohne Signatur weiter 400. Doku in wrangler.toml, Build-Report und
  [[monetization-slots]].

- **2026-12-13** Freischalten per Freigabe aus LeadHawk gebaut (`scripts/freigabe_worker.py` +
  systemd-Timer `freigabe.{service,timer}`, alle 5 Min, installiert und aktiviert). Vertragsformat mit
  LeadHawk: `freigabe:<key>` {aktion, slug, stufe, zeit} → Worker führt `verkauf.py` mit allen Sperren
  aus, baut, liefert auf main aus, prüft live, schreibt `ergebnis:<key>` {status, grund, eintrag_url,
  live_geprueft, zeit, probe} zurück und markiert die Freigabe als verarbeitet (idempotent, flock gegen
  parallele Läufe). KV-Zugriff über eigenen Token (*Workers KV Storage: Edit*, IP-Filter auf den
  Server), Tokens nie ausgegeben/redigiert, eigene User-Agent-Kennung (Standard-urllib → 403).
  OWNED_SLUGS (21 eigene Betriebe) als Pages-Secret gesetzt → Footprint-Hinweis in der Buchungs-Mail.
  Meldeweg Option 2: notify-worker um `/notify` erweitert (öffentlicher Pfad nur `/_freigabe-notify`,
  Shared-Secret `NOTIFY_SHARED_SECRET`; interner Service-Binding-Pfad unverändert). Offen für den
  Betreiber: Worker-Route `/_freigabe-notify` im Dashboard anlegen (Deploy-Token darf keine Routen
  schreiben) und Worker-Secret `NOTIFY_TO` setzen; bis dahin melden KV+Log.
  **End-to-End-Test (Produktion unberührt):** Probe-Freigabe `merz-schluesseldienst-speyer-speyer`
  Stufe stadt → `--probe` gegen die Vorschau: verkauf.py --kein-deploy, Deploy auf --branch vorschau,
  live_geprueft=true (merz erscheint im Premium-Band der Stadtseite Speyer). Screenshots vorher/nachher
  (Desktop + 390 px) belegen: der Betrieb wandert als eigene Premium-Karte mit Beschreibung an die
  Spitze der Stadtseite. Danach zurückgesetzt (verkauf.py --entfernen --kein-deploy, Build-CSV
  bytegleich wie vorher, Hauptbuch auf Snapshot + eine TEST-Zeile, Vorschau zurückgesetzt), KV-Satz als
  Probe markiert. Kein main-Deploy im Test.

- **2026-12-13** Premium-Band (`FeaturedBand.astro`): Restplätze dezenter. Ohne Verkauf bleibt die große
  „Dieser Platz ist frei"-Karte als Haupt-Anreiz; **sobald mindestens ein Platz verkauft ist**, steht
  statt einer zweiten leeren Karte nur noch eine kleine Zeile „Noch N Premium-Plätze frei – buchen ab
  <Preis>" (`.band-free`). In Build **und** `templates/astro` gespiegelt. Gegen die Vorschau getestet
  (Speyer, Stufe stadt): mit Verkauf eine Merz-Premium-Karte + die dezente Zeile, ohne Verkauf
  unverändert (Desktop + 390 px). Danach zurückgesetzt, Build-CSV bytegleich, Produktion unberührt.
  Greift auf main beim nächsten Produktions-Build (nächster Verkauf). Außerdem Worker-Secret `NOTIFY_TO`
  (domholdinggmbh@gmail.com, verifizierte Zieladresse) für den notify-worker gesetzt, Worker neu
  ausgeliefert — damit fehlt für den `/notify`-Mailweg nur noch die Worker-Route im Dashboard.

- **2026-12-13** Meldeweg `/notify` auf eine **Pages-Function `/api/notify`** umgestellt. Die zuvor
  angelegte Worker-Route `die-besten-schluesseldienste.de/_freigabe-notify` trug nicht: Cloudflare Pages
  bedient die Custom-Domain und übernimmt keine Worker-Route auf demselben Hostnamen (jede Anfrage →
  Pages-404/405, Worker nie erreicht). `site/functions/api/notify.ts` prüft `x-notify-secret` gegen das
  Pages-Secret `NOTIFY_SHARED_SECRET` und sendet wie `claim.ts` über das `MAILER`-Binding an `NOTIFY_TO`.
  Auf main ausgeliefert (vom Betreiber freigegeben), live geprüft: ohne/falsches Secret → 401, korrektes
  Secret → 200, Testmail „TEST: Freigabe-Meldeweg" versandt; Startseite 200, `/api/stripe` ohne Signatur
  400, Formular 303. `secrets/notify-url.txt` → `/api/notify`. Die Worker-Route kann gelöscht werden.

- **2026-12-13** Korrektur Eintrag `schluesselfix-koeln` (Köln). Betrieb meldete neue Anschrift, eigener
  Betrieb statt Vermittler. Impressum von schluesselfix.de abgerufen (eigener User-Agent): Inhaberin
  Öznur Ayan, **Helmholtzstraße 49, 50825 Köln**, Telefon +49 1515 0059459 — Anschrift und Telefon
  stimmen mit der Meldung bzw. der CSV überein. Startseite bestätigt zusätzlich „Eigener Betrieb, keine
  Vermittlung" und „Wir führen die Arbeit selbst aus". In `03-listings-enriched.csv` gesetzt: `address`
  (Vogelsanger Str. 197/c, 50825 Ehrenfeld → Helmholtzstraße 49, 50825 Köln), `street`, `website`
  (→ https://www.schluesselfix.de/) und `description_enriched` neu geschrieben (eigener Schlüsseldienst
  für Köln und angrenzende Städte, führt Einsätze selbst aus, ohne Vermittlung; keine Quellenangabe,
  keine Rechtswörter, Ban-Listen und lint_copy sauber). **Koordinaten unverändert** (keine verlässliche
  Quelle für die neue Anschrift). `claimed` NICHT gesetzt (Korrektur, keine Beanspruchung). Build-CSV
  über `apply_exclusions.py` neu erzeugt (operative Spalten erhalten, schluesselfix ohne operative
  Werte); Ergebnis in Original-Spaltenreihenfolge geschrieben, damit der Commit ein Ein-Zeilen-Diff
  bleibt. Gebaut, auf main ausgeliefert (freigegeben), `check_live.py --expect-urls 2823` bestanden,
  Eintrags- und Kölner Stadtseite zeigen live die neue Anschrift. `kontakt.py` eingetragen (email).

- **2026-12-13** notify-worker um einen `email()`-Handler erweitert: eingehende Mails an info@ landen
  automatisch in KV `EINSENDUNGEN`, damit LeadHawk sie wie Formular-Einsendungen abholt. Ablauf:
  (1) **immer zuerst** `message.forward()` an die verifizierte Routing-Zieladresse (`NOTIFY_TO`,
  Gmail) — der Betreiber bekommt die Mail in jedem Fall; (2) danach mit `postal-mime` lesen und als
  `email:<zeit>:<zufall>` ablegen (Felder: from_name, from_email, to, subject, text als Klartext bzw.
  HTML→Text, max. 50 kB, date, message_id, references; Anhänge weggelassen; TTL 90 Tage wie die
  Formular-Einsendungen). KV-Fehler nur `console.error`, nie blockierend. **Nicht abgelegt** (nur
  weitergeleitet): eigene Domain, leerer Bounce-Absender, mailer-daemon/postmaster, Stripe,
  Healthchecks, Mails mit `Auto-Submitted`- oder `List-Id`-Header. Logs enthalten nie Adressen oder
  Inhalte. KV-Binding `EINSENDUNGEN` + `postal-mime` ergänzt, Worker ausgeliefert. Der Betreiber stellt
  die Email-Routing-Regel für info@ auf „An einen Worker senden" → `schluesseldienste-claim-notify`.

- **2026-12-13** `functions/api/stripe.ts`: Kündigungs- und Änderungsereignisse
  (`customer.subscription.deleted`/`.updated`) tragen jetzt dieselben Kernfelder in KV wie Buchungen —
  `email, eintrag_slug, firma, stadt, stufe`. `eintrag_slug/firma/stadt/stufe` kommen über
  `submap:<abo-id>`; die **E-Mail** zuerst aus der Zuordnung (submap trägt sie jetzt mit) und sonst über
  den **Stripe-Kunden** (`holeKunde`, braucht Pages-Secret `STRIPE_API_KEY`, eingeschränkt auf
  customers:read; der Kundenname dient als Firma-Rückfall). Fehlt die Zuordnung ganz, steht
  `zuordnung="unbekannt"` im Datensatz, damit LeadHawk das anzeigt. Hintergrund: ohne Adresse und Slug
  kann LeadHawk eine echte Kündigung nicht bearbeiten (kein Kontakt, kein Entfernen-Knopf). Gebaut,
  stripe.ts bundelt sauber, auf main ausgeliefert, `check_live.py --expect-urls 2823` bestanden,
  Webhook ohne Signatur weiterhin 400. Offen beim Betreiber: `STRIPE_API_KEY` als Pages-Secret setzen,
  damit bei Kündigungen bestehender Abos die E-Mail nachgeladen wird (neue Buchungen deckt die submap).

- **2026-12-13** `email()`-Handler end-to-end bestätigt: Testmail von einer **fremden** Adresse an info@
  erzeugt einen KV-`email:`-Schlüssel mit gefüllten Feldern (from_name, from_email, to, subject, text,
  date, message_id; references leer = kein Reply). Routing-Regel info@ steht auf „An einen Worker senden"
  → `schluesseldienste-claim-notify`. Hinweis: Testmails **vom Weiterleitungsziel selbst**
  (eigenes Gmail an info@, das wieder an dasselbe Gmail geht) behandelt Cloudflare als Schleife
  („Missing email"), Gmail blendet sie aus → keine Ablage; betrifft nur diese Absender=Ziel-Konstellation,
  keine echten Betriebsmails.

- **2026-12-16** Korrektur `schluesselfix-koeln` (Inhaberwunsch): „Schlüssel nachmachen" und
  „Tresoröffnung" werden nicht angeboten. In `03-listings-enriched.csv` die beiden Merkmale
  `schluessel_nachmachen` und `tresoroeffnung` auf `false` gesetzt (negative Angabe, nicht „keine
  Angabe"), nur diese zwei Zellen. Beschreibung unverändert (erwähnt keine der beiden Leistungen).
  Build-`listings.csv` über `apply_exclusions.py` (gegen eine Kopie der Build-CSV, Guard bestanden)
  neu erzeugt und in der Original-Spaltenreihenfolge zurückgeschrieben → Diff genau zwei Zellen einer
  Zeile. Eintragsseite zeigt beide Leistungen nicht mehr (0×), Anschrift weiter Helmholtzstraße 49.
  `/leistungen/tresoroeffnung/` 345 → 344; „Schlüssel nachmachen" hat keine eigene Leistungsseite.
  Gebaut, auf main ausgeliefert, `check_live --expect-urls 2823` bestanden, live gegengeprüft.

- **2026-12-17** Erster Festpreis-Garantie-Antrag (`schluesseldienst-schnell-rein-muelheim-an-der-ruhr`,
  Schlüsseldienst Schnell-Rein, Mülheim a. d. Ruhr). **Nicht erteilt** — nur geprüft und vorbereitet.
  Voraussetzungen soweit lesbar erfüllt: Telefon Eintrag = Antrag (`+4917631132265`), 122 Bewertungen
  Schnitt 5,0 (≥4,0), Impressum bestätigt Firma/Anschrift (Bottenbruch 103, 45475 Mülheim)/Inhaberin
  Rezarta Islami, Anrufannahme direkt am Betrieb (kein Callcenter), Serviceversprechen unterschrieben,
  Gewerbeanmeldung. Offen: Anruf vor Erteilung, Material-/Zylinderpreise (Betrieb muss 50 €/5 €
  bestätigen), Nacht-Zuschlag (Entwurf 40 € zu niedrig → 50 €, sonst läge die Garantie unter dem
  Wochenend-/Feiertagspreis 129 €), Grundpreis-Zeitfenster (79 € ab 07:00 werktags), Abgrenzung
  „abgeschlossene Tür ab 149 €", Siegel-Einbindung (Voraussetzung 7). Korrekturwunsch umgesetzt:
  Merkmal `autoschluessel` → `false` und „Auto-" aus der Beschreibung gestrichen (keine andere Angabe),
  Build-CSV über `apply_exclusions.py` in Original-Spaltenreihenfolge → Diff genau eine Zeile (zwei
  Zellen). Eintragsseite ohne Autoschlüssel/„Auto-", Anschrift unverändert, `/leistungen/autoschluessel/`
  844 → 843. Gebaut, auf main ausgeliefert, `check_live --expect-urls 2823` bestanden, live gegengeprüft.

- 2026-12-17 — Festpreis-Garantie automatisiert (freigegebene Regeln A+B aus siegel-programm.md).
  **Regel A** (Voraussetzung 7 neu): Garantie wird nach Bestätigung der Preise erteilt, Siegel danach
  innerhalb von 14 Tagen eingebunden; nach 14 Tagen Erinnerung, nach 21 Tagen Entzug vorgeschlagen
  (nie automatisch). **Regel B**: kein Pflicht-Anruf mehr — Telefon/Impressum/Bewertungen automatisch,
  Preise schriftlich; auf `/festpreis-garantie/` und dem Antrag „wir rufen einmal an" → „bei Rückfragen
  melden wir uns" (gebaut, lint `--erlaube-rechtswoerter` bestanden, auf main ausgeliefert, check_live
  2823, live gegengeprüft). Gebaut: (1) `garantie.py --erteilen` ohne `--siegel-url` erlaubt, wenn
  `--frist-siegel [TAGE]` (Standard 14) gesetzt ist → Spalte `garantie_siegel_frist` (Datum), in
  `_listings_guard.PROTECTED`; Alt-Ausnahme eigener Betriebe bleibt. (2) `garantie_vorpruefung.py` (neu):
  liest neue `garantie:`-Anträge aus KV, prüft Telefon/Bewertungen/Impressum/Anrufannahme, schlägt die
  sechs Preisfelder + offene Ja/Nein-Fragen vor, schreibt `garantie-pruefung:<antrags-key>` (JSON); eigener
  systemd-Timer alle 5 Min. Am echten Schnell-Rein-Antrag geprüft (alle 4 Voraussetzungen erfüllt, 7 Fragen).
  (3) `freigabe_worker.py` erweitert: Aufträge `garantie-freigabe:<key>` (slug + sechs Preise) → `garantie.py
  --erteilen … --frist-siegel 14 --bestaetigt`, baut/liefert aus/check_live, schreibt `ergebnis:<key>`
  (status, eintrag_url, live_geprueft, siegel_code = HTML aus `--siegel`); `--probe` gegen die Vorschau.
  (4) `siegel_pruefen.py` erweitert: für Garantie-Betriebe mit Frist (noch ohne `garantie_siegel_url`) die
  Website durchsuchen (Startseite + Unterseiten, höchstens 20 Abrufe) nach dem Eintrags-Link; gefunden →
  `garantie_siegel_url` per `garantie.py --aendern --kein-bauen` (kein Neubau) + KV `siegel:<slug>=gefunden`;
  sonst nach Frist `siegel:<slug>=offen|erinnerung|entzug_vorschlag`, nie selbst entzogen; Timer jetzt täglich.
  wiki/konventionen.md und AGB NICHT geändert — zwei Widersprüche zu konventionen.md nur gemeldet
  (Z. 166–167 Pflicht-Anruf; Z. 182–185 „ohne eingebundenes Siegel keine Erteilung").

- 2026-12-17 — Festpreis-Garantie, Nachtrag. (a) `garantie_vorpruefung.py`: Preisvorschlag übernimmt
  nicht mehr blind die Formularwerte — Regel „angezeigte Garantie nie unter dem echten Preis" wird
  angewandt: `nacht_vorschlag = max(nacht, abend)` (Nachtfenster 0–7 Uhr gilt auch am Wochenende). Weicht
  der Vorschlag vom Formular ab, wird die konkrete Rückfrage automatisch vorangestellt; fehlende
  Zylinderpreise bleiben leer (Pflichtfrage). Schnell-Rein-Satz `garantie-pruefung:` neu geschrieben
  (nacht 40 → 50). (b) `freigabe_worker.py` lehnt `garantie-freigabe` mit nacht < abend ab (Grund genannt);
  `garantie.py --erteilen` bricht bei nacht < abend ab (zweite Sicherung). (c) konventionen.md: die beiden
  freigegebenen Stellen an die neuen Regeln angepasst (Z. 166–167 kein Pflicht-Anruf; Z. 182–185 Erteilung
  nach schriftlicher Preisbestätigung, Siegel binnen 14 Tagen, Erinnerung nach 14, Entzugsvorschlag nach 21,
  nie automatisch), sonst nichts geändert. (d) systemd-Timer installiert und aktiviert: garantie-vorpruefung
  (alle 5 Min), siegel-pruefen auf täglich umgestellt.

- 2026-12-17 — Festpreis-Garantie vereinfacht (freigegeben): der Betrieb nennt seine Türöffnungspreise
  in SEINEN eigenen Zeitfenstern, wir zeigen sie genau so an. Keine festen Fenster (7–20/abends/nachts),
  keine Zuschläge, keine „nicht addiert"-Regel, keine Uhrzeiten-Rückfragen. Pflicht: ≥1 Türöffnungspreis
  mit Zeitangabe, Anfahrt (0 = enthalten), Versprechen „Rechnung nie über dem genannten Preis", Impressum/
  Telefon/Bewertungen (automatische Vorprüfung), Siegel binnen 14 Tagen. Freiwillig: abgeschlossene Tür,
  Material (nur anzeigen, wenn genannt). Die nacht≥abend-Regel und die Zylinder-Pflicht sind entfernt.
  Umsetzung: (1) neue geschützte Spalten `garantie_stufen` (JSON [{zeit,preis}], 1–4) und
  `garantie_abgeschlossen`; `garantie_tag` bleibt als niedrigster Preis (Karte/Siegel), alte Zuschlagspalten
  stillgelegt. `garantie.py --erteilen/--aendern --stufen '<JSON>' --anfahrt [--abgeschlossen --zylinder
  --zylinder5mm]`. `_listings_guard.PROTECTED` erweitert. (2) 18 Bestandsbetriebe automatisch nach
  `garantie_stufen` überführt (alte Fenster als Text: werktags 7–20 = tag, abends = tag+30, nachts = tag+40),
  guard-sicher (abend/nacht nicht geleert), Anzeige vorher/nachher gleichwertig geprüft. (3) Datenlayer
  (load.mjs) + Garantie.astro auf Stufen umgestellt, „Zuschläge werden nicht addiert" und feste Fenster raus,
  „Der Betrieb berechnet nie mehr als hier genannt." (4) Antragsformular: 1–4 „Zeitraum + Preis", Anfahrt,
  optional abgeschlossene Tür + Material; claim.ts-Feldwhitelist (stufe{1..4}_zeit/_preis, garantie_abgeschlossen)
  angepasst; Serviceversprechen auf das neue Versprechen reduziert. (5) garantie_vorpruefung + freigabe_worker
  auf Stufen umgestellt (freigabe_worker lehnt leere Stufen/fehlende Anfahrt ab). Schnell-Rein-Vorprüfung neu
  geschrieben (Mo–Fr 8–20 79 €, Mo–Fr 20–8 119 €, Sa/So/Feiertag 129 €, abgeschlossen 149 €, Anfahrt 0,
  Material leer, 0 Fragen) — nicht erteilt. (6) siegel-programm.md und konventionen.md (Garantie-Abschnitte,
  freigegeben) angepasst; AGB nicht betroffen. Gebaut (4627 Seiten), festpreis + antrag lint BESTANDEN,
  auf main ausgeliefert, check_live 2823 bestanden, live gegengeprüft.

- 2026-12-17 — CLAUDE.md an das neue Garantie-Modell angepasst (nur Garantie-Stellen: Preisspalten
  `garantie_stufen`/`garantie_abgeschlossen` statt Grundpreis+Zuschläge, Erteilen-Befehl `--stufen`/`--anfahrt`,
  Siegel-Frist/`--frist-siegel`, kein Pflicht-Anruf, operative Spaltenliste). Schnell-Rein (Schlüsseldienst
  Schnell-Rein, Mülheim an der Ruhr) Festpreis-Garantie 2026 ERTEILT: Türöffnung Mo–Fr 8–20 79 €,
  Mo–Fr 20–8 119 €, Sa/So/Feiertag 129 €, abgeschlossene Tür ab 149 €, Anfahrt 0 €, Material offen; Siegel-Frist
  bis 2026-12-31. Gebaut, auf main ausgeliefert, check_live 2823 bestanden. Live gegengeprüft: Eintragsseite,
  Mülheimer Stadtkarte „Türöffnung ab 79 €", Siegel /siegel/<slug>.webp + .png (HTTP 200, farbig/gültig, 10,5 %
  Farbanteil). Glückwunschmail als Text an den Betreiber ausgegeben (LeadHawk-Versand).

- 2026-12-17 — Schlüsselfix Köln (schluesselfix-koeln) Festpreis-Garantie 2026 ERTEILT (Preise per Mail,
  Zusage „nicht mehr als den genannten Festpreis", Impressum am 13.12. geprüft): Türöffnung Mo–Fr 6–22 Uhr
  (außer Feiertage) 94 €, Nachts/Wochenende/Feiertage 169 €, Anfahrt 0 €; Fräseinsatz (30 €, nur nach
  Zustimmung) NICHT als Feld — fällt unter „Sonderfälle vor Arbeitsbeginn beziffert"; Siegel-Frist bis
  2026-12-31. Gebaut, auf main ausgeliefert, check_live 2823 bestanden. Live gegengeprüft: beide Preise +
  „Anfahrt im Preis enthalten", Kölner Stadtkarte „Türöffnung ab 94 €", Website-Link (schluesselfix.de)
  sichtbar, Siegel webp/png HTTP 200 farbig/gültig. kontakt.py eintragen (email, „Garantie erteilt, Preise
  per Mail").

- 2026-12-17 — Siegel-Auslieferung verbessert. (1) Cache: `/siegel/*` von 1 Tag auf **1 Stunde**
  (`public/_headers`) gesenkt; `garantie.py` leert nach jedem Erteilen/Ändern/Entziehen zusätzlich den
  Cloudflare-Cache der beiden Siegel-URLs des Betriebs (Zone-Lookup + purge_cache, nicht fatal).
  **Der Deploy-Token darf das NICHT** (Fehler 10000): fehlende Berechtigung »Zone → Cache Purge«;
  bis ein Token mit dieser Berechtigung in `secrets/.../cache-purge.txt` liegt, greift nur die kurze
  Laufzeit. **Zusätzlich** überschreibt eine Zone-Einstellung „Browser Cache TTL = 4 Stunden" das
  `_headers`-max-age (Origin liefert 14400 statt 3600); um ≤1 h wirklich durchzusetzen, muss der
  Betreiber im Cloudflare-Dashboard (Caching → Configuration) Browser Cache TTL auf „Respect Existing
  Headers" bzw. 1 Stunde stellen (Token darf Zone-Settings auch nicht lesen/ändern). (2) Grau nur nach
  echtem Entzug: neue Siegel-Variante **Platzhalter** „in Prüfung" (neutral, ohne Gültigkeitsaussage);
  Betriebe ohne je erteilte Garantie zeigen jetzt diesen Platzhalter statt „nicht mehr gültig". Grau
  („nicht mehr gültig") nur noch, wenn im `garantie-hauptbuch.csv` ein „entzogen" steht
  (`entzogeneSlugs()` in load.mjs, gelesen von den Siegel-Endpunkten). `garantie.py --siegel` (Vorschau)
  nennt vor der Erteilung den Platzhalter statt des grauen Siegels. Generator um die Platzhalter-Variante
  erweitert (parametrisiertes Band, opentype.js-Abwärtskompatibilität). Gebaut, drei Zustände lokal
  verifiziert (Köln/Schnell-Rein = farbig, Entzug-Testfall = grau, Normaleintrag = Platzhalter), auf main
  ausgeliefert, check_live 2823 bestanden; Origin liefert für Köln und Schnell-Rein farbig (md5 = siegel.*).

- 2026-12-18 — Neue Regel (freigegeben): Der Website-Link eines Garantie-Betriebs OHNE bezahlten Platz
  hängt am eingebundenen Siegel. (1) Neue geschützte Spalte `garantie_siegel_status`
  (gefunden | fehlt | unerreichbar:<n>), nur über `garantie.py --siegel-status` durch die Sperre
  gesetzt; in PROTECTED aufgenommen. (2) Datenlayer `load.mjs` → `garantieLinkSichtbar`: Link sichtbar,
  solange Schonfrist (`garantie_siegel_frist`, 14 Tage) läuft ODER Status `gefunden`; pausiert bei
  abgelaufener Frist ohne Siegel oder `fehlt`, bei `unerreichbar:<n>` erst ab n≥3; Altbestand (ohne
  URL/Frist) und `link_follow` ausgenommen, bezahlte Plätze behalten den Link. `websiteRel` entsprechend
  umgestellt. (3) `siegel_pruefen.py`: setzt den Status täglich per `garantie.py --siegel-status`
  (Tage-in-Folge-Zähler bei unerreichbar), spiegelt die Sichtbarkeitsregel (`link_sichtbar_*`), schreibt
  `link_sichtbar` in KV `siegel:<slug>`, und baut/liefert/prüft GENAU EINMAL, wenn sich die Sichtbarkeit
  für mindestens einen Betrieb ändert (Snapshot `output/<slug>/siegel-link-stand.json`, gitignoriert);
  Timer-Lauf jetzt als „baut bei Änderung" dokumentiert (täglich). (4) `/festpreis-garantie/`: Satz
  ergänzt, dass der Garantie-Link am Siegel hängt und nach 14 Tagen ohne Siegel pausiert; lint BESTANDEN
  (--erlaube-rechtswoerter). (5) Getestet mit CSV-Kopie: Frist abgelaufen ohne Siegel → Link weg; Siegel
  gefunden → da; Altbestand/Premium unverändert; Schnell-Rein und Schlüsselfix (Frist läuft) → da;
  unerreichbar:2 → da, :3 → weg (10/10). Python-Spiegel paritätisch (8/8). Gebaut, auf main ausgeliefert,
  check_live 2823 bestanden, Live-Links bei Köln/Schnell-Rein vorhanden. siegel-programm.md, konventionen.md
  und CLAUDE.md an den Garantie-/Siegel-Stellen angepasst.

- 2026-12-18 — siegel_pruefen.py im systemd-Timer mit Cloudflare-Token ausgestattet: liest den
  Deploy-Token jetzt selbst aus cloudflare.txt (wie freigabe_worker, CF_TOKEN) und legt ihn für
  wrangler in die Umgebung — der Einmal-Deploy bei Sichtbarkeitsänderung funktioniert damit auch im
  Timer ohne Login-Shell (Service-Unit unverändert). Scheitert Build/Deploy/check_live, kommt eine
  Fehlermail über /api/notify (neue wiederverwendbare notify_mail() in freigabe_worker, von
  notify_fehler mitbenutzt); Snapshot wird dann NICHT fortgeschrieben, der nächste Lauf wiederholt.
  Echter Lauf über `systemctl --user start siegel-pruefen.service`: 20 Garantie-Betriebe (2 mit Frist,
  18 Altbestand), Erstlauf → Snapshot leer → einmal gebaut/ausgeliefert, check_live 2823 bestanden,
  siegel-link-stand.json geschrieben (gitignoriert).

- 2026-12-18 — Schlüsselfix Köln (schluesselfix-koeln): zwei Inhaberwünsche umgesetzt. (1) Neue
  Preiszeile für ALLE Garantie-Betriebe in Garantie.astro: Eintragsseite oben „Türöffnung ab
  <tag> € · inkl. Anfahrt und MwSt." (Anfahrt nur bei garantie_anfahrt=0, MwSt immer, da das
  Formular Endpreise verlangt); Stadtkarte kompakt „· inkl. Anfahrt" (Platz). Die Preistabelle
  bleibt. (2) Beschreibung nach Inhaberwunsch neu in Verzeichnis-Stimme (3. Person, keine „wir",
  keine Quelle), drei Absätze, lint_copy bestanden; Merkmale schliessanlagen/einbruchschutz/
  gewerblich_objektbetreuung auf wahr (Text stützt sie), Tresoröffnung/Schlüssel-nachmachen
  bleiben falsch. Beschreibung+Merkmale chirurgisch in enriched UND Build-CSV (apply_exclusions
  hätte alle Spalten umsortiert → Original-Reihenfolge erhalten). (3) claimed=true via
  beanspruchung.py. Gebaut, ausgeliefert, check_live + Live-Prüfung (Eintrag, Köln- und Mülheim-
  Stadtkarte, Siegel farbig) bestanden. Öffnungszeiten unverändert.

- 2026-12-19 — KV-list-Sparmodus (Free-Tier-Limit 1000 list/Tag war überschritten). Gemeinsame
  Signal-Schlüssel in KV EINSENDUNGEN (Wert = ISO-Zeit, kein TTL): signal:eingang (jeder neue
  Eingang), signal:freigabe (setzt LeadHawk beim Schreiben von freigabe:/garantie-freigabe:),
  signal:ergebnis (dieser Server beim Schreiben von ergebnis:/garantie-pruefung:/siegel:/fehler:).
  Schreibende Stellen setzen das Signal direkt nach dem put, best effort (nie den Hauptvorgang
  abbrechen): functions/api/claim.ts + stripe.ts und der email()-Handler des notify-worker →
  signal:eingang; freigabe_worker.py, garantie_vorpruefung.py, siegel_pruefen.py → signal:ergebnis.
  Lesende Zeitpläne (freigabe_worker, garantie_vorpruefung): je Lauf nur ein GET auf das Signal,
  Vergleich mit lokalem Stand (output/<slug>/kv-stand.json, gitignoriert, flock), list NUR bei
  Änderung — dann EIN list-Durchlauf, im Speicher nach Präfix aufgeteilt; lokaler Wert erst NACH
  erfolgreicher Verarbeitung fortgeschrieben. Sicherheitsnetz: der erste Lauf nach 03:30 listet
  einmal täglich voll, auch ohne Signal (Timer bleiben bei 5 min; nur die Signal-Prüfung ist neu).
  HTTP 429 der KV → notify_mail höchstens einmal/Tag plus Entwarnung, sobald es wieder geht.
  list-Vorgänge/Tag dieses Servers: vorher ≈ 864 (freigabe 288×2 + vorpruefung 288×1), nachher
  Grundlast 2/Tag (je ein Sicherheitsnetz) plus einer je Ereignis — ruhiger Tag 2, Zielmarke < 50
  sicher eingehalten. Test bestanden: Lauf ohne Signal macht keinen list; Testformular setzt
  signal:eingang → nächster Lauf listet und prüft; danach wieder kein list. Site + notify-worker
  ausgeliefert, check_live bestanden. ACHTUNG: LeadHawk muss signal:freigabe setzen, sonst werden
  Freigaben nur vom täglichen Sicherheitsnetz abgeholt (Latenz bis zu einem Tag).

- 2026-12-19 — Betrieb: Der tägliche siegel_pruefen-Timer hat das Garantie-Siegel von Schlüsselfix
  Köln auf deren Website gefunden (schluesselfix.de/schluesseldienst-kosten) und automatisch
  garantie_siegel_url sowie garantie_siegel_status=gefunden gesetzt (Hauptbuch-Zeile „geaendert";
  die geschützte Spalte garantie_siegel_status wird dadurch erstmals in der Build-CSV angelegt,
  daher der große, einmalige Spalten-Diff). Keine inhaltliche Änderung an anderen Einträgen.

- 2026-12-20 — Korrekturwunsch Schlüsseldienst Meisterwerk Geldern: Die Filiale Geldern bietet
  keinen Notdienst (der 24-h-Notdienst kommt nur aus Mülheim an der Ruhr). notdienst_24h auf
  „false" gesetzt (ausdrückliche Verneinung) und die Notdienst-Hinweise neutral aus der
  Beschreibung entfernt (3. Person, lint_copy bestanden); sonst unverändert — chirurgisch in
  Build- und enriched-CSV, Original-Spaltenreihenfolge, CRLF. Geldern erscheint nicht mehr auf
  /leistungen/notdienst/ (numberOfItems 1454, = CSV-Zähler). Mülheim-Meisterwerk
  (schluesseldienst-meisterwerk-muelheim-an-der-ruhr) trägt notdienst_24h=true — NICHT geändert,
  nur berichtet (auch Duisburg-Forum trägt true). Gebaut, ausgeliefert, check_live bestanden.
  (Mit ausgeliefert: eine bereits vom täglichen siegel_pruefen-Timer gesetzte Statusänderung
  schluesselfix-koeln garantie_siegel_status gefunden→fehlt — Link bleibt via Frist bis 31.12.
  sichtbar; keine inhaltliche Änderung meinerseits.)

- 2026-12-20 — Siegel-Regel korrigiert: Maßgeblich ist der LINK auf die Eintragsseite, das
  Siegel-Bild ist nur ein Hinweis. (a) Bug behoben — garantieLinkSichtbar() in load.mjs blendete
  bei Status „fehlt" den Link SOFORT aus, auch während der Schonfrist. Neu: während der Schonfrist
  (garantie_siegel_frist, 14 Tage) ist der Link IMMER sichtbar, auch bei „fehlt"; erst nach
  Fristablauf entscheidet der Status. (b) Status-Logik in siegel_pruefen.py: „gefunden", sobald der
  Link auf die Eintragsseite steht (Bild egal); fehlt das Bild, nur KV siegel:<slug> hat_bild=false;
  „fehlt" nur, wenn der Link fehlt. load.mjs und siegel_pruefen.py (link_sichtbar_garantie)
  spiegeln sich, Parität über 10 Testfälle geprüft (JS↔Python, inkl. CSV-Fälle). (c) Schlüsselfix
  Köln: deren Seite verlinkt korrekt auf die Eintragsseite, bindet das Siegelbild aber selbst
  gehostet unter /siegel/schluesselfix-koeln-2026.png ein (nicht unser zentrales /siegel/<slug>.*),
  darum wurde das Bild nicht erkannt. Status neu via echtem Prüflauf → „gefunden" (hat_bild=false
  als Hinweis). Live gegengeprüft: Website-Link wieder sichtbar. siegel-programm.md, konventionen.md
  und CLAUDE.md angepasst. Gebaut, ausgeliefert, check_live bestanden.

- 2026-12-21 — ikeytz Schlüsseldienst Ludwigsburg: Formular-Beanspruchung geprüft und gesetzt.
  Impressum (ikeytz.com) nennt Mahmud Reza Kashani (Einzelunternehmer, „ikeytz – Schlüsseldienst
  Ludwigsburg"), Adresse Adalbert-Stifter-Str. 14, 71638 Ludwigsburg, Gewerbeanmeldung GewA1
  26-06426 (Stadt Ludwigsburg), Festnetz mit Ludwigsburger Vorwahl → echter Ortsbezug, kein
  Callcenter. claimed=true (beanspruchung.py). Hauptnummer (phone) chirurgisch von der Mobilnummer
  auf das Festnetz +49 7141 6964912 umgestellt (beide CSVs, Spaltenreihenfolge/CRLF unverändert);
  Mobil 0155 67688091 nicht eingetragen, da der Datenlayer kein Zweitnummern-Feld hat (nur r.phone);
  Fax ausgelassen. Build/Deploy/Live: Eintrag nun indexiert (Sitemap 2823→2824), Telefon live im
  Format und in JSON-LD (E.164), Badge „Vom Inhaber bestätigt". Festpreis-Garantie nur vorbereitet,
  NICHT erteilt (Preise aus /preise übersetzt; offene Fragen MwSt-Kleinunternehmer, Tagesfenster,
  Material).

- 2026-12-21 — Kleinunternehmer-Preiszeile (für alle Garantie-Betriebe): neues optionales Feld
  garantie_kleinunternehmer (true/leer), gesetzt nur über garantie.py --kleinunternehmer beim
  Erteilen/Ändern, in PROTECTED (_listings_guard.py). Ist es gesetzt, zeigt die Preiszeile auf
  Eintragsseite und Stadtkarte „Endpreis" statt „inkl. MwSt." (z. B. „Türöffnung ab 94 € · Endpreis
  inkl. Anfahrt") plus auf der Eintragsseite den Hinweis „Kleinunternehmer, keine Umsatzsteuer
  (§ 19 UStG)". Ohne Feld bleibt alles wie bisher. load.mjs (garantie.kleinunternehmer) und
  Garantie.astro angepasst, siegel-programm.md und CLAUDE.md ergänzt. Test auf CSV-Kopie
  (Schlüsselfix testweise klein=true → „Endpreis", kein „inkl. MwSt."); echter Build ohne Flag
  unverändert („inkl. Anfahrt und MwSt."), gebaut/deployt/check_live, Schlüsselfix live unverändert.

- 2026-12-21 — Festpreis-Garantie 2026 an ikeytz Schlüsseldienst Ludwigsburg erteilt (nach
  Bestätigung des Betriebs). Vier Zeitfenster exakt wie angegeben (Tür zugefallen 99/149 €, Tür
  abgeschlossen 129/179 €, Mo–Fr 8:00–17:59 vs. abends/nachts/WE/Feiertag), Anfahrt inklusive,
  --kleinunternehmer (Preiszeile „Endpreis", §19-Hinweis). Kein --abgeschlossen (bewusst, sonst
  entstünde eine „ab 129 €"-Zeile). Siegel-Frist bis 2027-01-04. Dadurch erstmals Spalte
  garantie_kleinunternehmer in der Build-CSV angelegt. Gebaut/deployt/check_live, live geprüft:
  vier Preise ohne „ab", Kurzzeile „ab 99 €", §19-Hinweis. Anmerkung: alle vier Stufen stehen unter
  der generischen Gruppenüberschrift „Türöffnung" (die Zeilen selbst unterscheiden zugefallen/
  abgeschlossen) — Format für andere Betriebe unverändert gelassen.

- 2026-12-22 — Schlüsseldienst Bahnhof Altona (Hamburg): Formular-Beanspruchung geprüft und
  korrigiert. Impressum (schlüsseldienst-altona.de) und fensterbringer.de nennen dieselbe
  Fensterbringer GmbH, Schnackenburgallee 7A, 22525 Hamburg, HRB 178302 (AG Hamburg), GF Sinan
  Gökce, USt DE326387225 — Absender-Domain passt zum Betreiber, Sitz Hamburg, kein Callcenter,
  keine weiteren Einträge bei uns. claimed=true. Name → „Schlüsseldienst Hamburg (Fensterbringer
  GmbH)". Betrieb jetzt mobil (area_service=true → „Betrieb ohne Ladengeschäft, im Einsatz in
  Hamburg", Schema ohne streetAddress, kein Routen-Link); Straße, Adresse und Öffnungszeiten
  geleert; Stadt Hamburg bleibt. Merkmale: schluessel_nachmachen=false, ladengeschaeft=false,
  schlossaustausch (Zylindertausch)=true (Website belegt), notdienst_24h/tueroeffnung bleiben true.
  Beschreibung in Verzeichnisstimme neu (mobil, Türöffnung 24h, Zylindertausch; lint bestanden).
  Gebaut/deployt/check_live, live geprüft. Offen gemeldet (nicht geändert): schliessanlagen,
  einbruchschutz, gewerblich_objektbetreuung stehen noch aus der alten Laden-/Fachberatungszeit auf
  true, die korrigierte mobile Website belegt sie nicht mehr — Entscheidung beim Betreiber.

- 2026-12-22 — Schlüsseldienst Hamburg (Fensterbringer GmbH): Altmerkmale entfernt (nach Freigabe).
  schliessanlagen, einbruchschutz und gewerblich_objektbetreuung auf false (von der korrigierten
  mobilen Website nicht mehr belegt); Beschreibung entschärft (keine Einbruch-/Schließanlagen-/
  Objekt-Formulierung mehr, lint bestanden). PLZ auf 22525 (Firmensitz) angeglichen. Chirurgisch in
  Build- und enriched-CSV, Spaltenreihenfolge/CRLF unverändert. Gebaut/deployt/check_live, live
  geprüft: Kachel zeigt nur noch Schlüsseldienst, 24-Stunden-Notdienst, Türöffnung, Schloss
  austauschen, Festpreis genannt; Schema-PLZ 22525.

- 2026-12-23 — Garantie-Kurzzeile, Zylindertausch-Feld, ikeytz-Bewertungen (drei Punkte,
  freigegeben). (1) Kurzzeile für ALLE Garantie-Betriebe ohne „ab": günstigster Festpreis mit
  seinem Zeitfenster aus garantie_stufen (load.mjs: garantie.tagZeit; Garantie.astro: Eintrag
  „Türöffnung <tag> € · <zeit> · <suffix>", Stadtkarte kompakt, zu langes Zeitfenster → „Festpreis";
  search-index.json.ts + public/search.js: neues Feld gz, „ab" entfernt). Siegel-Bilder tragen
  keinen Preis (generische vorlage.png), daher dort nichts zu ändern. Betriebs-eigene „ab"-Texte in
  Beschreibungen bleiben. (2) Neues optionales Feld garantie_zylindertausch (Arbeit als Festpreis,
  Material je nach Zylinder) — garantie.py --zylindertausch (erteilen/ändern), PROTECTED,
  garantie_vorpruefung, claim.ts, Antragsformular, Garantie.astro-Zeile. (3) ikeytz: DataForSEO
  My-Business-Info (CID 9058353633383394082, ~0,02 $) → rating 5, reviews 6 (Name/Adresse/Telefon
  abgeglichen), nur rating/reviews in Build- und enriched-CSV übernommen; --zylindertausch 49 gesetzt.
  Doku (CLAUDE.md, konventionen.md, siegel-programm.md) nur in diesen Punkten. Gebaut/deployt/
  check_live (2824), live geprüft bei ikeytz, Schlüsselfix, Schnell-Rein (Eintrag + Stadtseite),
  Ludwigsburg-Stadtseite mit 5,0/6. Garantie-Seiten-Lint (--erlaube-rechtswoerter): festpreis-garantie/
  antrag/premium bestanden; /agb/ vorbestehend durchgefallen (nicht angefasst).

- 2026-12-23 — Layout-Fix Garantie-Eintragsseiten (nur CSS/Layout, keine Daten; freigegeben).
  Ursache: die lange, nicht umbrechende Zylindertausch-dd im gemeinsamen nowrap-Preisraster blähte die
  Preisspalte auf und sprengte die 300px-Seitenspalte (Überlauf über die Inhaltsbreite). (1) Zylindertausch
  aus dem Preisraster in eine eigene, voll umbrechende Zeile (.garantie-zyltausch) verschoben. (2)
  .garantie-preise auf grid-template-columns: minmax(0,1fr) auto (Beschreibung nimmt die Breite, Preis
  rechts, nowrap); dt umbrechbar. (3) Neuer Garantie-Modus „zeile": Eintrags-Kopfzeile unter dem Namen
  zeigt die volle Fassung mit Zeitfenster (mode=zeile), die verkürzte „Festpreis"-Fassung bleibt nur auf
  der Stadtkarte (mode=card). (4) .listing-side/.side-card min-width:0 + overflow-wrap gegen Überlauf.
  Geprüft (Playwright) bei 375/768/1024/1280 px an ikeytz (4 Stufen + Zylindertausch + Kleinunternehmer),
  Schlüsselfix, Schnell-Rein und einem Eintrag ohne Garantie: kein horizontaler Überlauf, Seitenspalte
  rückt unter 860px unter den Hauptinhalt. Gebaut/deployt/check_live (2824) bestanden.
