---
title: Festpreis-Garantie
type: framework
status: stable
updated: 2026-12-17
---

# Festpreis-Garantie

Diese Datei heißt weiter `siegel-programm.md`, weil das Programm bis zum 2026-11-03 so hieß und
jeder Wikilink `[[siegel-programm]]` halten soll; der Inhalt beschreibt die Festpreis-Garantie.

Die Festpreis-Garantie ist die eigene Auszeichnung des Verzeichnisses. Sie ersetzt die
englische „Verified"-Marke und ist der Grund, aus dem ein Betrieb anruft. Grundlage ist der
Abschnitt „Festpreis-Garantie" in [[konventionen]]; diese Seite ist die Ausführung. Der interne
Name des Programms ist „Garantie-Programm", der Antrag heißt „Garantie-Antrag", der Schnipsel
für die Website des Betriebs „Garantie-Nachweis".

## Warum eine Garantie und kein Zeichen

Ein Prüfzeichen beschreibt eine Eigenschaft des Betriebs. Eine Garantie ist ein Versprechen an
den Kunden, und nur das Zweite bringt dem Betrieb Kunden. Der Unterschied liegt in drei
Dingen, die ein einzelner Betrieb nicht nachbauen kann: Der Preis steht **öffentlich**, **vor
dem Anruf**, **bei einem Dritten**, und dieser Dritte nimmt ihn bei einem Verstoß wieder weg.
Ein Betrieb kann auf seiner eigenen Website jeden Preis nennen und morgen ändern; im
Verzeichnis steht der Preis bei jemandem, der nicht der Betrieb ist, und er verschwindet, sobald
eine Rechnung darüber liegt. Deshalb ist die Festpreis-Garantie das Verkaufsargument des
Betriebs und nicht nur ein Etikett des Verzeichnisses.

## Die drei Teile

Ohne einen davon ist die Garantie nur ein Etikett:

1. **Der Preis steht im Eintrag, bevor der Kunde anruft.** Jeder Betrieb mit Garantie nennt seine
   **Türöffnungspreise in seinen eigenen Zeitfenstern** (seit 2026-12-17): eine bis vier Zeilen
   `{zeit, preis}`, so wie der Betrieb tatsächlich abrechnet, z. B. „Mo–Fr 8–20 Uhr 79 €",
   „Mo–Fr 20–8 Uhr 119 €", „Sa, So, Feiertag 129 €". Wir zeigen sie genau so an, ohne Umrechnung
   und ohne feste Fenster. Keine Zuschläge mehr, keine „nicht addiert"-Regel, keine Rückfragen zu
   Uhrzeiten. Dazu kommt die **Anfahrt** in der eigenen Stadt (`0` = im Preis enthalten).
   **Freiwillig** nennt der Betrieb einen Ab-Preis für die **abgeschlossene Tür** und die
   **Materialpreise** (Standardzylinder, Aufschlag je 5 mm Mehrlänge); nur was genannt ist, wird
   angezeigt. Eine **defekte Tür** hat keinen Festpreis, sondern einen Ab-Preis, der vor
   Arbeitsbeginn beziffert wird. Spalten: `garantie_stufen` (JSON `[{"zeit":…,"preis":…}, …]`,
   1–4 Zeilen), `garantie_tag` (abgeleitet: der niedrigste Stufenpreis, für die Kurzzeile),
   `garantie_anfahrt`, optional `garantie_abgeschlossen`, `garantie_zylinder`,
   `garantie_zylinder_5mm`, `garantie_zylindertausch` (Zylindertausch in derselben Fahrt, die
   **Arbeit** als Festpreis; Material je nach Zylinder, vor dem Einbau genannt), als Euro-Beträge,
   ganze Zahl ohne Einheit; `garantie_anfahrt` = `0`
   heißt „im Preis enthalten". Die alten Zuschlagspalten `garantie_zuschlag_abend`/`_nacht` sind
   stillgelegt (neue Erteilungen leeren sie; der Datenlayer ignoriert sie, sobald `garantie_stufen`
   steht); `garantie_nacht` bleibt stillgelegt (der Build bricht bei gefüllter Zelle ab).
   Spalte `geprueft` = `true` heißt „Garantie aktiv", `geprueft_jahr` = Jahr der Prüfung. Die
   Spaltennamen bleiben aus Rücksicht auf den Code.
