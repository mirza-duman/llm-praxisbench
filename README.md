# Praxis-Benchmark: Qwen 4 35B-A3B gegen Qwen3.8-27B

Ein deutschsprachiger Benchmark mit 115 Aufgaben aus Banking und Finance, gerechnet lokal auf einer Grafikkarte mit der Engine Basalt, dazu 7 Fragen zu sehr langen Dokumenten. Beide Modelle laufen auf derselben Karte, mit derselben Engine und als NVFP4. Jedes Modell hat alle Aufgaben dreimal gelöst.

![Vergleich](ergebnisse/vergleich.png)

## Ergebnis

Mittelwert aus drei Durchläufen, in Klammern die Spanne:

| Block | Aufgaben | Qwen 4 35B-A3B (high) | Qwen3.8-27B (xhigh) |
| --- | ---: | ---: | ---: |
| Mathe, Logik, Code | 23 | 20,0 (19–21) | 21,3 (21–22) |
| Finanzmathe | 14 | 14,0 (14–14) | 13,3 (13–14) |
| Finanz-Code | 4 | 3,3 (2–4) | 3,7 (3–4) |
| Anweisungstreue | 10 | 9,7 (9–10) | 9,7 (9–10) |
| Agent mit Bank-API | 8 | 7,3 (7–8) | 7,3 (7–8) |
| Dokumente als Text | 28 | 27,0 (26–28) | 26,7 (26–28) |
| Dokumente als Seitenbild | 28 | 26,7 (26–27) | 25,0 (25–25) |
| **Gesamt** | **115** | **108** | **107** |
| Minuten pro Durchgang | | 29 | 165 |
| Energie der GPU pro Durchgang | | 93 Wh | 553 Wh |

Zusätzlich, nicht im Gesamt:

| Block | Aufgaben | Qwen 4 35B-A3B (high) | Qwen3.8-27B (xhigh) |
| --- | ---: | ---: | ---: |
| Langkontext über 262K | 7 | 7,0 (7–7) | 0,0 (0–0) |
| Minuten pro Durchgang | | 10 | 31 |
| Energie der GPU pro Durchgang | | 25 Wh | 102 Wh |

Der Langkontext zählt nicht zum Gesamt, weil das 27B mit 262K Token die Dokumente mit 500K bis 650K Token gar nicht vollständig lesen kann. Der Block zeigt also, was ein 1M-Kontext auf derselben Karte möglich macht, und ist kein fairer Vergleich der Antwortqualität.

Tempo im Benchmark selbst, mit Denken (Median der Token pro Sekunde je Aufgabe):

| Block | Qwen 4 35B-A3B (high) | Qwen3.8-27B (xhigh) |
| --- | ---: | ---: |
| Mathe, Logik, Code | 402 | 134 |
| Finanzmathe | 534 | 171 |
| Finanz-Code | 346 | 127 |

Zum Vergleich das reine Schreibtempo mit ausgeschaltetem Denken (`tempo.py`). Es zeigt die Engine ohne den Einfluss, wie lange ein Modell nachdenkt:

| Test | Qwen 4 35B-A3B | Qwen3.8-27B |
| --- | ---: | ---: |
| Chat (1.200 Token) | 286 | 104 |
| JSON mit Schema (2.000 Token) | 378 | 290 |
| Prosa (1.200 Token) | 206 | 78 |
| 100.000 Token lesen (Zeit bis zum ersten Token) | 6 s | 24 s |

Die vollständige Auswertung mit Medianen von Zeit, Tokens, Tempo und Energie je Aufgabe steht in [`ergebnisse/auswertung.json`](ergebnisse/auswertung.json), die Rohdaten jeder Aufgabe in [`ergebnisse/roh/`](ergebnisse/roh/).

## Die Blöcke

| Block | Inhalt | Bewertung |
| --- | --- | --- |
| Mathe, Logik, Code | 12 Rechenaufgaben, 2 Rätsel mit Wahrheitssagern und Lügnern, 1 Zahlenschloss, 8 Code-Aufgaben | Zahl gegen per Code berechnete Lösung, Code gegen versteckte Tests |
| Finanzmathe | Annuitäten, Effektivzins, Barwert, Rendite, Zinseszins und Ähnliches | Zahl mit Toleranz, Lösungen per Code berechnet |
| Finanz-Code | IBAN erzeugen und prüfen, Tilgungsplan mit kaufmännischer Rundung, XIRR, Zinstagekonventionen | Versteckte Tests |
| Anweisungstreue | Format-, Längen- und Stilvorgaben | Jede Aufgabe hat eine eigene Prüffunktion |
| Agent mit Bank-API | Simulierte Bank mit Werkzeugen für Konten, Umsätze, Überweisungen und Wechselkurse, darunter ungültige IBAN und fehlende Deckung | Zustand der simulierten Bank nach dem Lauf und Antworttext |
| Dokumente als Text | Fragen zu öffentlichen Geschäfts-, Offenlegungs- und Fondsberichten, Produktbedingungen und Aufsichtstexten, mit den relevanten Seiten als Text | Zahl mit Toleranz, Datum oder Begriff |
| Dokumente als Seitenbild | Dieselben Fragen, die Seiten als Bild statt als Text | wie oben |
| Langkontext | Fragen zu einem ganzen Geschäftsbericht (rund 500.000 Token) und zur konsolidierten CRR (rund 650.000 Token) | wie oben |

Jede Antwort endet mit einer Zeile `ANTWORT: …`, die Bewertung liest nur diese Zeile. Zahlen werden in deutscher und englischer Schreibweise erkannt.

## Aufbau

