---
title: Bezahlte Plätze
type: framework
status: current
updated: 2026-12-12
---

# Bezahlte Plätze

Was das Verzeichnis verkauft, und was der Build dafür mitbringen muss. Preise und
Zahlungslinks stehen in `templates/featured-tiers.md`.

| Stufe | In Fassung 1? | Was die Site braucht |
|---|---|---|
| Werbebanner | Nein (Vermarkter wollen etwa 250.000 Besucher im Monat) | nichts |
| **Premium-Eintrag, 97 € im Jahr** (der leichteste Verkauf) | **Ja** | der ausgebaute Eintragszustand (Fotos, Karte nach Klick, Website- und Profil-Links mit `rel="sponsored"` statt nofollow), eine Spalte `premium`; der gefolgte Link ohne nofollow und der Garantie-Nachweis gehören zur Festpreis-Garantie, nicht zu einer Stufe |
| **Stadt-Premium, 29 € im Monat** | **Ja** | das Premium-Band auf jeder Stadtseite (`featured=city`), die Seite `/premium/` mit Stufen und Zahlungslinks, eine Spalte `featured`, die Gate 5 liest. Das **Startseiten-Band** speist eigens die Bundesland-Stufe (`featured=state`), nicht der Stadt-Platz (siehe „Das Startseiten-Band") |
| **Top-Platzierung, 250 € einmalig** | **Ja** | die Stadtseite **ist** die Liste „Die besten Schlüsseldienste in [Stadt]"; eine Spalte `best_of_rank` heftet den bezahlten Platz fest |
| Landkreis-Stufe, Bundesland-Stufe | Später zu aktivieren | die Felder stehen im Template, werden aber erst verkauft, wenn ein Stadt-Platz verkauft ist |
| Eigene Dienstleistungen (SEO, Profilpflege, Website) | **Ja, für den Betreiber der wichtigste Punkt** | nichts auf der Site; der Eintrag ist der Anlass für den Anruf |
| Anfragen verkaufen | Ja, später | ein Formular oder eine getrackte Nummer je Stadt, sobald die Seiten ranken |

**Die Festpreis-Garantie ist keine Stufe.** Sie ist kostenlos und nicht kaufbar; bezahlt wird
nur Sichtbarkeit ([[siegel-programm]]). Dieser Satz steht auf `/festpreis-garantie/` und auf
`/premium/`. Ein zahlender Betrieb ohne erfüllte Voraussetzungen bekommt keine Garantie, und
auch der Garantie-Nachweis zum Einbinden gehört zu keiner Stufe. Die Garantie verändert die
Reihenfolge nicht: bezahlte Plätze zuerst, dann Bewertung.

## Buchung, Stripe-Webhook und Freischalten

Eine Buchung läuft über **Stripe Payment Links** (`site.json` → `tiers.*.link`), die Knöpfe auf
`/premium/` führen direkt dorthin. Kommt der Besucher von einem Eintrag
(`/premium/?eintrag=<slug>`, so verlinken die Inhaber- und Premium-Hinweise auf den
Eintragsseiten), hängt ein Inline-Skript `client_reference_id=<slug>` an jeden Stripe-Link; Stripe
reicht den Wert in die Checkout-Session durch. Zusätzlich sollte je Payment Link in Stripe ein
Pflichtfeld „Ihr Eintrag (Firmenname und Stadt)" stehen, damit auch Direktbesucher zuzuordnen sind.

Nach der Zahlung meldet Stripe an die **Pages Function `functions/api/stripe.ts`** (Endpoint
`/api/stripe`). Sie prüft die Signatur mit dem Secret `STRIPE_WEBHOOK_SECRET` (ohne Secret: 400,
nichts gespeichert; keine Kartendaten) und schreibt in dieselbe KV `EINSENDUNGEN` wie die Formulare,
mit `art`:

| Stripe-Ereignis | `art` | gemeldet |
|---|---|---|
| `checkout.session.completed` | `buchung` | Slug (`client_reference_id`), E-Mail, Betrag, Stufe/Abo |
| `customer.subscription.deleted`, `…updated` mit `cancel_at_period_end` | `kuendigung` | Abo, Kunde, läuft bis |
| `invoice.paid` (≠ `subscription_create`) | `verlaengerung` | Rechnung, Betrag, Abo |

Die **Erstzahlung** eines Abos (`invoice.paid` mit `billing_reason=subscription_create`) gehört zur
Buchung und wird **nicht** gesondert gemeldet; `customer.subscription.updated` gilt nur beim Übergang
auf `cancel_at_period_end` als Kündigung, nicht bei jeder Änderung.

Die **Benachrichtigungsmail** nennt oben die Handlung, dann die Details: Buchung → prüfen ob der
Platz frei ist (max. 3), `verkauf.py --slug … --stufe …`, Bestätigung in LeadHawk; Kündigung → der
`--entfernen`-Befehl und das Datum (sofort bzw. zum Periodenende); Verlängerung → nichts zu tun. Die
**Stufe kommt aus dem Produkt** (`metadata.tier` am Payment-Link/Preis, sonst Spitzname/Intervall,
sonst `mode`), nie aus dem Betrag. **Firma, Stadt und die Seiten-URLs** holt der Webhook über den Slug
aus der eigenen `search-index.json`; weil Kündigung/Verlängerung keinen Slug tragen, legt die Buchung
die Zuordnung `submap:<abo-id>` in KV an. Ist der Slug ein eigener Betrieb (Pages-Variable
`OWNED_SLUGS`), trägt die Mail den **Footprint-Hinweis**. Fehlt der Slug ganz, sagt die Mail deutlich
„Eintrag unbekannt – Zuordnung über Firma und Stadt nötig".

Der Betreiber holt diese Sätze wie Formular-Einsendungen ab. **Freischalten bleibt sein Klick**, nicht
automatisch: die Erfolgsseite ist `/danke/` (noindex), freigeschaltet wird mit `scripts/verkauf.py`
(`--stufe` bzw. `--entfernen`). Preise/Laufzeiten stehen nur in `site.json`/`/premium/` und spiegeln die
AGB Teil B (Premium-Eintrag 12 Monate, Stadt-Premium monatlich, Top-Platzierung einmalig).

**Freigabe aus LeadHawk (Automatik mit Handbremse).** Klickt der Betreiber in LeadHawk „Freigeben",
schreibt LeadHawk `freigabe:<buchungs-KV-schlüssel>` (`{aktion, slug, stufe, zeit}`) in dieselbe KV.
`scripts/freigabe_worker.py` (systemd-Timer alle 5 Min) führt dann `verkauf.py` aus — **mit allen
Sperren** (Platz frei/max. 3, Footprint, eindeutiger Slug; bei Abbruch wird nichts erzwungen) —, baut,
liefert aus, prüft live und schreibt `ergebnis:<buchungs-KV-schlüssel>` zurück. Der Klick bleibt die
Entscheidung; der Worker nimmt nur die Handarbeit ab. Idempotent (jeder Schlüssel wird nach dem Lauf als
`verarbeitet` markiert), ein `flock` gegen parallele Läufe, `--probe` testet gegen die Vorschau ohne
main-Deploy. Fehler nie still: `/notify`-Mail + `fehler:`-KV-Satz + Log ([[refresh-and-upkeep]]).

## Der Garantie-Antrag ist der Verkaufsanlass

Jeder Eintrag ohne Garantie trägt sichtbar **„Noch keine Festpreis-Garantie"** mit Link auf
`/festpreis-garantie/antrag/`. Das ist der Grund, aus dem ein Betrieb anruft oder schreibt, und der
Einstieg in jedes Gespräch: er kann das Zeichen kostenlos loswerden, und beim selben Anruf
geht es um Sichtbarkeit. **Das Zeichen wird nie abgeschaltet** – kein Gate, keine Einstellung
und kein Wunsch eines Betriebs entfernt es ([[siegel-programm]]).

Der Ablauf hat damit zwei Türen, und das ist Absicht:

| Tür | Adresse | Was sie auslöst |
|---|---|---|
| **Eintrag beanspruchen** | `/eintrag-beanspruchen/` | Daten ändern, Fotos nachliefern, kostenlos; danach das Gespräch über Sichtbarkeit |
| **Festpreis-Garantie beantragen** | `/festpreis-garantie/antrag/` | der Garantie-Antrag mit den Preisen, geprüft gegen die sechs Voraussetzungen, kostenlos; danach dasselbe Gespräch |

Beide Formulare fragen am Ende, ob über Premium gesprochen werden soll. Beide Anfragen sind
warme Kontakte und werden am selben Tag beantwortet.

## Beanspruchen

Jede Eintragsseite trägt „Ist das Ihr Betrieb? Eintrag beanspruchen". Das Formular
(`templates/claim-form.html`, ohne eigenen Server) erfasst Betrieb, Ansprechpartner, Nachweis
(E-Mail-Adresse auf der Domain der Website oder ein Anruf auf der Nummer des
Google-Eintrags) und die Wunschliste. Beanspruchen ist kostenlos. Ein beanspruchter Eintrag
bekommt `claimed=true` und das Zeichen „Bestätigt".

**Erst prüfen, dann ändern.** Keine Zugänge für Betriebe in Fassung 1 (auf gewachsenen
Verzeichnissen überholten Spam-Anmeldungen die echten). Jede Beanspruchung wird von Hand
geprüft: ein echter örtlicher Betrieb, kein Anfragenvermittler und kein Callcenter; die
E-Mail-Domain passt zur Website; die Telefonnummer passt zur Google-Zeile. Dann die CSV
ändern und neu bauen ([[refresh-and-upkeep]]).

## Die beiden Eintragszustände

- **Einfach (nicht beansprucht):** Name, Anschrift, Telefonnummer, Bewertung, Zahl der
  Bewertungen, Merkmale, Beschreibung, Kartenplatzhalter. **Kein** Website- und kein Profil-Link
  (auch nicht die Adresse als Text), außer der Betrieb hat die Festpreis-Garantie oder ist über
  `link_follow` freigeschaltet; dann steht der Link ohne nofollow. Keine Fotos. Dazu „Noch keine
  Festpreis-Garantie", solange keine Garantie vorliegt.
- **Ausgebaut (beansprucht mit Premium oder bezahlter Stufe):** Fotos vom Inhaber, der Website-
  und Profil-Link als bezahlt gekennzeichnet (`rel="sponsored"`; ohne diese Kennzeichnung nur mit Garantie oder `link_follow`), die Karte nach Klick, Öffnungszeiten. Die Garantie mit
  ihren Preisen zeigt jeder Eintrag, der sie hat, in beiden Zuständen. Diese Lücke ist das Verkaufsargument: „Sie haben einen Eintrag, und er ist nicht
  ausgebaut."

## Die Stufen

Preise, Zahlungslinks und der Garantie-Nachweis stehen in `templates/featured-tiers.md`.
Kurzfassung:

- **Premium-Eintrag, 97 € im Jahr:** der ausgebaute Zustand.
- **Stadt-Premium, 29 € im Monat:** oberste Karte auf einer Stadtseite, Link mit `rel="sponsored"`
  statt nofollow, Foto (`featured` = `city`).
- **Top-Platzierung, 250 € einmalig:** fester Platz in der Liste „Die besten Schlüsseldienste
  in [Stadt]" (`best_of_rank` 1 bis 3), dazu eine Pressemitteilung über den Betrieb.
- Landkreis- und Bundesland-Stufe: **später zu aktivieren**, nicht verkaufen, bevor ein
  Stadt-Platz verkauft ist.

**Die Spalte `featured` kennt genau drei Werte, und sie sind englisch:** `city`, `county`,
`state`. Nur diese drei liest der Build (`templates/astro/src/lib/load.mjs`); ein deutscher
Wert wie `stadt` erzeugt einen bezahlten Platz, der auf keiner Seite erscheint.

**Je Stadt und Stufe ein Betrieb.** Verkauft wird von Hand: Zahlungslink senden, Spalte
setzen, neu bauen. Kündigung heißt Spalte leeren und neu bauen. **Und je Stadt höchstens ein
eigener Betrieb auf einem bezahlten Platz** ([[footprint-rules]]).

## Preise stehen nur auf /premium/ (und als Daten in site.json)

**Entscheidung 2026-11-05: eine einzige Preisquelle.** Ein Stufenpreis erscheint auf `/premium/`,
im Premium-Band (freie Karte und Fußzeile) und als Daten in `site.json` (`tiers`, dazu `vatNote`).
**Die Eintragsseiten nennen bewusst keinen Stufenpreis** – nur das Abzeichen und den Kasten „Ist das
Ihr Betrieb?" mit Link auf `/premium/`. Gründe: Die Eintragsseite wendet sich an jemanden, der einen
Schlüsseldienst **sucht**, nicht an einen Betrieb, der einen Platz **kauft**; der Verkaufsweg läuft
über diesen Kasten und den Link. Und je weniger Stellen einen Preis nennen, desto weniger können
veralten (die Garantie-Preise auf der Eintragsseite sind die Türöffnungs-Preise des Betriebs, kein
Stufenpreis).

**Die Preise sind Bruttopreise (inkl. 19 % USt.).** Überall, wo ein Stufenpreis steht, steht
„inkl. 19 % USt." dabei – als Datenfeld `tiers.vatNote` in `site.json` (eine Quelle), als gedämpfte
Unterzeile unter dem Preis auf `/premium/` und in der freien Karte des Premium-Bands; die
Band-Fußzeile darf auf dem Handy umbrechen. `/premium/` (Abschnitt „Preise und Vertragspartner") und
die AGB (B3) weisen die Preise ausdrücklich als Brutto aus. Verkauft wird ausschließlich an
Unternehmer im Sinne des § 14 BGB (AGB Teil B).

## Das Startseiten-Band

Das Premium-Band der Startseite ist die bundesweite Fläche. Es wird **nur von `featured=state`**
gespeist (`load.mjs`, `homeFeatured`); Stadt- und Umland-Plätze (`city`/`county`) stehen im Band
ihrer eigenen Seite, nicht national. So bekommt ein 29-€-Stadtplatz die Startseite nicht gratis
dazu, und ein eigener Betrieb steht nur dort, wo ein Preis veröffentlicht ist ([[footprint-rules]]).

**Entscheidung 2026-11-05: Das Startseiten-Band wird zum Start nicht bepreist.** `tiers.state`
bleibt ohne Preis, es wird keine `country`-Stufe angelegt. Begründung: Die Seite hat zum Start
keine Zugriffe; eine bundesweite Platzierung lässt sich erst verkaufen und begründen, wenn nach
der 30-Tage-Prüfung Zahlen vorliegen. **Stadt-Premium zu 29 € bleibt vorerst die einzige laufende
Stufe.** Solange `tiers.state` keinen Preis hat, zeigt das Startseiten-Band nur den offenen Platz,
ohne Preis, und kein eigener Betrieb darf dort stehen.

**Beim Bepreisen trennen — Warnung.** „Bundesland" und „Startseite" sind derzeit **dieselbe**
Stufe: `featured=state` speist die Bundesland-Seite, jede Stadtseite des Landes **und** das
Startseiten-Band. Wer die Startseite bepreist, muss sie vorher von der Bundesland-Stufe trennen —
sonst bekommt ein Bundesland-Käufer die bundesweite Startseite gratis dazu. Trennung: einen eigenen
Wert `featured=country` für das Startseiten-Band einführen (dann liest `homeFeatured` `country`
statt `state`), oder die Bundesland-Stufe auf Bundesland- und Stadtseiten beschränken und der
Startseite eine eigene Stufe mit eigenem Preis geben.

## Der Garantie-Nachweis ist ein Link, deshalb HTML

Das Schnipsel in `templates/featured-tiers.md` ist HTML, nie eine Bilddatei. Der Satz, der
funktioniert: „Schicken Sie das Ihrem Webmaster, oder wir bauen es für Sie ein." Biete den
Einbau an, denn der Zweck ist der Link von der Website des Inhabers auf seine Eintragsseite
([[authority-and-links]]). Der Text auf dem Nachweis ist „Festpreis-Garantie [Jahr] · Türöffnung
ab [garantie_tag] €"; er nennt nie eine Lizenz, eine Zulassung oder eine Zertifizierung. Der
Nachweis ist kostenlos und steht jedem Betrieb mit Garantie zu, ob er zahlt oder nicht
([[siegel-programm]]).

## Die Top-Platzierung

Die Stadtseite ordnet die Einträge, also ist jede Stadtseite eine Liste „Die besten
Schlüsseldienste in [Stadt]". Die Betriebe darauf anrufen und gratulieren, das öffnet das
Gespräch. Ein halbes Jahr später die anrufen, die nicht darauf stehen: „wir aktualisieren
unsere Liste." Die Spalte `best_of_rank` steuert die festen Plätze; die unbezahlten bleiben
nach Daten geordnet.

**Die Pressemitteilung** handelt vom Betrieb, nicht vom Verzeichnis. Ihre drei Links gehen auf
die Startseite des Betriebs, auf seine Eintragsseite und auf die Stadtseite. Eine Mitteilung
stärkt drei Teile des Verzeichnisses ([[authority-and-links]]).

## Die Ansprache, die das Verzeichnis ermöglicht

- Der warme Einstieg: „Sie haben einen Eintrag in Die besten Schlüsseldienste, dem
  Verzeichnis aller Schlüsseldienste in Deutschland. Dort steht bei Ihnen noch ‚Noch nicht
  geprüft'. Die Prüfung kostet nichts, soll ich Ihnen den Fragebogen schicken?"
- Danach das Gespräch über den ausgebauten Eintrag, danach das Einstiegsangebot für SEO oder
  Profilpflege. Für Betreiber solcher Verzeichnisse sind sie die wichtigste Quelle für
  SEO-Kunden.
- Selbstanmeldungen auf einem gewachsenen Verzeichnis sind die wärmsten Kontakte überhaupt.

Nichts in diesen Gesprächen und in keinem Text verspricht einen Link, eine Aufnahme, eine
Änderung oder eine Platzierung, bevor sie entschieden ist, und nichts stellt die Festpreis-Garantie
als käuflich dar.

## Siehe auch
[[konventionen]] · [[siegel-programm]] · [[page-types]] · [[footprint-rules]] · [[refresh-and-upkeep]] · [[authority-and-links]]
