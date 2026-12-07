"""Lädt die öffentlichen Dokumente und bereitet sie für den Benchmark auf.

Aufruf: python3 dokumente/aufbereiten.py

- lädt jede Datei aus quellen.tsv nach dokumente/pdf/ und prüft die SHA-256-Summe,
- schreibt daten/texte.json: je Dokument eine Liste mit dem Text jeder Seite (pdftotext),
- rendert die Seiten, die der Block dok_bild nutzt, als PNG mit 110 dpi nach daten/bilder/.

Braucht curl und poppler (pdftotext, pdftoppm). Weicht eine Prüfsumme ab, hat der Herausgeber
die Datei geändert; die Antworten in aufgaben/dokumente.json beziehen sich auf die Fassung
mit der angegebenen Summe.
"""

import csv
import hashlib
import json
import os
import subprocess
import sys

H = os.path.dirname(os.path.abspath(__file__))
WURZEL = os.path.dirname(H)
PDF = os.path.join(H, "pdf")
DATEN = os.path.join(WURZEL, "daten")
BILDER = os.path.join(DATEN, "bilder")


def sha256(pfad):
    h = hashlib.sha256()
    with open(pfad, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def main():
    os.makedirs(PDF, exist_ok=True)
    os.makedirs(BILDER, exist_ok=True)
    quellen = list(csv.DictReader(open(os.path.join(H, "quellen.tsv")), delimiter="\t"))
    abweichend = []
    for q in quellen:
        ziel = os.path.join(PDF, q["datei"])
        if not os.path.exists(ziel):
            subprocess.run(["curl", "-sSL", "--retry", "3", "-A", "Mozilla/5.0", "-o", ziel, q["url"]], check=True)
        if sha256(ziel) != q["sha256"]:
            abweichend.append(q["datei"])

    texte = {}
    for q in quellen:
        name = q["datei"].removesuffix(".pdf")
        pfad = os.path.join(PDF, q["datei"])
        seiten = int(q["seiten"])
        texte[name] = [
            subprocess.run(["pdftotext", "-f", str(p), "-l", str(p), "-enc", "UTF-8", pfad, "-"],
                           capture_output=True, text=True, check=True).stdout
            for p in range(1, seiten + 1)
        ]
    json.dump(texte, open(os.path.join(DATEN, "texte.json"), "w"), ensure_ascii=False)

    aufgaben = json.load(open(os.path.join(WURZEL, "aufgaben", "dokumente.json")))
    seiten = {(d, p) for a in aufgaben for d, ps in (a.get("bild_seiten") or {}).items() for p in ps}
    for d, p in sorted(seiten):
        ziel = os.path.join(BILDER, f"{d}_{p:03d}")
        if not os.path.exists(ziel + ".png"):
            subprocess.run(["pdftoppm", "-r", "110", "-png", "-singlefile", "-f", str(p), "-l", str(p),
                            os.path.join(PDF, d + ".pdf"), ziel], check=True)

    print(f"{len(texte)} Dokumente, {len(seiten)} Seitenbilder")
    if abweichend:
        print("Abweichende Prüfsumme (neue Fassung beim Herausgeber):", ", ".join(abweichend), file=sys.stderr)


if __name__ == "__main__":
    main()
