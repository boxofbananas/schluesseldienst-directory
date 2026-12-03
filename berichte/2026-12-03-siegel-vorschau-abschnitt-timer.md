# Garantie-Siegel: Vorschau, Beispiel-Abschnitt, wöchentlicher Timer

**Datum** 2026-12-03

## 1. Henne-Ei: `--siegel` als Vorschau vor der Erteilung

`garantie.py --siegel --slug <slug> --tag <grundpreis> [--jahr]` gibt den Garantie-Nachweis jetzt
auch **ohne erteilte Garantie** aus — die Vorschau, die dem Betrieb vor der Erteilung geschickt
wird (er braucht das Siegel, bevor `--erteilen` die `--siegel-url` verlangt). Ist die Garantie
erteilt, kommen Preis und Jahr wie bisher aus der CSV; `--tag`/`--jahr` werden dann ignoriert
(mit Hinweis). Fehlt bei nicht erteilter Garantie der `--tag`, bricht der Befehl ab. Es wird in
keinem Fall etwas geschrieben; die Ausgabe trägt dann `[VORSCHAU, Garantie noch nicht erteilt]`.

## 2. Beispiel-Siegel auf `/festpreis-garantie/`

Neuer Abschnitt **„So sieht das Siegel aus"** mit Anker **`#siegel`**: ein als **Beispiel**
gekennzeichnetes Siegel (Türöffnung ab 99 €, aktuelles Jahr aus `new Date().getFullYear()`, als
nicht verlinkter Kasten) und zwei Sätze — was es ist, dass es auf den eigenen Eintrag verlinkt und
nach der Prüfung als fertiger HTML-Code kommt. Das Beispiel ist reines Sichtbar-HTML: **keine neue
Route, nicht in der Sitemap, kein JSON-LD**. Auf `/festpreis-garantie/antrag/` steht beim
Siegel-Häkchen ein Link „So sieht das Siegel aus" auf `#siegel`.

## 3. Wöchentlicher Timer für `siegel_pruefen.py`

systemd-User-Units in `scripts/systemd/` (`siegel-pruefen.service` + `.timer`), installiert nach
`~/.config/systemd/user/` und per `systemctl --user enable --now siegel-pruefen.timer` aktiviert.
Lauf **montags 05:00** (Persistent, 30 min Streuung). Das Ergebnis geht **nur** in die gitignorierte
`output/schluesseldienste-deutschland/siegel-pruefen.log`; das Skript meldet nur, ändert nichts.
Testlauf erfolgreich (18 Garantie-Betriebe, alle ohne Siegel-URL → kein Abruf, Altbestand).

## Prüfungen

- `lint_copy.py --erlaube-rechtswoerter` auf `/festpreis-garantie/`: **BESTANDEN** (1688 Wörter).
- `npm run build`: sauber, Sitemap unverändert (Beispiel erzeugt keine Route).
- Deploy nach Cloudflare Pages, `check_live.py` grün.
</content>
