"""Praxis-Benchmark: führt einen Block für ein Modell aus und schreibt je Aufgabe eine JSON-Zeile (setzt nach Abbruch fort).
Aufruf: praxis_lauf.py <block> <modell> <effort> <ausgabe.jsonl>
Blöcke: ab (Mathe/Logik/Code), finanz, fincode, anweisung, agent, dok_text, dok_bild, dok_lang
Umgebung: URL (Standard http://127.0.0.1:8080), MAX_PROMPT (Token-Grenze für Dokumente, z. B. 220000 beim 27B), MAX_TOKENS (Standard 100000),
TOKENIZE_PFAD (Standard /tokenize, hinter llama-swap /upstream/<modell>/tokenize)."""
import base64, json, os, re, subprocess, sys, tempfile, time, urllib.request
from datetime import date
from fractions import Fraction
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, "erzeugen"), os.path.join(H, "aufgaben", "schwer")]
block, modell, effort, out = sys.argv[1:5]
URL = os.environ.get("URL", "http://127.0.0.1:8080"); MAXT = int(os.environ.get("MAX_TOKENS", 100000)); MAXP = int(os.environ.get("MAX_PROMPT", 0))
SCHLUSS = "\n\nDenke gründlich nach und prüfe dein Ergebnis. Schreibe die Endantwort als letzte Zeile im Format: ANTWORT: <Antwort>"

def post(body, pfad="/v1/chat/completions", timeout=7200):
    return json.load(urllib.request.urlopen(urllib.request.Request(URL + pfad, json.dumps(body).encode(), {"Content-Type": "application/json"}), timeout=timeout))

def chat(messages, tools=None, max_tokens=None):
    body = {"model": modell, "messages": messages, "max_tokens": max_tokens or MAXT, "stream": False,
            "chat_template_kwargs": {"reasoning_effort": effort}, "temperature": 1.0, "top_p": 0.95, "top_k": 20}
    if tools:
        body["tools"] = tools
    t = time.time(); r = post(body); return r, time.time() - t

# ---------------------------------------------------------------- Bewertung
def antwortzeile(text):
    t = text.replace("**", "").replace("\\boxed{", "").replace("$", "")
    m = re.findall(r"ANTWORT?\s*:\s*(.+)", t)
    return m[-1].strip() if m else ""

def zahlen(s):
    werte = []
    for x in re.findall(r"-?\d[\d.,' ]*\d|-?\d", s):
        x = x.replace(" ", "").replace("'", "")
        kand = {x}
        if "," in x and "." in x:
            kand = {x.replace(".", "").replace(",", ".")} if x.rfind(",") > x.rfind(".") else {x.replace(",", "")}
        elif "," in x:
            kand = {x.replace(",", "."), x.replace(",", "")}
        elif x.count(".") > 1:
            kand = {x.replace(".", "")}
        elif "." in x:
            kand = {x, x.replace(".", "")}
        for k in kand:
            try:
                werte.append(float(k))
            except ValueError:
                pass
    return werte

MONATE = {m: i + 1 for i, m in enumerate(["januar", "februar", "märz", "april", "mai", "juni", "juli", "august", "september", "oktober", "november", "dezember"])}
def datum(s):
    s = s.lower()
    m = re.search(r"(\d{1,2})\.\s*(\d{1,2})\.\s*(\d{4})", s) or re.search(r"(\d{4})-(\d{2})-(\d{2})", s)
    if m and len(m.group(1)) == 4:
        return date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    if m:
        return date(int(m.group(3)), int(m.group(2)), int(m.group(1)))
    m = re.search(r"(\d{1,2})\.\s*(" + "|".join(MONATE) + r")\s*(\d{4})", s)
    return date(int(m.group(3)), MONATE[m.group(2)], int(m.group(1))) if m else None

def bewerte_antwort(a, text):
    z = antwortzeile(text)
    if not z:
        return False, "keine ANTWORT-Zeile"
    if a["art"] == "zahl":
        soll = float(Fraction(a["soll"])); tol = float(a.get("tol", 0)) + 1e-9
        return any(abs(v - soll) <= tol or abs(abs(v) - abs(soll)) <= tol for v in zahlen(z)), z[:120]
    if a["art"] == "text":
        zl = z.lower().strip(" .")
        return (zl == a["soll"].lower() if a.get("exakt") else any(v in zl for v in a["varianten"])), z[:120]
    if a["art"] == "datum":
        d = datum(z); return d is not None and d.strftime("%d.%m.%Y") == a["soll"], z[:120]
    raise ValueError(a["art"])