2. **Der Betrieb garantiert: Der genannte Preis ist der Rechnungspreis.** Das ist das
   unterschriebene Serviceversprechen. Die Garantie gibt der Betrieb, nicht der Herausgeber; der
   Herausgeber prüft die Voraussetzungen und überwacht die Einhaltung. Das steht so auf
   `/festpreis-garantie/`.
3. **Verstoß hat Folgen.** Rechnung über dem garantierten Preis → Kunde meldet es mit Rechnung
   → Herausgeber konfrontiert den Betrieb → Garantie entzogen, Preise aus dem Eintrag entfernt.
   Der Weg zur Meldung steht auf `/festpreis-garantie/` und im Eintrag.

## Warum das Material zwei feste Spalten hat, kein Freitext

`garantie_zylinder` und `garantie_zylinder_5mm` sind feste Zahlen, keine Freitext-Staffel, falls der
Betrieb das Material überhaupt nennt (seit 2026-12-17 freiwillig). Vergleichbarkeit ist der Zweck des
Verzeichnisses; Materialpreise lassen sich nur vergleichen, wenn alle Betriebe, die sie nennen, sie
gleich ausdrücken. Das Format „Standardzylinder + Aufschlag je 5 mm" ist deshalb vorgegeben, wer es
nicht nennt, zeigt es nicht. Die defekte und die abgeschlossene Tür bekommen keinen Zuschlag mehr: die
abgeschlossene Tür hat höchstens einen eigenen Ab-Preis (`garantie_abgeschlossen`, freiwillig), die
defekte Tür bleibt der „vor Arbeitsbeginn beziffert"-Fall des Serviceversprechens.

## Zwei Stufen, streng getrennt

| Stufe | Preis | Was sie bedeutet | Spalten in der CSV |
|---|---|---|---|
| **Festpreis-Garantie** | kostenlos | Der Betrieb hat die sieben Voraussetzungen erfüllt, seine Türöffnungspreise in eigenen Zeitfenstern und die Anfahrt verbindlich genannt (abgeschlossene Tür und Material freiwillig), das Serviceversprechen unterschrieben; das Garantie-Siegel wird innerhalb von 14 Tagen nach der Erteilung eingebunden (Frist, keine Vorbedingung mehr) | `geprueft` = `true`, `geprueft_jahr` = Jahr, `garantie_stufen`, `garantie_tag`, `garantie_anfahrt`, `garantie_abgeschlossen`, `garantie_zylinder`, `garantie_zylinder_5mm`, `garantie_siegel_url`, `garantie_siegel_frist`, `garantie_siegel_status`, optional `garantie_kleinunternehmer` |
| **Premium / Top-Platzierung** (Premium-Eintrag, Stadt-Premium, Top-Platzierung) | kostenpflichtig, siehe `templates/featured-tiers.md` | bessere Platzierung, Fotos, Website- und Profil-Link als bezahlt gekennzeichnet (`rel="sponsored"`) | `premium`, `featured`, `best_of_rank` |

**Die Garantie ist nicht kaufbar. Bezahlt wird nur Sichtbarkeit.** Dieser Satz steht wörtlich
auf `/festpreis-garantie/` und auf `/premium/`. Ein zahlender Betrieb ohne erfüllte
Voraussetzungen bekommt keine Garantie, ein Betrieb mit Garantie ohne Zahlung behält sie.

