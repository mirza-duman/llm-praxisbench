"""Lädt die öffentlichen Dokumente und bereitet sie für den Benchmark auf.

Aufruf: python3 dokumente/aufbereiten.py

- lädt jede Datei aus quellen.tsv nach dokumente/pdf/ und prüft die SHA-256-Summe,
- schreibt daten/texte.json: je Dokument eine Liste mit dem Text jeder Seite (pdftotext),
- rendert die Seiten, die der Block dok_bild nutzt, als PNG mit 110 dpi nach daten/bilder/.

Braucht curl und poppler (pdftotext, pdftoppm). EUR-Lex lässt automatische Downloads oft nicht
durch; dann nennt das Skript die Datei, die im Browser geladen und unter dokumente/pdf/ abgelegt
werden muss, und läuft beim nächsten Aufruf weiter. Weicht eine Prüfsumme ab, hat der Herausgeber
die Datei geändert; die Antworten in aufgaben/dokumente.json beziehen sich auf die Fassung
mit der angegebenen Summe.
"""

import csv
import hashlib
import json
import os
import subprocess
import sys
import time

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


def ist_pdf(pfad):
    with open(pfad, "rb") as f:
        return f.read(5) == b"%PDF-"


def laden(url, ziel, versuche=6):
    """Lädt eine Datei. EUR-Lex antwortet anfangs oft mit 202 und einer HTML-Seite, daher wiederholen."""
    for versuch in range(versuche):
        subprocess.run(["curl", "-sSL", "--retry", "3", "-A", "Mozilla/5.0", "-o", ziel, url], check=True)
        if ist_pdf(ziel):
            return True
        os.remove(ziel)
        if versuch < versuche - 1:
            time.sleep(30)
    return False


def main():
    os.makedirs(PDF, exist_ok=True)
    os.makedirs(BILDER, exist_ok=True)
    quellen = list(csv.DictReader(open(os.path.join(H, "quellen.tsv")), delimiter="\t"))
    abweichend, fehlend = [], []
    for q in quellen:
        ziel = os.path.join(PDF, q["datei"])
        if not os.path.exists(ziel) or not ist_pdf(ziel):
            if not laden(q["url"], ziel):
                fehlend.append(q)
                continue
        if sha256(ziel) != q["sha256"]:
            abweichend.append(q["datei"])
    if fehlend:
        # EUR-Lex schützt Downloads mit einer Browser-Prüfung; dann hilft nur der Download im Browser.
        print("Diese Dateien bitte im Browser laden und unter dokumente/pdf/ speichern:", file=sys.stderr)
        for q in fehlend:
            print(f"  {q['datei']}  <-  {q['url']}", file=sys.stderr)
        sys.exit(1)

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