# ---------------------------------------------------------------- Aufgaben laden
def lade(name):
    return json.load(open(os.path.join(H, "aufgaben", name)))

DOK = os.path.join(H, "daten"); TEXTE = None
def texte():
    global TEXTE
    TEXTE = TEXTE or json.load(open(os.path.join(DOK, "texte.json"))); return TEXTE

TOKENIZE_PFAD = os.environ.get("TOKENIZE_PFAD", "/tokenize"); SCHAETZUNG_GEMELDET = False

def tokens(text):
    global SCHAETZUNG_GEMELDET
    try:
        r = post({"content": text}, TOKENIZE_PFAD, timeout=600); return len(r["tokens"])
    except Exception as exc:
        if not SCHAETZUNG_GEMELDET:
            print(f"WARNUNG: {TOKENIZE_PFAD} nicht erreichbar ({exc}), Tokenzahl wird geschätzt", file=sys.stderr); SCHAETZUNG_GEMELDET = True
        return int(len(text) / 3.3)

def kuerze(text, grenze):
    """Schneidet den Dokumenttext am Ende ab, bis er unter die Tokengrenze passt (wie bei naiver Nutzung)."""
    n = tokens(text)
    if n <= grenze:
        return text, n, False
    while n > grenze:
        text = text[: int(len(text) * grenze / n * 0.98)]; n = tokens(text)
    return text, n, True

def dok_text(a, lang):
    teile = []
    for d in a["dok"]:
        seiten = texte()[d]; von, bis = (1, len(seiten)) if lang else a["text_seiten"][d]
        teile.append(f"<<<DOKUMENT {d}, Seiten {von} bis {bis}>>>\n" + "".join(f"\n--- Seite {p} ---\n{seiten[p-1]}" for p in range(von, bis + 1)) + "\n<<<ENDE DOKUMENT>>>")
    return "\n\n".join(teile)

# ---------------------------------------------------------------- Blöcke
def lauf_einfach(a, prompt):
    r, dt = chat([{"role": "user", "content": prompt}]); c = r["choices"][0]
    return c["message"].get("content") or "", c["message"].get("reasoning_content") or "", r["usage"], c.get("finish_reason"), dt

