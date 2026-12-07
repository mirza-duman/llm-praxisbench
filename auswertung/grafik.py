"""Vergleichsgrafik Qwen4 35B-A3B gegen Qwen3.8-27B für den Post (PNG, 1200 x 1500)."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

plt.rcParams["font.family"] = "Helvetica Neue"

SURFACE = "#ffffff"
TEXT = "#191919"
TEXT2 = "#666666"
GRID = "#e6e6e6"
Q4 = "#257de0"
Q27 = "#f47230"
NAME_Q4 = "Qwen 4 35B-A3B NVFP4 (high)"
NAME_Q27 = "Qwen3.8-27B NVFP4 (xhigh)"

ERG = Path(__file__).resolve().parent.parent / "ergebnisse"
daten = json.load(open(ERG / "auswertung.json"))
w4, w27 = daten["werte"]["q4"], daten["werte"]["q27"]
gesamt4, gesamt27 = daten["gesamt"]["q4"], daten["gesamt"]["q27"]
bloecke = gesamt4["bloecke"]
lang4, lang27 = w4["dok_lang"], w27["dok_lang"]
namen = daten["bloecke"]

# Lesetempo aus tempo.py; Qwen3.8-27B mit denselben Tests am 06.12.2026 gemessen.
t4 = {t["test"]: t for t in json.loads(open(ERG / "tempo.jsonl").read().splitlines()[-1])["tests"]}
lesen4, lesen27 = t4["lesen100k"]["ttft_s"], 24.4

fig = plt.figure(figsize=(8, 10), dpi=150, facecolor=SURFACE)


def zahl(x):
    """Deutsche Schreibweise mit höchstens einer Nachkommastelle."""
    return f"{x:.1f}".rstrip("0").rstrip(".").replace(".", ",")


def stil(ax):
    ax.set_facecolor(SURFACE)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.tick_params(colors=TEXT2, labelsize=8, length=0)
    ax.xaxis.grid(True, color=GRID, linewidth=0.6)
    ax.set_axisbelow(True)


def balken(ax, y, breite, farbe, hoehe):
    """Horizontaler Balken mit kleinem Abstand zur Achse."""
    return ax.barh(y, breite, height=hoehe, color=farbe, edgecolor=SURFACE, linewidth=1.5)


# Kopf
fig.text(0.06, 0.968, "Qwen 4 gegen Qwen3.8-27B: gleiche GPU, gleiche Engine", fontsize=15, weight="bold", color=TEXT)
fig.text(0.06, 0.947, f"{gesamt4['aufgaben']} Praxisaufgaben aus Banking und Finance, je Modell 3 Durchläufe, lokal auf Basalt",
         fontsize=9.5, color=TEXT2)
for i, (farbe, name) in enumerate(((Q4, NAME_Q4), (Q27, NAME_Q27))):
    x = 0.06 + i * 0.42
    fig.patches.append(FancyBboxPatch((x, 0.921), 0.016, 0.011, boxstyle="round,pad=0,rounding_size=0.002",
                                      transform=fig.transFigure, color=farbe))
    fig.text(x + 0.024, 0.922, name, fontsize=9, color=TEXT)

# 1. Trefferquote je Block
ax = fig.add_axes((0.30, 0.51, 0.63, 0.355))
stil(ax)
n = len(bloecke)
for i, b in enumerate(bloecke):
    y = n - 1 - i
    for wert, farbe, off in ((w4[b], Q4, 0.19), (w27[b], Q27, -0.19)):
        anteil = 100 * wert["richtig_mittel"] / wert["aufgaben"]
        balken(ax, y + off, anteil, farbe, 0.36)
        ax.text(anteil + 1.2, y + off, f"{zahl(wert['richtig_mittel'])}/{wert['aufgaben']}", va="center",
                fontsize=7.5, color=TEXT)
ax.set_yticks(range(n))
ax.set_yticklabels([namen[b] for b in reversed(bloecke)], fontsize=8.5, color=TEXT)
ax.set_xlim(0, 112)
ax.set_xticks([0, 25, 50, 75, 100])
ax.set_xticklabels(["0 %", "25 %", "50 %", "75 %", "100 %"])
ax.set_title("Richtige Antworten je Block (Mittel aus 3 Durchläufen)", loc="left", fontsize=10.5,
             color=TEXT, weight="bold", pad=8, x=-0.38)

# 2. Drei Kennzahlen
kennzahlen = [
    (f"Richtig (von {gesamt4['aufgaben']})", gesamt4["richtig_mittel"], gesamt27["richtig_mittel"], "{:.0f}"),
    ("Minuten pro Durchgang", gesamt4["minuten_mittel"], gesamt27["minuten_mittel"], "{:.0f}"),
    ("Wh pro Durchgang (GPU)", gesamt4["wh_mittel"], gesamt27["wh_mittel"], "{:.0f}"),
]
for i, (titel, a, b, fmt) in enumerate(kennzahlen):
    ax = fig.add_axes((0.06 + i * 0.31, 0.30, 0.25, 0.12))
    stil(ax)
    ax.xaxis.grid(False)
    ax.spines["bottom"].set_visible(False)
    ax.set_xticks([])
    ax.set_yticks([])
    groesster = max(a, b)
    for wert, farbe, y in ((a, Q4, 1), (b, Q27, 0)):
        balken(ax, y, wert, farbe, 0.62)
        ax.text(wert + groesster * 0.04, y, fmt.format(wert), va="center", fontsize=11, weight="bold", color=TEXT)
    ax.set_xlim(0, groesster * 1.35)
    ax.set_ylim(-0.6, 1.6)
    ax.set_title(titel, loc="left", fontsize=9, color=TEXT, pad=4)
fig.text(0.06, 0.445, "Gesamt", fontsize=10.5, weight="bold", color=TEXT)

# 3. Tempo im Benchmark selbst (mit Denken): Median Token pro Sekunde je Aufgabe
TEMPO_BLOECKE = ["ab", "finanz", "fincode"]
ax = fig.add_axes((0.30, 0.12, 0.63, 0.12))
stil(ax)
for i, b in enumerate(TEMPO_BLOECKE):
    y = len(TEMPO_BLOECKE) - 1 - i
    for wert, farbe, off in ((w4[b]["tok_s_median"], Q4, 0.19), (w27[b]["tok_s_median"], Q27, -0.19)):
        balken(ax, y + off, wert, farbe, 0.36)
        ax.text(wert + 8, y + off, f"{wert:.0f}", va="center", fontsize=7.5, color=TEXT)
ax.set_yticks(range(len(TEMPO_BLOECKE)))
ax.set_yticklabels([namen[b] for b in reversed(TEMPO_BLOECKE)], fontsize=8.5, color=TEXT)
ax.set_xlim(0, 620)
ax.set_title("Tempo im Benchmark: Token pro Sekunde (Median, mit Denken)", loc="left", fontsize=10.5, color=TEXT,
             weight="bold", pad=8, x=-0.38)
fig.text(0.06, 0.058, f"100.000 Token lesen: {lesen4:.0f} s gegen {lesen27:.0f} s. Zusätzlich, nicht im Gesamt: Bei Dokumenten mit 500K bis 650K\n"
         f"Token beantwortet Qwen 4 mit 1M Kontext {zahl(lang4['richtig_mittel'])} von {lang4['aufgaben']} Fragen, Qwen3.8-27B kann sie mit 262K gar nicht ganz lesen.",
         fontsize=7.5, color=TEXT2, linespacing=1.4)
fig.text(0.06, 0.018, "Aufgaben: Mathe, Logik, Code, Finanzmathe, Finanz-Code, Anweisungstreue, Agent mit Bank-API und Fragen\n"
         "zu öffentlichen Bank-, Aufsichts- und Fondsdokumenten als Text und als Seitenbild.", fontsize=7,
         color=TEXT2, linespacing=1.4)

fig.savefig(ERG / "vergleich.png", facecolor=SURFACE)
print("vergleich.png")
