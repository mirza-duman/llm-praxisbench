"""Auswertung des Praxis-Benchmarks: Trefferquote, Zeit, Tokens und Energie je Modell und Block.

Aufruf: python3 auswertung/auswertung.py ergebnisse/roh ergebnisse/strom_pro4500.jsonl ergebnisse/auswertung.json

Energie: Für jede Aufgabe das Intervall [ende_t - s, ende_t] im NVML-Energiezähler (mJ) der
RTX PRO 4500 (ergebnisse/strom_pro4500.jsonl). Die Aufgaben liefen nacheinander, der Zähler gehört also
zu genau einer Aufgabe. Gemessen wird die ganze Karte einschließlich Grundlast.
"""

import bisect
import json
import statistics
import sys
from collections import defaultdict
from pathlib import Path

MODELLE = {"q27": "Qwen3.8-27B (xhigh)", "q4": "Qwen4 35B-A3B (high)"}
BLOECKE = ["ab", "finanz", "fincode", "anweisung", "agent", "dok_text", "dok_bild", "dok_lang"]
NAMEN = {
    "ab": "Mathe, Logik, Code",
    "finanz": "Finanzmathe",
    "fincode": "Finanz-Code",
    "anweisung": "Anweisungstreue",
    "agent": "Agent mit Bank-API",
    "dok_text": "Dokumente (Text)",
    "dok_bild": "Dokumente (Seitenbilder)",
    "dok_lang": "Langkontext über 262K",
}
RUNDEN = ["r1", "r2", "r3"]
# Nicht im Gesamtwert: Das 27B kann Dokumente über 262K Token gar nicht vollständig lesen, der Block
# zeigt also eine Fähigkeit und keinen fairen Vergleich. Er wird getrennt ausgewiesen.
ZUSATZ = {"dok_lang"}
KARTE = "g1"


def lade_strom(pfad):
    zeiten, zaehler = [], []
    for zeile in open(pfad):
        try:
            d = json.loads(zeile)
            # Gefiltertes Log im Repo: {"t", "w", "mj"}; Rohlog: je Karte ein eigenes Feld.
            zaehler.append(d["mj"] if "mj" in d else d[KARTE]["mj"])
            zeiten.append(d["t"])
        except (ValueError, KeyError):
            continue
    return zeiten, zaehler


def energie_wh(zeiten, zaehler, start, ende):
    """Energie zwischen start und ende aus dem Zähler, linear zwischen den Messpunkten interpoliert."""

    def wert(t):
        i = bisect.bisect_left(zeiten, t)
        if i <= 0 or i >= len(zeiten):
            return None
        t0, t1 = zeiten[i - 1], zeiten[i]
        if t1 - t0 > 30:
            return None
        z0, z1 = zaehler[i - 1], zaehler[i]
        return z0 + (z1 - z0) * (t - t0) / (t1 - t0)

    a, b = wert(start), wert(ende)
    if a is None or b is None or b < a:
        return None
    return (b - a) / 3.6e6


def wh_je_runde(runden):
    """Mittlere Energie je Runde, nur aus Runden, in denen jede Aufgabe einen Messwert hat."""
    vollstaendig = [
        sum(z["wh"] for z in r) for r in runden.values() if all(z["wh"] is not None for z in r)
    ]
    return round(statistics.mean(vollstaendig), 1) if vollstaendig else None


def main():
    erg, strom, aus = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
    zeiten, zaehler = lade_strom(strom)
    daten = defaultdict(lambda: defaultdict(dict))
    for kurz in MODELLE:
        for block in BLOECKE:
            for runde in RUNDEN:
                datei = erg / f"{kurz}-{block}-{runde}.jsonl"
                if not datei.exists():
                    continue
                zeilen = [json.loads(z) for z in open(datei)]
                for z in zeilen:
                    # Die übernommene 27B-Runde r1 der schweren Suite hat keinen Zeitstempel.
                    ende = z.get("ende_t")
                    z["wh"] = energie_wh(zeiten, zaehler, ende - z["s"], ende) if ende else None
                daten[kurz][block][runde] = zeilen

    ergebnis = {"modelle": MODELLE, "bloecke": NAMEN, "werte": {}}
    for kurz in MODELLE:
        je_block = {}
        for block in BLOECKE:
            runden = daten[kurz][block]
            if not runden:
                continue
            richtig = [sum(1 for z in r if z["ok"]) for r in runden.values()]
            anzahl = len(next(iter(runden.values())))
            alle = [z for r in runden.values() for z in r]
            wh = [z["wh"] for z in alle if z["wh"] is not None]
            je_block[block] = {
                "aufgaben": anzahl,
                "runden": len(runden),
                "richtig_mittel": round(statistics.mean(richtig), 2),
                "richtig_min": min(richtig),
                "richtig_max": max(richtig),
                "minuten_mittel": round(statistics.mean(sum(z["s"] for z in r) / 60 for r in runden.values()), 1),
                "sekunden_median": round(statistics.median(z["s"] for z in alle), 1),
                "tokens_median": round(statistics.median(z["tokens"] for z in alle)),
                "tok_s_median": round(statistics.median(z["tok_s"] for z in alle if z.get("tok_s")), 1),
                "wh_je_aufgabe_median": round(statistics.median(wh), 2) if wh else None,
                "wh_je_runde_mittel": wh_je_runde(runden),
                "energie_abdeckung": f"{len(wh)}/{len(alle)}",
            }
        ergebnis["werte"][kurz] = je_block
        vergleich = {b: w for b, w in je_block.items() if b not in ZUSATZ}
        ergebnis.setdefault("gesamt", {})[kurz] = {
            "bloecke": list(vergleich),
            "aufgaben": sum(w["aufgaben"] for w in vergleich.values()),
            "richtig_mittel": round(sum(w["richtig_mittel"] for w in vergleich.values()), 1),
            "minuten_mittel": round(sum(w["minuten_mittel"] for w in vergleich.values()), 1),
            "wh_mittel": round(sum(w["wh_je_runde_mittel"] for w in vergleich.values()), 1),
        }

    json.dump(ergebnis, open(aus, "w"), ensure_ascii=False, indent=1)

    for kurz, name in MODELLE.items():
        print(f"\n## {name}\n")
        print("| Block | Richtig (Mittel, Spanne) | Minuten je Runde | Median s/Aufgabe | Median Tokens | Median tok/s | Median Wh/Aufgabe | Wh je Runde |")
        print("|---|---|---|---|---|---|---|---|")
        for block, w in ergebnis["werte"][kurz].items():
            print(
                f"| {NAMEN[block]} | {w['richtig_mittel']:g}/{w['aufgaben']} ({w['richtig_min']}–{w['richtig_max']}) "
                f"| {w['minuten_mittel']} | {w['sekunden_median']} | {w['tokens_median']} | {w['tok_s_median']} "
                f"| {w['wh_je_aufgabe_median']} | {w['wh_je_runde_mittel']} |"
            )
        g = ergebnis["gesamt"][kurz]
        print(f"| **Gesamt ohne Langkontext** | **{g['richtig_mittel']:g}/{g['aufgaben']}** | **{g['minuten_mittel']:.0f}** "
              f"| | | | | **{g['wh_mittel']:.0f}** |")


if __name__ == "__main__":
    main()
