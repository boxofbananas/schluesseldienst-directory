#!/usr/bin/env python3
"""Freischalten bezahlter Plätze per Freigabe aus LeadHawk, über die KV EINSENDUNGEN.

Ablauf (Vertragsformat mit LeadHawk, Namespace EINSENDUNGEN):
  - LeadHawk schreibt  freigabe:<buchungs-KV-schlüssel>  mit
      {aktion: freischalten|entfernen, slug, stufe: premium|stadt|top, zeit}
    (Test-Schlüssel tragen zusätzlich "probe": true und werden vom Produktionslauf übersprungen.)
  - Dieser Worker (systemd-Timer, alle 5 Min) liest offene freigabe:-Schlüssel, führt
    scripts/verkauf.py aus (mit allen bestehenden Sperren: Platz frei/max. 3, Footprint, eindeutiger
    Slug; bei Abbruch wird NICHTS erzwungen), baut, liefert aus, prüft live.
  - Ergebnis zurück nach  ergebnis:<buchungs-KV-schlüssel>  mit
      {status: erledigt|abgelehnt, grund, eintrag_url, live_geprueft, zeit, probe}
    Danach wird der freigabe:-Schlüssel als verarbeitet markiert (idempotent, nie doppelt).

Modi:
  (ohne Schalter)  Produktion: verkauf.py baut + liefert auf main aus + check_live; danach die
                   Live-Seite (Produktion) geprüft. probe=false.
  --probe --nur K  Trockenlauf gegen die VORSCHAU: verkauf.py mit --kein-deploy (nur bauen), dann
                   Deploy auf --branch vorschau, Live-Prüfung gegen die Vorschau-URL, ergebnis mit
                   probe=true. Verändert die Produktion NICHT.

Sperren: ein flock gegen parallele Läufe; die Queue wird streng sequentiell geleert (nie zwei
verkauf.py/Deployments gleichzeitig). Fehler gehen über /notify (Mail) UND als fehler:-KV-Satz UND
ins Log — nie still. Tokens werden nie ausgegeben und in Ausgaben redigiert.

Zweiter Auftragstyp (seit 2026-12-17): Festpreis-Garantie freischalten. LeadHawk schreibt
  garantie-freigabe:<antrags-key>  mit {slug, stufen: [{zeit, preis}, …] (oder JSON-String),
    anfahrt (0 = enthalten), [abgeschlossen], [zylinder], [zylinder5mm], [jahr], [siegel_url],
    [frist_siegel=14], [probe], zeit}
Der Worker führt  garantie.py --erteilen … --frist-siegel 14 --bestaetigt  aus (baut, liefert aus,
check_live), prüft die Garantie live und schreibt  ergebnis:<antrags-key>  mit
    {status, grund, eintrag_url, live_geprueft, siegel_code, zeit, probe}
(siegel_code = HTML-Schnipsel aus garantie.py --siegel). --probe wie bei den Plätzen (Vorschau).

  python3 scripts/freigabe_worker.py                      # Produktionslauf (vom Timer benutzt)
  python3 scripts/freigabe_worker.py --probe --nur <key>  # Trockenlauf gegen die Vorschau
  python3 scripts/freigabe_worker.py --liste              # offene/erledigte Freigaben zeigen
"""
import argparse, fcntl, json, os, re, subprocess, sys, time
import urllib.request, urllib.error, urllib.parse

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
SLUG = "schluesseldienste-deutschland"
SITE = os.path.join(REPO, "output", SLUG, "site")
VERKAUF = os.path.join(HIER, "verkauf.py")
GARANTIE = os.path.join(HIER, "garantie.py")
NS_ID = "31cfe34f7c08485c8708c642f0fc7781"
DOMAIN = "die-besten-schluesseldienste.de"
PREVIEW_FALLBACK = f"https://vorschau.{SLUG}.pages.dev"
LOCK = os.path.join(REPO, "output", SLUG, "freigabe.lock")

SECDIR = "/home/dan/.openclaw/secrets/die-besten-schluesseldienste"
CF_FILE = os.path.join(SECDIR, "cloudflare.txt")
KV_FILE = os.path.join(SECDIR, "kv-schreiben.txt")
SS_FILE = os.path.join(SECDIR, "notify-shared-secret.txt")
NOTIFY_URL_FILE = os.path.join(SECDIR, "notify-url.txt")