**Kleinunternehmer (§ 19 UStG).** Berechnet ein Garantie-Betrieb keine Umsatzsteuer, trägt er das
optionale Feld `garantie_kleinunternehmer` (gesetzt nur über `scripts/garantie.py --kleinunternehmer`
beim Erteilen oder Ändern, in `PROTECTED`). Dann zeigt die Preiszeile auf Eintragsseite und Stadtkarte
**„Endpreis" statt „inkl. MwSt."** (z. B. „Türöffnung 99 € · … · Endpreis inkl. Anfahrt"), auf der
Eintragsseite zusätzlich den Hinweis „Kleinunternehmer, keine Umsatzsteuer (§ 19 UStG)". Ohne das Feld
bleibt die Zeile unverändert („inkl. MwSt."). Die genannten Türöffnungspreise sind in beiden Fällen
Endpreise.

## Die sieben Voraussetzungen

Sie stehen vollständig und wörtlich auf `/festpreis-garantie/`. Eine Garantie, deren
Voraussetzungen nicht veröffentlicht sind, ist angreifbar; deshalb ist die Veröffentlichung
Pflicht und nicht Kür. Wortlaut wie in [[konventionen]]:

- vollständiges Impressum auf der eigenen Website
- eine Telefonnummer, unter der der Betrieb erreichbar ist; sie wird automatisch gegen den
  Eintrag geprüft (seit 2026-12-17 **kein Pflicht-Anruf mehr**), bei Rückfragen meldet sich der
  Herausgeber
- die Preise verbindlich genannt: mindestens ein Türöffnungspreis mit Zeitangabe, in den eigenen
  Zeitfenstern des Betriebs (1–4 Zeilen), und die Anfahrt in der eigenen Stadt (`0` = enthalten);
  freiwillig dazu ein Ab-Preis für die abgeschlossene Tür und die Materialpreise (Standardzylinder,
  Aufschlag je 5 mm Mehrlänge). Nur was genannt ist, wird angezeigt
- liegen mindestens 5 Google-Bewertungen vor, beträgt der Schnitt mindestens 4,0; liegen weniger
  oder keine vor, entscheiden die übrigen Voraussetzungen (die Garantie sagt etwas über
  Preissicherheit, nicht über Bekanntheit; eine Mindestzahl schlösse neue und profillose Betriebe
  aus, der Riegel nach unten bleibt)
- keine Weiterleitung an ein Callcenter ohne Ortsbezug
- unterschriebenes Serviceversprechen: die Rechnung fällt nie höher aus als der für die jeweilige
  Zeit genannte Türöffnungspreis; bei der abgeschlossenen Tür kommt nur das genannte Material dazu;
  defekte Türen und Sonderfälle werden vor Arbeitsbeginn beziffert; Rechnung mit vollständiger
  Firmenanschrift; zerstörungsfreie Öffnung als Standard
- das Garantie-Siegel sichtbar auf der eigenen Website eingebunden (der Garantie-Nachweis, das
  verlinkte Siegel, das auf die Eintragsseite führt). So steht die Garantie dort, wo der Kunde
  den Betrieb zuerst sieht, und führt zurück zu den öffentlich genannten Preisen. **Seit
  2026-12-17 ist das Siegel keine Vorbedingung mehr, sondern eine Frist:** Die Garantie wird nach
  der schriftlichen Bestätigung der Preise erteilt (`garantie.py --erteilen … --frist-siegel`,
  Standard 14 Tage; das Skript setzt dann `garantie_siegel_frist` auf das Fristdatum und erlaubt
  die Erteilung ohne `--siegel-url`). Das Siegel muss innerhalb von **14 Tagen** nach der Erteilung
  eingebunden sein. Nach 14 Tagen ohne Siegel: **Erinnerung**. Nach 21 Tagen ohne Siegel oder bei
  späterer Entfernung: der **Entzug wird vorgeschlagen, nie automatisch** (`siegel_pruefen.py`
  meldet `erinnerung` bzw. `entzug_vorschlag` in KV, entzieht aber nichts; der Entzug geht von Hand
  mit `garantie.py --entziehen`). Das ist sachlich die Einbindung des eigenen Garantie-Nachweises,
  kein Linktausch gegen eine Gegenleistung. **Eigene Betriebe** binden das Siegel höchstens auf
  **einer Unterseite** ein, nie seitenweit (etwa im Kopf- oder Fußbereich jeder Seite), damit kein
  verräterischer Footprint zwischen Verzeichnis und eigenen Websites entsteht ([[footprint-rules]]).

## Was die Garantie ausdrücklich nicht ist

Auf `/festpreis-garantie/` steht in eigenen Sätzen:

- Grundlage sind **Selbstauskunft des Betriebs** sowie die Prüfung von **Unterlagen und
  Website** durch den Herausgeber.
- Es gibt **keinen Test vor Ort**, keine Probeöffnung, keinen Testkauf.
- Sie trifft **keine Aussage über Bekanntheit oder Bewertungsmenge**. Ein Betrieb ohne oder mit
  wenigen Google-Bewertungen kann die Garantie führen, wenn er die übrigen Voraussetzungen
  erfüllt; die Garantie bewertet Preissicherheit, nicht Reichweite.
- **Die Garantie gibt der Betrieb**, nicht der Herausgeber. Der Herausgeber prüft die
  Voraussetzungen, veröffentlicht die Preise und entzieht die Garantie bei belegten Verstößen.
- Die Garantie trägt die **Jahreszahl**, gilt **ein Jahr** und muss jährlich erneuert werden.
- Sie wird **entzogen**, wenn ein belegter Verstoß eingeht (siehe unten).
- Sie ist keine Aussage einer amtlichen Stelle. Die Wörter „Innung", „Verband", „Kammer",
  „amtlich", „Verbraucherschutz" und „getestet" kommen in keinem sichtbaren Text vor
  ([[konventionen]], Sprache und Ton): sie würden den Eindruck erwecken, hinter der Garantie
  stehe eine Behörde oder eine Standesorganisation.
- Schlüsseldienst ist in Deutschland kein zulassungspflichtiges Handwerk. Die Garantie sagt
  nichts über eine Lizenz, eine Zulassung oder eine Zertifizierung aus, weil es solche in
  diesem Gewerbe nicht gibt. Die Wörter „lizenziert", „zugelassen" und „zertifiziert" sind
  verboten.

## Arbeitsablauf

1. **Antrag.** Der Betrieb füllt den Garantie-Antrag auf `/festpreis-garantie/antrag/` aus
   (`templates/claim-form.html`): Firmendaten, Website, Impressum, Telefonnummer,
   Google-Profil, **die Preise** – die Türöffnungspreise in den eigenen Zeitfenstern des Betriebs
   (1–4 Zeilen „Zeitraum + Preis", Feldnamen `stufe1_zeit`/`stufe1_preis` … `stufe4_…`) und die
   Anfahrt `garantie_anfahrt` (`0` = enthalten); freiwillig ein Ab-Preis für die abgeschlossene Tür
   (`garantie_abgeschlossen`) und das Material (`garantie_zylinder`, `garantie_zylinder_5mm`) –
   das Serviceversprechen zum Unterschreiben.
2. **Vorprüfung (automatisch).** `scripts/garantie_vorpruefung.py` (5-Minuten-Timer) prüft jeden
   neuen `garantie:`-Antrag aus KV: Telefon gegen den Eintrag, Bewertungen, Impressum (ein Abruf,
   eigener User-Agent), Anrufannahme und übernimmt die genannten Türöffnungspreise als
   `preis_vorschlag` (Stufen `{zeit, preis}`, `tag` = niedrigster Preis, Anfahrt, optional
   abgeschlossen/Material). Offene Fragen nur bei echten Lücken (keine Zeile, keine Anfahrt), keine
   Rückfragen zu Uhrzeiten mehr. Das Ergebnis steht als `garantie-pruefung:<antrags-key>` in KV.
   **Kein Pflicht-Anruf mehr** (seit 2026-12-17); die Preise bestätigt der Betrieb schriftlich, bei
   Rückfragen meldet sich der Herausgeber. Der Herausgeber liest die Vorprüfung, holt die
   Preisbestätigung ein und gibt dann frei; kein Skript entscheidet die Erteilung allein.
3. **Eintragen.** Bei Erfolg mit `scripts/garantie.py --erteilen --stufen '<JSON>' --anfahrt <n>`
   (optional `--abgeschlossen`, `--zylinder`, `--zylinder5mm`): Das Skript setzt in
   `site/src/data/listings.csv` `geprueft` = `true`, `geprueft_jahr` = Jahr der Prüfung,
   `garantie_stufen` (JSON), `garantie_tag` (abgeleitet als niedrigster Stufenpreis),
   `garantie_anfahrt`, optional `garantie_abgeschlossen`, `garantie_zylinder`,
   `garantie_zylinder_5mm`, leert die alten Zuschlagspalten und setzt – falls schon bekannt –
   `garantie_siegel_url` auf die mit `--siegel-url` genannte Seite. **Ohne `--siegel-url` erteilt das Skript nur mit
   `--frist-siegel` (Standard 14 Tage); es setzt dann `garantie_siegel_frist` auf das Fristdatum**
   und die Siegel-Einbindung wird per Frist nachgehalten (siehe Voraussetzung 7). Freigeschaltet
   wird per `garantie-freigabe:<key>` über `scripts/freigabe_worker.py`. Bei Misserfolg: nichts
   setzen und dem Betrieb schreiben, welche Voraussetzung fehlt.
4. **Neu bauen.** Gate 5 erneut laufen lassen ([[master-template]]: nie eine erzeugte Seite
   von Hand bearbeiten).
5. **Ausliefern.** Gate 6 beziehungsweise der Redeploy.

## Entzug

1. **Meldung.** Ein Kunde meldet eine Rechnung über dem garantierten Preis und legt die
   Rechnung bei. Ohne Rechnung gibt es keinen Entzug; eine Behauptung allein reicht nicht. Ein
   zweiter Entzugsgrund ist eine weggefallene Voraussetzung — insbesondere das von der eigenen
   Website entfernte Siegel (`scripts/siegel_pruefen.py` meldet es, entzieht aber nichts): Hier
   geht dem Entzug ein Hinweis an den Betrieb voraus.
2. **Konfrontation.** Der Herausgeber legt dem Betrieb die Rechnung vor und hört ihn an; beim
   entfernten Siegel weist er auf die fehlende Einbindung hin und setzt eine Frist.
3. **Entzug.** Bleibt der Verstoß belegt oder das Siegel nach dem Hinweis entfernt, wird die
   Garantie entzogen: `geprueft`, `geprueft_jahr`, `garantie_stufen`, `garantie_tag`,
   `garantie_abgeschlossen`, `garantie_anfahrt`, `garantie_zylinder`, `garantie_zylinder_5mm`,
   die alten Zuschlagspalten, `garantie_siegel_url` und `garantie_siegel_frist` werden geleert
   (`scripts/garantie.py --entziehen`).
4. **Preise raus.** Gate 5 erneut laufen lassen und ausliefern. Der Eintrag trägt wieder „Noch
   keine Festpreis-Garantie".

Der Weg zur Meldung steht auf `/festpreis-garantie/` und in jedem Eintrag mit Garantie.

## Jährliche Erneuerung

Die Garantie trägt die Jahreszahl und gilt ein Jahr. Einmal im Jahr werden alle Zeilen mit
`geprueft_jahr` aus dem Vorjahr durchgesehen, und jeder Betrieb wird angerufen: Gelten die
Preise noch, gilt das Serviceversprechen noch, hängt das Garantie-Siegel noch auf der Website?
Das ist ein Anrufgrund mit einem echten Anlass, und im selben Gespräch geht es um Sichtbarkeit.
Wer erneuert, bekommt das neue Jahr und gegebenenfalls neue Preise eingetragen; wer nicht
erneuert, verliert die Garantie, alle Garantiespalten (`geprueft`, `geprueft_jahr`,
`garantie_stufen`, `garantie_tag`, `garantie_anfahrt`, `garantie_abgeschlossen`, die zwei
Materialspalten und `garantie_siegel_url`) werden geleert und das Verzeichnis neu gebaut
([[refresh-and-upkeep]]).

## Der Verkaufsanlass

Jeder Eintrag zeigt eines von zwei Zeichen, immer, auf jeder Eintragsseite und auf jeder Karte
in der Stadtliste:

- mit Garantie: **„Festpreis-Garantie 2026"** mit ihren Preisen (die Türöffnungspreise je
  Zeitfenster, Anfahrt, optional abgeschlossene Tür, Material und Zylindertausch in derselben
  Fahrt), verlinkt auf `/festpreis-garantie/`; die **Kurzzeile** (Eintragsseite, Stadtkarte,
  Leistungsseiten) nennt den **günstigsten Festpreis mit seinem Zeitfenster, ohne „ab"**
  (z. B. „Festpreis-Garantie · Türöffnung 99 € · Tür zugefallen · Mo–Fr 8:00–17:59 Uhr"); ist das
  Zeitfenster für die Stadtkarte zu lang, steht dort nur „Festpreis". Der freiwillige Ab-Preis der
  abgeschlossenen Tür bleibt im Preisblock, gehört aber nicht zur Kurzzeile. Das Siegel-Bild trägt
  keinen Preis
- ohne Garantie: **„Noch keine Festpreis-Garantie"**, verlinkt auf
  `/festpreis-garantie/antrag/`

„Noch keine Festpreis-Garantie" ist der Grund für den Anruf und **darf nicht abgeschaltet
werden**. Kein Gate, keine Einstellung und kein Wunsch eines Betriebs entfernt dieses Zeichen.
Es ist sachlich richtig (der Betrieb hat keinen Antrag gestellt), es unterstellt dem Betrieb
nichts, und es ist der Einstieg in jedes Gespräch: der Betrieb kann es kostenlos loswerden,
indem er den Antrag stellt, und beim selben Anruf wird über Sichtbarkeit gesprochen.

Die Garantie verändert die Reihenfolge nicht: Sortierung bleibt bezahlte Plätze, dann
Bewertung ([[monetization-slots]]).

## Seiten und Adressen

| Seite | Adresse | Robots |
|---|---|---|
| Erklärung, Voraussetzungen und was die Garantie nicht ist | `/festpreis-garantie/` | indexiert |
| Garantie-Antrag | `/festpreis-garantie/antrag/` | `noindex` |
| Garantie-Siegel zum Einbinden, zentral je Eintrag | `/siegel/[slug].webp` | nicht in Sitemap |
| Garantie-Siegel, PNG-Rückfall (für `<picture>`) | `/siegel/[slug].png` | nicht in Sitemap |

`/festpreis-garantie/` ist die indexierte Seite des Programms: dort stehen die
Voraussetzungen, und dorthin verlinkt jedes Garantie-Zeichen. Das Antragsformular ist eine
Formularseite und startet wie alle Formular- und Pflichtseiten mit `noindex`, aus der Sitemap
heraus ([[launch-lean]]); erreichbar ist es über jeden Eintrag mit „Noch keine
Festpreis-Garantie" und über `/festpreis-garantie/`.

Das Garantie-Siegel wird als **zentral ausgeliefertes Bild** weitergegeben (wie bei ProvenExpert),
nicht mehr als Inline-HTML: der Betrieb bindet eine feste Adresse `/siegel/<slug>.webp` (mit
PNG-Rückfall `/siegel/<slug>.png`) als verlinktes Bild ein, das Verzeichnis entscheidet beim Ausliefern
die Variante: erteilte Garantie → gültig (farbig); **echter Entzug** (ein „entzogen“ im
`garantie-hauptbuch.csv`) → grau „nicht mehr gültig“; nie eine Garantie gehabt → neutraler Platzhalter
„in Prüfung“ (ohne Gültigkeitsaussage). So zeigt niemand versehentlich „nicht mehr gültig“, und ein
Wechsel wirkt schnell: das Siegel wird nur **1 Stunde** zwischengespeichert (`public/_headers`,
`/siegel/*`), und nach jedem Erteilen/Ändern/Entziehen leert `garantie.py` zusätzlich den
Cloudflare-Cache der beiden Siegel-URLs (sofern das Token die Berechtigung „Zone → Cache Purge“ trägt). Das Bild trägt **keinen Preis
und keinen Firmennamen**, nur Marke, Prüfjahr und Domain; die Schrift ist in Pfade umgewandelt (keine
externe Schrift). Vorlagen und Jahreswechsel: `templates/siegel/` samt Generator und README; den
Einbaucode gibt `scripts/garantie.py --siegel [--form rund|quer]` aus. Das Siegel ist kostenlos und
gehört zu keiner Stufe ([[authority-and-links]]). `scripts/siegel_pruefen.py` prüft je Garantie-Betrieb,
ob auf der Siegel-Seite **beides** steht: der Link auf die Eintragsseite und ein Bild aus `/siegel/`.

## Der Website-Link hängt am eingebundenen Siegel (seit 2026-12-18)

Für Garantie-Betriebe **ohne bezahlten Platz** ist der Website-Link an das eingebundene Siegel
gekoppelt (`load.mjs` → `garantieLinkSichtbar`, Regel auch in `siegel_pruefen.py` →
`link_sichtbar_garantie`, beide müssen übereinstimmen).

**Maßgeblich ist der Link auf die Eintragsseite; das Siegel-Bild ist nur ein Hinweis** (seit
2026-12-20). Findet die Prüfung den Link (`…/firma/…/<slug>/`), ist der Status `gefunden` — **auch
wenn unser zentrales Bild aus `/siegel/` nicht erkannt wird** (der Betrieb darf es selbst hosten).
Fehlt das Bild, wird das nur als Hinweis vermerkt (KV `siegel:<slug>` `hat_bild=false`); es ändert
den Status nicht. `fehlt` heißt ausschließlich: der **Link** auf die Eintragsseite fehlt.

- **Während die Schonfrist (`garantie_siegel_frist`, 14 Tage) läuft, ist der Link IMMER sichtbar —
  auch bei `fehlt`.**
- **Erst nach Fristablauf** entscheidet der Status: `gefunden` → sichtbar, `fehlt` → pausiert. Bei
  „Seite nicht erreichbar" (`unerreichbar:<n>`) erst **nach drei Tagen in Folge** (n ≥ 3), nicht
  sofort.
- **Ausnahmen unverändert:** Altbestand eigener Betriebe (weder Siegel-URL noch Frist) und
  `link_follow` behalten den Link; **bezahlte Plätze** behalten ihren Link unabhängig vom Siegel.
- Die **Garantie selbst** (Preise, Siegel-Bild, Platzierung) bleibt bestehen; nur der Link pausiert.
  Der **Entzug** läuft weiter nur von Hand ([[refresh-and-upkeep]]); ein entfernter **Link** ist ein
  Entzugsgrund nach Hinweis.

Die geschützte Spalte `garantie_siegel_status` (`gefunden` | `fehlt` | `unerreichbar:<n>`) setzt
`siegel_pruefen.py` täglich über `scripts/garantie.py --siegel-status` — **nie** am Guard vorbei.
Ändert sich dadurch für mindestens einen Betrieb die Link-Sichtbarkeit (auch nur durch Fristablauf),
baut `siegel_pruefen.py` danach **genau einmal**, liefert aus und prüft live; sonst kein Neubau. Den
letzten ausgelieferten Stand hält die gitignorierte `output/<slug>/siegel-link-stand.json`. In der KV
trägt `siegel:<slug>` zusätzlich `link_sichtbar` (true/false), damit LeadHawk es in der Erinnerung
nennen kann.

## Reserviert, nicht gebaut: Stufe „Preisschutz"

Erstattung der Differenz bis 100 € durch den Herausgeber, Rückgriff auf den Betrieb. Die
Spalte `preisschutz` wird von `scripts/clean_listings.py` leer angelegt und von
`scripts/merge_enriched.py` durchgereicht, aber **kein Skript und keine Seite wertet sie aus**,
bis der Betreiber die Stufe freigibt. Bis dahin steht sie weder auf `/festpreis-garantie/`
noch auf `/premium/` noch in einem Entwurf des Mail-Workers.

## Siehe auch
[[konventionen]] · [[monetization-slots]] · [[page-types]] · [[refresh-and-upkeep]] · [[authority-and-links]]