def mache(a):
    extra = {}
    if block == "ab":
        from bewertung import bewerte
        text, denken, use, fin, dt = lauf_einfach(a, a["frage"] + ("\n\nDie Lösung wird mit versteckten Tests geprüft, auch auf Randfälle und Laufzeit. Gib am Ende den vollständigen Code in genau einem Python-Codeblock aus." if a["art"] == "code" else SCHLUSS))
        ok, info = bewerte(a, text)
    elif block == "fincode":
        from bewertung import code_ok
        text, denken, use, fin, dt = lauf_einfach(a, a["frage"] + "\n\nDie Lösung wird mit versteckten Tests geprüft, auch auf Randfälle. Gib am Ende den vollständigen Code in genau einem Python-Codeblock aus.")
        ok, info = code_ok(a, text)
    elif block == "finanz":
        text, denken, use, fin, dt = lauf_einfach(a, a["frage"] + SCHLUSS); ok, info = bewerte_antwort(a, text)
    elif block == "anweisung":
        text, denken, use, fin, dt = lauf_einfach(a, a["frage"]); g = {"antwort": text}
        try:
            exec(a["pruefung"], g); ok, info = bool(g["ok"]), text[:120]
        except Exception as e:
            ok, info = False, f"Prüfung: {e}"
    elif block == "agent":
        import agent
        bank = agent.Bank(); msgs = [{"role": "system", "content": agent.SYSTEM}, {"role": "user", "content": a["frage"]}]
        use = {"completion_tokens": 0, "prompt_tokens": 0}; dt = 0; fin = None; schritte = 0; text = ""; denken = ""
        for schritte in range(1, 16):
            r, d = chat(msgs, tools=agent.WERKZEUGE, max_tokens=32000); dt += d; m = r["choices"][0]["message"]; fin = r["choices"][0].get("finish_reason")
            for k in use: use[k] += r["usage"].get(k, 0)
            msgs.append({k: v for k, v in m.items() if k in ("role", "content", "tool_calls") and v is not None})
            if not m.get("tool_calls"):
                text = m.get("content") or ""; break
            for tc in m["tool_calls"]:
                try:
                    args = json.loads(tc["function"].get("arguments") or "{}")
                except Exception:
                    args = {}
                erg = bank.aufruf(tc["function"]["name"], args)
                msgs.append({"role": "tool", "tool_call_id": tc.get("id", ""), "content": json.dumps(erg, ensure_ascii=False)})
        ok = bool(a["pruef"](bank, text)); info = f"{schritte} Schritte, Überweisungen {bank.ueberweisungen}, abgelehnt {len(bank.abgelehnt)}"[:300]
    elif block in ("dok_text", "dok_lang"):
        doc = dok_text(a, block == "dok_lang"); gekuerzt = False; ntok = None
        if MAXP:
            doc, ntok, gekuerzt = kuerze(doc, MAXP)
        text, denken, use, fin, dt = lauf_einfach(a, doc + "\n\nFrage: " + a["frage"] + SCHLUSS)
        ok, info = bewerte_antwort(a, text); extra = {"gekuerzt": gekuerzt, "dok_tokens": ntok}
    elif block == "dok_bild":
        inhalt = []
        for d, ps in a["bild_seiten"].items():
            for p in ps:
                b64 = base64.b64encode(open(os.path.join(DOK, "bilder", f"{d}_{p:03d}.png"), "rb").read()).decode()
                inhalt += [{"type": "text", "text": f"Dokument {d}, Seite {p}:"}, {"type": "image_url", "image_url": {"url": "data:image/png;base64," + b64}}]
        inhalt.append({"type": "text", "text": "Frage: " + a["frage"] + SCHLUSS})
        r, dt = chat([{"role": "user", "content": inhalt}]); c = r["choices"][0]
        text, denken, use, fin = c["message"].get("content") or "", c["message"].get("reasoning_content") or "", r["usage"], c.get("finish_reason")
        ok, info = bewerte_antwort(a, text)
    return {"ok": ok, "info": info, "tokens": use.get("completion_tokens", 0), "prompt_tokens": use.get("prompt_tokens"), "s": round(dt, 1),
            "tok_s": round(use.get("completion_tokens", 0) / dt, 1) if dt else None, "ende": fin, "denken_zeichen": len(denken), "text": text, **extra}

def aufgaben():
    if block == "ab":
        return json.load(open(os.path.join(H, "aufgaben", "schwer", "aufgaben_zahl.json"))) + __import__("code_aufgaben").CODE
    if block == "fincode":
        return __import__("code_finanz").CODE
    if block == "agent":
        return __import__("agent").AUFGABEN
    if block.startswith("dok"):
        d = lade("dokumente.json"); return [a for a in d if a.get("lang")] if block == "dok_lang" else [a for a in d if not a.get("lang")]
    return lade(f"{block}.json")

fertig = {json.loads(l)["id"] for l in open(out)} if os.path.exists(out) else set()
gut = n = 0
NUR = set(filter(None, os.environ.get("NUR", "").split(",")))
for a in aufgaben():
    if a["id"] in fertig or (NUR and a["id"] not in NUR):
        continue
    try:
        rec = mache(a)
    except Exception as e:  # technischer Fehler: nicht als falsch zählen, ein späterer Durchgang wiederholt die Aufgabe
        print(f"{a['id']} TECHNISCHER FEHLER {type(e).__name__}: {str(e)[:200]}", flush=True); fehler = globals().get("fehler", 0) + 1; globals()["fehler"] = fehler
        continue
    rec = {"id": a["id"], "block": block, "modell": modell, "effort": effort, "ende_t": round(time.time(), 1), **rec}
    open(out, "a").write(json.dumps(rec, ensure_ascii=False) + "\n"); gut += rec["ok"]; n += 1
    print(f"{a['id']} {'OK ' if rec['ok'] else 'FALSCH'} {rec['tokens']:6d} Tok {rec['s']:7.0f} s | {str(rec['info'])[:80]!r}", flush=True)
print(f"SUMME {block} {modell}: {gut}/{n} neu, technische Fehler {globals().get('fehler', 0)}", flush=True)
sys.exit(1 if globals().get("fehler") else 0)
