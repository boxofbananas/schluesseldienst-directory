# 03-listings-enriched.csv: Schema bereinigt (garantie_nacht entfernt)

**Datum** 2026-12-02 · `listings.csv` **unverändert**, kein Deploy.

Die enriched-CSV ist gitignoriert (`output/*/03-listings-enriched.csv`), deshalb erscheint die
Änderung nicht im Diff; dieser Bericht hält sie fest.

## Änderung

- **`garantie_nacht` entfernt** (Spalte 58, in allen 4387 Zeilen leer — stillgelegt, `load.mjs`
  bricht bei gefüllter Zelle ab). Der CSV-Round-trip ist byte-stabil, es fiel nur diese eine
  Spalte weg; alle übrigen 79 Spalten und die Zeilenreihenfolge bleiben.
- **`garantie_zuschlag_abend`, `garantie_zuschlag_nacht`, `garantie_siegel_url`:** standen **nicht**
  in enriched — nichts zu tun. (Operative Spalten gehören nur in `listings.csv`; `merge_protected`
  trägt sie beim Bauen aus der Build-CSV zurück.)

## Probe: apply_exclusions.py auf Kopien, verglichen mit der Live-`listings.csv`

`apply_exclusions.py` mit der bereinigten enriched-Kopie gegen eine Kopie der aktuellen
`listings.csv` laufen lassen und Ergebnis mit der Live-CSV verglichen:

| Prüfung | Ergebnis |
|---|---|
| Zeilen | 3796 = 3796 (identisch) |
| Slug-Mengen | identisch (keine nur links, keine nur rechts) |
| Garantie-Bestand | **18 = 18** |
| `garantie_nacht` | in beiden **nicht** vorhanden |
| Spalten-**Set** | identisch |
| Zell-Unterschiede (gemeinsame Slugs × Spalten) | **0** |
| Spalten-**Reihenfolge** | unterschiedlich (siehe unten) |

Daten, Zeilen und Garantie-Bestand stimmen vollständig überein; damit ist die Probe sauber. Die
bereinigte enriched wurde übernommen.

## Rest-Hinweis (kein Schema-Rückschritt, nur kosmetisch)

`apply_exclusions.py` hängt die operativen Spalten, die in enriched fehlen
(`garantie_zuschlag_abend`, `garantie_zuschlag_nacht`, `featured_seit`, `link_follow`), per
`merge_protected` **hinten** an, während die Live-`listings.csv` sie innerhalb des Spaltenblocks
führt. Ein künftiger voller Neubau über `apply_exclusions.py` erzeugt dadurch dieselben Daten, aber
eine andere Spaltenreihenfolge — ein datenneutraler Diff (`load.mjs` liest nach Spaltennamen, nicht
nach Position). `garantie_nacht` kommt dabei **nicht** mehr zurück. Eine echte Reihenfolge-Angleichung
bräuchte einen Eingriff in `merge_protected` (Einsortieren statt Anhängen) und ist hier bewusst
nicht erfolgt.
</content>