- Grafikkarte: NVIDIA RTX PRO 4500 Blackwell mit 32 GB, für jedes Modell allein
- Engine: Basalt 0.7.0, KV-Cache int8, Konfigurationen in [`engine/`](engine/)
- Qwen 4 35B-A3B NVFP4 mit 1M Kontext und Reasoning `high`
- Qwen3.8-27B NVFP4 mit 262K Kontext und Reasoning `xhigh`
- Sampling: Temperatur 1,0, top_p 0,95, top_k 20
- Höchstens 100.000 Ausgabetoken je Aufgabe, bei den Dokumentblöcken 40.000
- Für das 27B kürzt der Lauf Dokumente auf 220.000 Token, damit Frage und Antwort ins Kontextfenster passen. Beim Langkontext fehlt dem 27B damit der größte Teil des Dokuments, das ist der Zweck dieses Blocks.
- Energie: NVML-Energiezähler der Karte alle 2 Sekunden ([`ergebnisse/strom_pro4500.jsonl`](ergebnisse/strom_pro4500.jsonl)), je Aufgabe das Intervall von Start bis Ende. Gemessen wird die ganze Karte einschließlich Grundlast. Die Aufgaben liefen nacheinander.

## Selbst laufen lassen

Voraussetzungen: Python 3.11 oder neuer, curl, poppler und ein OpenAI-kompatibler Server mit `/v1/chat/completions`. Für das Kürzen langer Dokumente (`MAX_PROMPT`) braucht der Lauf zusätzlich einen Tokenizer-Endpunkt, Standard ist `/tokenize`. Hinter llama-swap lautet er `/upstream/<modell>/tokenize` und wird über `TOKENIZE_PFAD` gesetzt.

```bash
# Dokumente laden und aufbereiten (Text je Seite und Seitenbilder)
python3 dokumente/aufbereiten.py

# Ein Block, eine Runde
URL=http://127.0.0.1:8080 python3 praxis_lauf.py finanz <modell> high ergebnisse/roh/q4-finanz-r1.jsonl

# Dokumentblöcke für ein Modell mit kleinerem Kontext
URL=http://127.0.0.1:8080 TOKENIZE_PFAD=/tokenize MAX_TOKENS=40000 MAX_PROMPT=220000 python3 praxis_lauf.py dok_lang <modell> xhigh ergebnisse/roh/q27-dok_lang-r1.jsonl

# Tempo
URL=http://127.0.0.1:8080 python3 tempo.py <modell> ergebnisse/tempo.jsonl

# Auswertung und Grafik
python3 auswertung/auswertung.py ergebnisse/roh ergebnisse/strom_pro4500.jsonl ergebnisse/auswertung.json
python3 auswertung/grafik.py
```

Blöcke: `ab` (Mathe, Logik, Code), `finanz`, `fincode`, `anweisung`, `agent`, `dok_text`, `dok_bild`, `dok_lang`. Ein Lauf setzt nach einem Abbruch fort und überspringt erledigte Aufgaben. Technische Fehler werden nicht als falsch gezählt, sondern beim nächsten Lauf wiederholt.

Die Aufgaben mit berechneten Lösungen erzeugen die Skripte in [`erzeugen/`](erzeugen/) und [`aufgaben/schwer/erzeugen.py`](aufgaben/schwer/erzeugen.py).

## Hinweise

- Die Dokumente gehören ihren Herausgebern und liegen nicht im Repository. [`dokumente/quellen.tsv`](dokumente/quellen.tsv) enthält die Links und Prüfsummen der verwendeten Fassungen. Ändert ein Herausgeber eine Datei, meldet `aufbereiten.py` das.
- Die erste Runde von Mathe, Logik, Code des 27B stammt aus einem früheren Lauf mit denselben Aufgaben und Einstellungen. Für diese Runde gibt es keine Energiewerte, die Energie des Blocks ist das Mittel der Runden 2 und 3.
- Die veröffentlichten Tempowerte wurden mit gleich langen Texten aus anderen öffentlichen Berichten gemessen. `tempo.py` nutzt die Dokumente dieses Benchmarks, die Werte sind damit vergleichbar, aber nicht identisch.
- Drei Durchläufe zeigen die Streuung, sind aber keine große Stichprobe. Einzelne Aufgaben kippen zwischen den Runden.
- EUR-Lex lässt automatische Downloads oft nicht durch. Dann nennt `aufbereiten.py` die Datei, die im Browser geladen und unter `dokumente/pdf/` abgelegt werden muss.

## Lizenz

MIT, siehe [LICENSE](LICENSE). Das gilt für Code, Aufgaben und Ergebnisse, nicht für die verlinkten Dokumente.

---

## English summary

A German-language benchmark with 115 tasks from banking and finance: financial math, finance code with hidden tests, instruction following, a tool-using agent against a simulated bank API, and questions on public bank, fund and regulatory documents as text and as page images. Seven extra questions on full documents of 500K to 650K tokens are reported separately. Qwen 4 35B-A3B (NVFP4, reasoning `high`) and Qwen3.8-27B (NVFP4, reasoning `xhigh`) ran on the same NVIDIA RTX PRO 4500 Blackwell (32 GB) with the Basalt engine, three runs each. Qwen 4 solved 108 of 115 tasks on average, Qwen3.8-27B 107, at roughly three times the token rate with thinking enabled, in 29 instead of 165 minutes per run and with 93 instead of 553 Wh of GPU energy. On the long documents Qwen 4 (1M context) answered all 7 questions; Qwen3.8-27B (262K context) cannot read them in full and is therefore not compared there. All tasks, scripts, raw results and the evaluation are in this repository; the documents are linked with checksums. License: MIT.