STUFEN = {"premium", "stadt", "top"}
UA = "freigabe-worker/1.0"  # Cloudflare blockt die Python-urllib-Standardkennung (403) — eigene UA setzen


def _read(path):
    try:
        with open(path, encoding="utf-8") as f:
            return f.read().strip()
    except OSError:
        return ""


def load_cf():
    t = _read(CF_FILE)
    tok = (re.findall(r"cfat_[A-Za-z0-9]+", t) or [""])[0]
    if not tok:
        tok = (sorted(re.findall(r"[A-Za-z0-9_\-]{30,}", t), key=len, reverse=True) or [""])[0]
    acct = (re.findall(r"\b[0-9a-f]{32}\b", t) or [""])[0]
    return tok, acct


def load_kv_token():
    t = _read(KV_FILE)
    return (sorted(re.findall(r"[A-Za-z0-9_\-]{30,}", t), key=len, reverse=True) or [""])[0]


CF_TOKEN, ACCT = load_cf()
KV_TOKEN = load_kv_token()
_GEHEIM = [x for x in (CF_TOKEN, KV_TOKEN, ACCT, _read(SS_FILE)) if x]


def redact(text):
    out = text or ""
    for g in _GEHEIM:
        if g:
            out = out.replace(g, "<REDIGIERT>")
    out = re.sub(r"cfat_[A-Za-z0-9]+", "<REDIGIERT>", out)
    return out


def log(msg):
    print(msg, flush=True)


# ---- Cloudflare KV REST (Bearer KV_TOKEN) ----
def _kv(method, path, data=None, token=None):
    url = f"https://api.cloudflare.com/client/v4/accounts/{ACCT}/storage/kv/namespaces/{NS_ID}{path}"
    req = urllib.request.Request(url, method=method,
                                 headers={"Authorization": f"Bearer {token or KV_TOKEN}", "User-Agent": UA})
    if data is not None:
        req.data = data.encode("utf-8")
        req.add_header("Content-Type", "text/plain")
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def kv_list(prefix):
    keys, cursor = [], ""
    while True:
        q = f"/keys?prefix={urllib.parse.quote(prefix)}"
        if cursor:
            q += f"&cursor={urllib.parse.quote(cursor)}"
        d = json.loads(_kv("GET", q))
        keys += [k["name"] for k in d.get("result", [])]
        cursor = (d.get("result_info") or {}).get("cursor") or ""
        if not cursor:
            return keys


def kv_get(key):
    try:
        return _kv("GET", "/values/" + urllib.parse.quote(key))
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None
        raise


def kv_put(key, value):
    _kv("PUT", "/values/" + urllib.parse.quote(key), data=value)


def jetzt():
    return time.strftime("%Y-%m-%dT%H:%M:%S%z")


# ---- Signal-Schlüssel & lokaler Stand (KV-list-Sparmodus) -------------------------------------
# Das Free-Tier erlaubt nur ~1000 list-Vorgänge/Tag, aber ~100.000 Einzel-GETs. Statt bei jedem
# Lauf zu listen, lesen die Zeitpläne einen billigen gemeinsamen Signal-Schlüssel per GET und
# listen nur, wenn er sich seit dem letzten verarbeiteten Lauf geändert hat — plus einmal täglich
# (erster Lauf nach 03:30) als Sicherheitsnetz mit vollem list. Der lokale Stand (zuletzt
# verarbeiteter Signalwert je Signal, Datum des letzten Sicherheitsnetzes je Zeitplan, 429-
# Meldestatus) liegt in kv-stand.json, unter flock geteilt (mehrere Zeitpläne schreiben hinein).
STAND_PFAD = os.path.join(REPO, "output", SLUG, "kv-stand.json")
STAND_LOCK = os.path.join(REPO, "output", SLUG, "kv-stand.lock")
SAFETY_HHMM = (3, 30)


def _heute():
    return time.strftime("%Y-%m-%d")


