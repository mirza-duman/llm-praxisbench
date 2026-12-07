"""Tempomessung ohne Denken: Schreibtempo (Chat, JSON, Prosa) und Lesetempo (8K und 100K Token).

Aufruf: URL=http://127.0.0.1:8080 python3 tempo.py <modell> <ausgabe.jsonl>

Jeder Test läuft zweimal, gewertet wird der zweite Lauf (der erste wärmt auf). Die Lesetests
nutzen den Text der öffentlichen Dokumente aus daten/texte.json (siehe dokumente/aufbereiten.py)
und verstecken darin eine Kennziffer. Eine eindeutige erste Zeile verhindert, dass ein
gespeicherter Gesprächsanfang greift.
"""

import json
import os
import sys
import time
import urllib.request

H = os.path.dirname(os.path.abspath(__file__))
URL = os.environ.get("URL", "http://127.0.0.1:8080")
TESTS = ["gespraech", "struktur", "prosa", "lesen8k", "lesen100k"]
ZEICHEN_JE_TOKEN = 3.9

ITEM = {
    "type": "object",
    "properties": {"name": {"type": "string"}, "wert": {"type": "string"}, "einheit": {"type": "string"}},
    "required": ["name", "wert", "einheit"],
    "additionalProperties": False,
}
SCHEMA = {
    "type": "json_schema",
    "json_schema": {
        "name": "kennzahlen",
        "schema": {
            "type": "object",
            "properties": {"kennzahlen": {"type": "array", "items": ITEM}},
            "required": ["kennzahlen"],
            "additionalProperties": False,
        },
    },
}


def fliesstext(tokens):
    """Ungefähr `tokens` Token Text aus den öffentlichen Dokumenten, mit versteckter Kennziffer."""
    texte = json.load(open(os.path.join(H, "daten", "texte.json")))
    seiten = [s for dok in texte.values() for s in dok if s.strip()]
    ziel = int(tokens * ZEICHEN_JE_TOKEN)
    text, i = "", 0
    while len(text) < ziel:
        text += seiten[i % len(seiten)]
        i += 1
    text = text[:ziel]
    mitte = len(text) * 2 // 3
    return text[:mitte] + "\nDie geheime Kennziffer lautet 7341-K.\n" + text[mitte:]


def body(name):
    if name == "gespraech":
        frage = ("Erkläre einem neuen Kollegen ausführlich, wie ein Mixture-of-Experts-Sprachmodell funktioniert, "
                 "was Routing, Experten und aktive Parameter sind und welche Vor- und Nachteile das beim Betrieb "
                 "auf einer einzelnen Grafikkarte hat.")
        return {"messages": [{"role": "user", "content": frage}], "max_tokens": 1200}
    if name == "struktur":
        inhalt = fliesstext(8000) + "\n\nListe alle Kennzahlen aus dem Text mit Name, Wert und Einheit auf, mindestens 40."
        return {"messages": [{"role": "user", "content": inhalt}], "max_tokens": 3000, "response_format": SCHEMA}
    if name == "prosa":
        frage = ("Schreibe eine lange, ruhige Kurzgeschichte über einen Leuchtturmwärter an der Nordsee, "
                 "der einen Winter lang allein ist.")
        return {"messages": [{"role": "user", "content": frage}], "max_tokens": 1200}
    n = {"lesen8k": 8000, "lesen100k": 100000}[name]
    inhalt = f"Lauf {time.time_ns()}\n\n" + fliesstext(n) + "\n\nNenne nur die geheime Kennziffer aus dem Text."
    return {"messages": [{"role": "user", "content": inhalt}], "max_tokens": 40}


def frage(modell, name):
    daten = {
        "model": modell,
        "temperature": 0,
        "stream": True,
        "stream_options": {"include_usage": True},
        "reasoning_effort": "off",
        "chat_template_kwargs": {"enable_thinking": False},
        **body(name),
    }
    anfrage = urllib.request.Request(URL + "/v1/chat/completions", json.dumps(daten).encode(),
                                     {"Content-Type": "application/json"})
    t0 = time.time()
    erstes = letztes = None
    text, nutzung = "", {}
    for roh in urllib.request.urlopen(anfrage, timeout=3600):
        zeile = roh.decode(errors="replace").strip()
        if not zeile.startswith("data:") or zeile == "data: [DONE]":
            continue
        d = json.loads(zeile[5:])
        nutzung = d.get("usage") or nutzung
        for c in d.get("choices", []):
            delta = c.get("delta") or {}
            stueck = (delta.get("content") or "") + (delta.get("reasoning_content") or "")
            if stueck:
                erstes = erstes or time.time()
                letztes = time.time()
                text += stueck
    n = nutzung.get("completion_tokens", 0)
    ttft = (erstes or time.time()) - t0
    ergebnis = {
        "test": name,
        "prompt": nutzung.get("prompt_tokens"),
        "out": n,
        "ttft_s": round(ttft, 2),
        "lesen_tps": round(nutzung.get("prompt_tokens", 0) / ttft) if ttft else None,
        "schreiben_tps": round((n - 1) / (letztes - erstes), 1) if erstes and letztes and letztes > erstes else None,
    }
    if name.startswith("lesen"):
        ergebnis["kennziffer"] = "7341-K" in text
    return ergebnis


def main():
    modell, aus = sys.argv[1], sys.argv[2]
    ergebnis = {"name": modell, "tests": []}
    for name in TESTS:
        frage(modell, name)
        ergebnis["tests"].append(frage(modell, name))
        print(json.dumps(ergebnis["tests"][-1], ensure_ascii=False), flush=True)
    open(aus, "a").write(json.dumps(ergebnis, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