def setze_signal(name):
    """Signal-Schlüssel signal:<name> auf die aktuelle Zeit setzen, direkt nach dem eigentlichen
    put. Scheitert das, NUR loggen — nie den Hauptvorgang abbrechen (Einsendung/Ergebnis steht
    bereits in KV; das Sicherheitsnetz listet es notfalls ohnehin)."""
    try:
        kv_put("signal:" + name, jetzt())
    except Exception as e:
        log(f"  signal:{name} nicht gesetzt (ignoriert): {redact(str(e))}")


def stand_lesen():
    try:
        with open(STAND_PFAD, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def stand_aktualisiere(**felder):
    """Flache Felder in kv-stand.json setzen, ohne fremde Felder zu verlieren (flock, atomar)."""
    os.makedirs(os.path.dirname(STAND_PFAD), exist_ok=True)
    with open(STAND_LOCK, "w") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        try:
            d = stand_lesen()
            d.update(felder)
            tmp = STAND_PFAD + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(d, f, ensure_ascii=False, sort_keys=True)
            os.replace(tmp, STAND_PFAD)
        finally:
            fcntl.flock(lk, fcntl.LOCK_UN)


def _nach_safety_zeit():
    t = time.localtime()
    return (t.tm_hour, t.tm_min) >= SAFETY_HHMM


def signal_entscheidung(consumer, signal_name):
    """Liest signal:<signal_name> per GET (kein list) und entscheidet, ob dieser Lauf listet:
    Signal seit dem letzten verarbeiteten Lauf geändert ODER tägliches Sicherheitsnetz fällig.
    Gibt (listen, sig_wert, safety, grund). Schreibt NICHTS fort — das tut der Aufrufer erst
    nach erfolgreicher Verarbeitung."""
    st = stand_lesen()
    sig = kv_get("signal:" + signal_name)
    geaendert = sig is not None and sig != st.get("signal_" + signal_name)
    safety = st.get("safety_" + consumer) != _heute() and _nach_safety_zeit()
    if geaendert:
        grund = f"signal:{signal_name} geändert → list"
    elif safety:
        grund = "tägliches Sicherheitsnetz → voller list"
    else:
        grund = f"signal:{signal_name} unverändert, kein Sicherheitsnetz fällig → kein list"
    return (geaendert or safety), sig, safety, grund


def kv_list_all():
    """Ein einziger list-Durchlauf über den ganzen Namespace (paginiert). Die Aufteilung nach
    Präfix macht der Aufrufer im Speicher, damit es bei EINEM list-Durchlauf pro Lauf bleibt."""
    return kv_list("")


def melde_429():
    """HTTP 429 der KV: höchstens einmal am Tag per Mail melden (plus Log)."""
    st = stand_lesen()
    if st.get("kv429_aktiv") and st.get("kv429_am") == _heute():
        log("  KV 429: heute schon gemeldet — still.")
        return
    notify_mail("KV-Ratelimit erreicht (HTTP 429)",
                "Die Cloudflare-KV meldet HTTP 429 (Tageslimit der list-Vorgänge). Die Zeitpläne "
                "pausieren das Listen bis zum nächsten erfolgreichen Zugriff; das tägliche "
                "Sicherheitsnetz (~03:30) holt Verpasstes nach. Diese Meldung kommt höchstens "
                "einmal am Tag; eine Entwarnung folgt, sobald die KV wieder antwortet.")
    stand_aktualisiere(kv429_aktiv=True, kv429_am=_heute())
    log("  KV 429: gemeldet (einmal täglich).")


def entwarnung_429():
    """Nach einem erfolgreichen KV-Zugriff: war ein 429 aktiv, einmal Entwarnung geben."""
    st = stand_lesen()
    if st.get("kv429_aktiv"):
        notify_mail("KV-Ratelimit aufgehoben",
                    "Die Cloudflare-KV antwortet wieder normal; die Zeitpläne listen wie gewohnt.")
        stand_aktualisiere(kv429_aktiv=False)
        log("  KV 429: Entwarnung gesendet.")


def deploy_env():
    e = dict(os.environ)
    e["CLOUDFLARE_API_TOKEN"] = CF_TOKEN
    e["CLOUDFLARE_ACCOUNT_ID"] = ACCT
    e["NODE_OPTIONS"] = "--dns-result-order=ipv4first"
    return e


# ---- Eintrag über search-index.json (gleiche Herkunft wie der Build) ----
def lookup(base, slug):
    try:
        req = urllib.request.Request(base + "/search-index.json", headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=30) as r:
            j = json.loads(r.read().decode("utf-8", "replace"))
    except Exception:
        return None
    for it in (j.get("listings") or []):
        p = str(it.get("p") or "")
        teile = [x for x in p.split("/") if x]
        if teile and teile[-1] == slug:
            region = teile[1] if len(teile) > 1 else ""
            stadt = teile[2] if len(teile) > 2 else ""
            return {"path": p, "stadt": str(it.get("c") or stadt),
                    "stadt_path": f"/verzeichnis/{region}/{stadt}/" if region and stadt else ""}
    return None


def hole(url):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, ""
    except Exception:
        return 0, ""


def live_pruefen(base, slug, stufe, aktion):
    """Gibt (eintrag_url, bool) zurück: ist der erwartete sichtbare Zustand da?"""
    info = lookup(base, slug)
    if not info:
        return "", False
    eintrag_url = base + info["path"]
    code, html = hole(eintrag_url)
    if code != 200:
        return eintrag_url, False
    if aktion == "entfernen":
        return eintrag_url, True  # Seite existiert weiter, Platz entfernt
    if stufe == "stadt":
        # Der Betrieb muss im Premium-Band ("featured-band") oben auf der Stadtseite erscheinen.
        _, cityhtml = hole(base + info["stadt_path"]) if info["stadt_path"] else (0, "")
        b = cityhtml.find("featured-band")
        if b < 0:
            return eintrag_url, False
        band = cityhtml[b:cityhtml.find("</section>", b) if cityhtml.find("</section>", b) > 0 else b + 4000]
        return eintrag_url, slug in band
    # premium / top: der als bezahlt gekennzeichnete Website-Link bzw. die Premium-Karte ist sichtbar
    return eintrag_url, ('rel="sponsored' in html) or ('biz-card featured' in html) or ("featured-band" in html)


def branch_url_aus(ausgabe):
    urls = re.findall(r"https://[a-z0-9.\-]+\.pages\.dev", ausgabe or "")
    for u in urls:
        if "vorschau." not in u and u != f"https://{SLUG}.pages.dev":
            return u  # die eindeutige <hash>.<projekt>.pages.dev (frischester Stand)
    return urls[0] if urls else PREVIEW_FALLBACK


def preview_deploy():
    r = subprocess.run(["npx", "wrangler", "pages", "deploy", "dist",
                        f"--project-name={SLUG}", "--branch=vorschau", "--commit-dirty=true"],
                       cwd=SITE, capture_output=True, text=True, env=deploy_env())
    out = redact(r.stdout + r.stderr)
    if r.returncode != 0:
        return None, out
    return branch_url_aus(r.stdout + r.stderr), out


def notify_mail(betreff, text):
    """Schickt eine Betriebs-Fehlermail über die Pages-Function /api/notify (falls eingerichtet).
    Wiederverwendbar (auch von siegel_pruefen.py). Gibt True bei HTTP-Erfolg, sonst False; nie ein
    Fehler, der den Aufrufer stoppt. Secret/Token werden nie ausgegeben (redact)."""
    url, ss = _read(NOTIFY_URL_FILE), _read(SS_FILE)
    if not (url and ss):
        log("  /notify nicht eingerichtet (notify-url.txt/Secret fehlt) — nur KV+Log")
        return False
    try:
        req = urllib.request.Request(url, method="POST",
                                     data=json.dumps({"betreff": betreff, "text": text}).encode(),
                                     headers={"Content-Type": "application/json", "x-notify-secret": ss, "User-Agent": UA})
        with urllib.request.urlopen(req, timeout=30) as r:
            log(f"  Meldung an /notify: HTTP {r.status}")
            return True
    except Exception as e:
        log(f"  /notify fehlgeschlagen: {redact(str(e))}")
        return False


def notify_fehler(buchungskey, slug, aktion, grund, auszug):
    """Fehler nie still: Mail über /notify (falls eingerichtet) + fehler:-KV-Satz + Log."""
    betreff = f"Freigabe fehlgeschlagen: {aktion} {slug or '(ohne Slug)'}"
    text = (f"Freigabe konnte nicht ausgeführt werden.\n\n"
            f"Buchungs-Schlüssel: {buchungskey}\nAktion: {aktion}\nSlug: {slug}\n"
            f"Grund: {grund}\n\nAuszug:\n{auszug[-1500:]}\n")
    notify_mail(betreff, text)
    try:
        kv_put(f"fehler:{jetzt()}:{buchungskey}",
               json.dumps({"buchungskey": buchungskey, "slug": slug, "aktion": aktion,
                           "grund": grund, "zeit": jetzt()}, ensure_ascii=False))
    except Exception as e:
        log(f"  fehler:-KV-Satz konnte nicht geschrieben werden: {redact(str(e))}")
    setze_signal("ergebnis")  # dieser Server hat ein fehler:-Ergebnis geschrieben


def verarbeite(key, probe, nur_dieser):
    buchungskey = key[len("freigabe:"):]
    roh = kv_get(key)
    if roh is None:
        log(f"  {key}: nicht lesbar, übersprungen")
        return
    try:
        fr = json.loads(roh)
    except Exception:
        log(f"  {key}: ungültiges JSON, übersprungen")
        return

    # Idempotenz / Trennung Probe vs. Produktion
    erg_roh = kv_get("ergebnis:" + buchungskey)
    erg = json.loads(erg_roh) if erg_roh else None
    if not probe:
        if fr.get("probe") is True:
            log(f"  {key}: Probe-Schlüssel, im Produktionslauf übersprungen")
            return
        if fr.get("verarbeitet"):
            log(f"  {key}: bereits verarbeitet, übersprungen")
            return
        if erg and erg.get("probe") is not True:
            log(f"  {key}: ergebnis: liegt schon vor, übersprungen")
            return

    aktion = str(fr.get("aktion") or "")
    slug = str(fr.get("slug") or "")
    stufe = str(fr.get("stufe") or "")

    # Validierung
    grund = ""
    if aktion not in ("freischalten", "entfernen"):
        grund = f"ungültige Aktion '{aktion}'"
    elif not slug:
        grund = "kein Slug"
    elif aktion == "freischalten" and stufe not in STUFEN:
        grund = f"ungültige Stufe '{stufe}'"
    else:
        # Abgleich mit dem Buchungssatz (Schutz vor Fehlzuordnung)
        b_roh = kv_get(buchungskey)
        if b_roh:
            try:
                b_slug = str((json.loads(b_roh).get("felder") or {}).get("eintrag_slug") or "")
            except Exception:
                b_slug = ""
            if b_slug and b_slug != slug:
                grund = f"Slug weicht von der Buchung ab (Buchung: {b_slug})"

    eintrag_url, live, auszug = "", False, ""
    if grund:
        status = "abgelehnt"
        log(f"  {key}: abgelehnt — {grund}")
    else:
        args = [sys.executable, VERKAUF, "--slug", slug]
        args += ["--stufe", stufe] if aktion == "freischalten" else ["--entfernen"]
        if probe:
            args += ["--kein-deploy"]
        log(f"  {key}: {aktion} {slug} {stufe if aktion=='freischalten' else ''} "
            f"({'PROBE/Vorschau' if probe else 'Produktion'}) …")
        r = subprocess.run(args, cwd=REPO, capture_output=True, text=True, env=deploy_env())
        auszug = redact(r.stdout + r.stderr)
        if r.returncode != 0:
            m = re.search(r"ABBRUCH:.*", auszug)
            grund = m.group(0) if m else f"verkauf.py exit {r.returncode}"
            status = "abgelehnt"
            log(f"  {key}: abgelehnt — {grund}")
        elif probe:
            base, dout = preview_deploy()
            if base is None:
                grund, status, auszug = "Vorschau-Deploy fehlgeschlagen", "abgelehnt", dout
                log(f"  {key}: {grund}")
            else:
                eintrag_url, live = live_pruefen(base, slug, stufe, aktion)
                status = "erledigt"
                log(f"  {key}: erledigt (Vorschau {base}), live_geprueft={live}")
        else:
            eintrag_url, live = live_pruefen(f"https://{DOMAIN}", slug, stufe, aktion)
            status = "erledigt"
            log(f"  {key}: erledigt (Produktion), live_geprueft={live}")

    # Ergebnis zurückschreiben
    satz = {"status": status, "grund": grund, "eintrag_url": eintrag_url,
            "live_geprueft": live, "zeit": jetzt(), "probe": bool(probe)}
    kv_put("ergebnis:" + buchungskey, json.dumps(satz, ensure_ascii=False))
    setze_signal("ergebnis")  # dieser Server hat ein ergebnis: geschrieben

    # freigabe: als verarbeitet markieren (idempotent)
    fr2 = dict(fr)
    fr2["probe_verarbeitet" if probe else "verarbeitet"] = jetzt()
    fr2["ergebnis_status"] = status
    kv_put(key, json.dumps(fr2, ensure_ascii=False))

    # Fehler nie still: genau einmal melden
    if status != "erledigt":
        notify_fehler(buchungskey, slug, aktion, grund, auszug)


def siegel_code(slug):
    """HTML-Schnipsel (verlinktes <picture>) aus garantie.py --siegel; '' wenn nicht ermittelbar."""
    try:
        r = subprocess.run([sys.executable, GARANTIE, "--slug", slug, "--siegel"],
                           cwd=REPO, capture_output=True, text=True, env=deploy_env(), timeout=200)
    except Exception:
        return ""
    m = re.search(r'<a href="https://[^"]+"><picture>.*?</picture></a>', r.stdout, re.S)
    return m.group(0) if m else ""


def live_garantie(base, slug):
    """Gibt (eintrag_url, bool): zeigt die Eintragsseite jetzt die aktive Festpreis-Garantie?"""
    info = lookup(base, slug)
    if not info:
        return "", False
    url = base + info["path"]
    code, html = hole(url)
    if code != 200:
        return url, False
    return url, ("Festpreis-Garantie" in html and "Noch keine Festpreis-Garantie" not in html)


def verarbeite_garantie(key, probe, nur_dieser):
    antragkey = key[len("garantie-freigabe:"):]
    roh = kv_get(key)
    if roh is None:
        log(f"  {key}: nicht lesbar, übersprungen")
        return
    try:
        fr = json.loads(roh)
    except Exception:
        log(f"  {key}: ungültiges JSON, übersprungen")
        return

    # Idempotenz / Trennung Probe vs. Produktion — wie bei den Plätzen
    erg_roh = kv_get("ergebnis:" + antragkey)
    erg = json.loads(erg_roh) if erg_roh else None
    if not probe:
        if fr.get("probe") is True:
            log(f"  {key}: Probe-Schlüssel, im Produktionslauf übersprungen")
            return
        if fr.get("verarbeitet"):
            log(f"  {key}: bereits verarbeitet, übersprungen")
            return
        if erg and erg.get("probe") is not True:
            log(f"  {key}: ergebnis: liegt schon vor, übersprungen")
            return

    slug = str(fr.get("slug") or "")
    # Modell seit 2026-12-17: Türöffnungspreise in den eigenen Zeitfenstern des Betriebs. Der Satz trägt
    # `stufen` (JSON-Liste oder Liste von {zeit, preis}), `anfahrt` (0 = enthalten) und optional
    # `abgeschlossen`, `zylinder`, `zylinder5mm`.
    def ziffern(x):
        return re.sub(r"[^\d]", "", str(x if x is not None else ""))
    roh_stufen = fr.get("stufen")
    if isinstance(roh_stufen, str):
        try:
            roh_stufen = json.loads(roh_stufen) if roh_stufen.strip() else []
        except Exception:
            roh_stufen = None
    stufen = []
    if isinstance(roh_stufen, list):
        for s in roh_stufen:
            if isinstance(s, dict):
                zeit = str(s.get("zeit") or "").strip()
                preis = ziffern(s.get("preis"))
                if zeit and preis and int(preis) > 0:
                    stufen.append({"zeit": zeit, "preis": int(preis)})
    anfahrt = ziffern(fr.get("anfahrt"))
    hat_anfahrt = anfahrt != "" or str(fr.get("anfahrt")).strip() == "0"
    einzel = {k: ziffern(fr.get(k)) for k in ("abgeschlossen", "zylinder", "zylinder5mm")}

    grund = ""
    if not slug:
        grund = "kein Slug"
    elif not stufen:
        grund = "keine Türöffnungspreise (stufen) im Auftrag"
    elif not hat_anfahrt:
        grund = "keine Anfahrt (anfahrt) im Auftrag (0 = enthalten)"

    eintrag_url, live, siegel, auszug = "", False, "", ""
    if grund:
        status = "abgelehnt"
        log(f"  {key}: abgelehnt — {grund}")
    else:
        args = [sys.executable, GARANTIE, "--slug", slug, "--erteilen",
                "--stufen", json.dumps(stufen, ensure_ascii=False),
                "--anfahrt", anfahrt or "0", "--bestaetigt"]
        if einzel["abgeschlossen"]:
            args += ["--abgeschlossen", einzel["abgeschlossen"]]
        if einzel["zylinder"]:
            args += ["--zylinder", einzel["zylinder"]]
        if einzel["zylinder5mm"]:
            args += ["--zylinder5mm", einzel["zylinder5mm"]]
        if fr.get("siegel_url"):
            args += ["--siegel-url", str(fr["siegel_url"])]
        else:
            args += ["--frist-siegel", str(int(fr.get("frist_siegel") or 14))]
        if fr.get("jahr"):
            args += ["--jahr", str(int(fr["jahr"]))]
        if probe:
            args += ["--kein-deploy"]
        log(f"  {key}: Garantie erteilen {slug} ({'PROBE/Vorschau' if probe else 'Produktion'}) …")
        r = subprocess.run(args, cwd=REPO, capture_output=True, text=True, env=deploy_env())
        auszug = redact(r.stdout + r.stderr)
        if r.returncode != 0:
            m = re.search(r"(ABBRUCH|FEHLER):.*", auszug)
            grund = (m.group(0) if m else f"garantie.py exit {r.returncode}")
            status = "abgelehnt"
            log(f"  {key}: abgelehnt — {grund}")
        elif probe:
            base, dout = preview_deploy()
            if base is None:
                grund, status, auszug = "Vorschau-Deploy fehlgeschlagen", "abgelehnt", dout
                log(f"  {key}: {grund}")
            else:
                eintrag_url, live = live_garantie(base, slug)
                siegel = siegel_code(slug)
                status = "erledigt"
                log(f"  {key}: erledigt (Vorschau {base}), live_geprueft={live}")
        else:
            # garantie.py --erteilen hat selbst gebaut, auf main ausgeliefert und check_live geführt.
            eintrag_url, live = live_garantie(f"https://{DOMAIN}", slug)
            siegel = siegel_code(slug)
            status = "erledigt"
            log(f"  {key}: erledigt (Produktion), live_geprueft={live}")

    satz = {"status": status, "grund": grund, "eintrag_url": eintrag_url,
            "live_geprueft": live, "siegel_code": siegel, "zeit": jetzt(), "probe": bool(probe)}
    kv_put("ergebnis:" + antragkey, json.dumps(satz, ensure_ascii=False))
    setze_signal("ergebnis")  # dieser Server hat ein ergebnis: geschrieben

    fr2 = dict(fr)
    fr2["probe_verarbeitet" if probe else "verarbeitet"] = jetzt()
    fr2["ergebnis_status"] = status
    kv_put(key, json.dumps(fr2, ensure_ascii=False))

    if status != "erledigt":
        notify_fehler(antragkey, slug, "garantie-erteilen", grund, auszug)


def liste():
    for key in sorted(kv_list("garantie-freigabe:")):
        ak = key[len("garantie-freigabe:"):]
        fr = json.loads(kv_get(key) or "{}")
        erg = kv_get("ergebnis:" + ak)
        es = json.loads(erg).get("status") if erg else "—"
        try:
            n_stufen = len(fr.get("stufen") if isinstance(fr.get("stufen"), list) else json.loads(fr.get("stufen") or "[]"))
        except Exception:
            n_stufen = 0
        log(f"{key}\n  garantie-erteilen {fr.get('slug')} stufen={n_stufen} "
            f"probe={fr.get('probe', False)} verarbeitet={fr.get('verarbeitet') or fr.get('probe_verarbeitet') or '—'} "
            f"ergebnis={es}")
    for key in sorted(kv_list("freigabe:")):
        bk = key[len("freigabe:"):]
        fr = json.loads(kv_get(key) or "{}")
        erg = kv_get("ergebnis:" + bk)
        es = json.loads(erg).get("status") if erg else "—"
        log(f"{key}\n  {fr.get('aktion')} {fr.get('slug')} {fr.get('stufe','')} "
            f"probe={fr.get('probe', False)} verarbeitet={fr.get('verarbeitet') or fr.get('probe_verarbeitet') or '—'} "
            f"ergebnis={es}")


def main():
    ap = argparse.ArgumentParser(description="Freigaben aus der KV abarbeiten (verkauf.py).")
    ap.add_argument("--probe", action="store_true", help="Trockenlauf gegen die Vorschau (kein main-Deploy)")
    ap.add_argument("--nur", help="nur freigabe:<KEY> verarbeiten (Teil nach 'freigabe:')")
    ap.add_argument("--liste", action="store_true", help="offene/erledigte Freigaben zeigen")
    a = ap.parse_args()

    if not (CF_TOKEN and ACCT and KV_TOKEN):
        log("ABBRUCH: Token/Account nicht gefunden (cloudflare.txt / kv-schreiben.txt).")
        sys.exit(1)

    if a.liste:
        liste()
        return

    os.makedirs(os.path.dirname(LOCK), exist_ok=True)
    lf = open(LOCK, "w")
    try:
        fcntl.flock(lf, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        log("Ein anderer Lauf ist aktiv — übersprungen.")
        return

    try:
        sig_f, safety_f = None, False
        if a.nur:
            # --nur <key>: den passenden Auftrag per GET finden (kein list, keine Signal-Prüfung)
            keys = [pre + a.nur for pre in ("garantie-freigabe:", "freigabe:") if kv_get(pre + a.nur) is not None]
            if not keys:
                keys = ["freigabe:" + a.nur]
        else:
            # Sparmodus: nur listen, wenn signal:freigabe sich geändert hat oder das tägliche
            # Sicherheitsnetz fällig ist. Ein GET statt zweier list-Vorgänge je Lauf.
            try:
                listen, sig_f, safety_f, grund = signal_entscheidung("freigabe", "freigabe")
                entwarnung_429()  # der Signal-GET ging durch → KV antwortet wieder
                log("Listen-Entscheidung: " + grund)
                if not listen:
                    return
                alle = kv_list_all()  # EIN list-Durchlauf …
            except urllib.error.HTTPError as e:
                if e.code == 429:
                    melde_429()
                    return
                raise
            # … im Speicher nach Präfix aufteilen (Garantie zuerst, dann Plätze):
            keys = sorted(k for k in alle if k.startswith("garantie-freigabe:")) \
                + sorted(k for k in alle if k.startswith("freigabe:"))

        if not keys:
            log("Keine offenen Freigaben.")
        else:
            log(f"{len(keys)} Freigabe-Schlüssel, Modus={'PROBE' if a.probe else 'Produktion'}.")
            for key in keys:
                try:
                    if key.startswith("garantie-freigabe:"):
                        verarbeite_garantie(key, a.probe, a.nur)
                    else:
                        verarbeite(key, a.probe, a.nur)
                except Exception as e:
                    log(f"  {key}: FEHLER {redact(str(e))}")
                    pre = "garantie-freigabe:" if key.startswith("garantie-freigabe:") else "freigabe:"
                    notify_fehler(key[len(pre):], "", "", redact(str(e)), "")

        # Lokalen Stand ERST JETZT (nach der Verarbeitung) fortschreiben, damit ein Absturz
        # mitten im Lauf das Signal nicht „verbraucht" — der nächste Lauf listet dann erneut.
        if not a.nur:
            felder = {}
            if sig_f is not None:
                felder["signal_freigabe"] = sig_f
            if safety_f:
                felder["safety_freigabe"] = _heute()
            if felder:
                stand_aktualisiere(**felder)
    finally:
        fcntl.flock(lf, fcntl.LOCK_UN)
        lf.close()


if __name__ == "__main__":
    main()
