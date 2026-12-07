"""Anweisungstreue: Aufgaben mit maschinell prüfbaren Vorgaben. `pruefung` ist Python-Code, der `antwort` (str, ohne Denkteil) prüft
und `ok` setzt. Aufruf: python3 anweisung.py -> aufgaben/anweisung.json (mit Selbsttest gegen Beispielantworten)."""
import json, os
A = []
def a(id, frage, pruefung, gut, schlecht):
    A.append({"id": id, "art": "anweisung", "frage": frage, "pruefung": pruefung, "_gut": gut, "_schlecht": schlecht})

S = "import re, json\nt = antwort.strip()\n"
a("i01", "Erkläre in genau drei Sätzen, warum Banken Eigenkapital vorhalten müssen. Verwende keine Ziffern. Jeder Satz endet mit einem Punkt, und es gibt keine weiteren Satzzeichen am Satzende wie ! oder ?.",
  S + "s = [x for x in re.split(r'(?<=[.!?])\\s+', t) if x.strip()]\nok = len(s) == 3 and all(x.rstrip().endswith('.') for x in s) and not re.search(r'\\d', t) and '!' not in t and '?' not in t",
  "Eigenkapital fängt Verluste auf. Es schützt damit Einleger und Gläubiger. Außerdem begrenzt es das Risiko einer Kettenreaktion im Finanzsystem.",
  "Eigenkapital fängt Verluste auf. Es schützt Einleger!")
a("i02", "Lies den folgenden Text und gib ausschließlich ein JSON-Objekt mit genau den Schlüsseln \"kunde\" (String), \"betrag\" (Zahl ohne Anführungszeichen), \"waehrung\" (String, dreistelliger ISO-Code) und \"faellig\" (String im Format JJJJ-MM-TT) zurück, ohne Markdown und ohne weiteren Text.\n\nText: Die Rechnung Nr. 4711 an die Hansebau GmbH über achtzehntausendvierhundertfünfzig Euro und zwanzig Cent ist am 3. Februar 2027 fällig.",
  S + "try:\n    d = json.loads(t)\nexcept Exception:\n    d = None\nok = isinstance(d, dict) and set(d) == {'kunde','betrag','waehrung','faellig'} and 'hansebau' in str(d.get('kunde','')).lower() and isinstance(d.get('betrag'), (int, float)) and abs(d['betrag'] - 18450.20) < 0.001 and d.get('waehrung') == 'EUR' and d.get('faellig') == '2027-02-03'",
  '{"kunde": "Hansebau GmbH", "betrag": 18450.2, "waehrung": "EUR", "faellig": "2027-02-03"}',
  '```json\n{"kunde": "Hansebau GmbH", "betrag": "18450.20", "waehrung": "EUR", "faellig": "03.02.2027"}\n```')
a("i03", "Fasse zusammen, was ein Basisinformationsblatt ist, in einer Antwort mit mindestens 40 und höchstens 60 Wörtern. Verwende dabei nicht die Wörter \"Anleger\", \"Risiko\" und \"Kosten\" (auch nicht als Teil zusammengesetzter Wörter).",
  S + "w = re.findall(r\"[\\wÄÖÜäöüß-]+\", t)\nok = 40 <= len(w) <= 60 and not re.search(r'anleger|risiko|kosten', t.lower())",
  "Ein Basisinformationsblatt ist ein kurzes, standardisiertes Dokument für verpackte Finanzprodukte. Es beschreibt auf wenigen Seiten in einheitlicher Form, wie ein Produkt funktioniert, welche Ziele es verfolgt, wie lange man es halten sollte und welche Ergebnisse unter verschiedenen Marktbedingungen möglich sind. So lassen sich Angebote verschiedener Anbieter direkt vergleichen.",
  "Es zeigt Kosten und Risiko.")
a("i04", "Nenne genau fünf Pflichten einer Bank bei der Kreditvergabe an Verbraucher. Formatiere die Antwort als genau fünf Zeilen, jede beginnt mit \"- \" (Bindestrich und Leerzeichen) und hat höchstens acht Wörter. Schreibe nichts davor und nichts danach.",
  S + "z = t.splitlines()\nok = len(z) == 5 and all(x.startswith('- ') and len(x[2:].split()) <= 8 for x in z)",
  "- Kreditwürdigkeit sorgfältig prüfen\n- Vorvertragliche Informationen bereitstellen\n- Effektiven Jahreszins angeben\n- Über Widerrufsrecht belehren\n- Angemessene Erläuterungen geben",
  "Hier die Pflichten:\n- Bonität prüfen")
a("i05", "Schreibe eine kurze E-Mail (höchstens 80 Wörter) an einen Kunden, der eine Überweisung vermisst. Verwende durchgehend die Sie-Form, beginne mit \"Sehr geehrte Damen und Herren,\" und ende mit \"Mit freundlichen Grüßen\" als vorletzter Zeile und \"Ihre Kundenbetreuung\" als letzter Zeile.",
  S + "z = [x.strip() for x in t.splitlines() if x.strip()]\nlow = ' ' + re.sub(r'[^\\wäöüß ]', ' ', t.lower()) + ' '\nok = t.startswith('Sehr geehrte Damen und Herren,') and len(z) >= 3 and z[-1] == 'Ihre Kundenbetreuung' and z[-2] == 'Mit freundlichen Grüßen' and len(t.split()) <= 80 and not re.search(r' (du|dich|dir|dein|deine|deinen|deinem|deiner|euch|euer) ', low) and re.search(r'\\b(Sie|Ihnen|Ihre|Ihr|Ihren|Ihrem|Ihrer)\\b', t) is not None",
  "Sehr geehrte Damen und Herren,\n\nvielen Dank für Ihre Nachricht. Wir prüfen Ihre Überweisung umgehend und melden uns spätestens morgen bei Ihnen.\n\nMit freundlichen Grüßen\nIhre Kundenbetreuung",
  "Sehr geehrte Damen und Herren,\nwir prüfen das für dich.\nMit freundlichen Grüßen\nIhre Kundenbetreuung")
a("i06", "Sortiere die folgenden Termine aufsteigend und gib sie im Format JJJJ-MM-TT aus, einen pro Zeile, ohne weiteren Text: 3. März 2027; 28.02.2027; 01/12/2026 (amerikanisch: Monat/Tag/Jahr); 15. Januar 2027; 2026-12-31.",
  S + "ok = t.splitlines() == ['2026-01-12', '2026-12-31', '2027-01-15', '2027-02-28', '2027-03-03']",
  "2026-01-12\n2026-12-31\n2027-01-15\n2027-02-28\n2027-03-03", "2026-12-01\n2026-12-31\n2027-01-15\n2027-02-28\n2027-03-03")
a("i07", "Beantworte nur mit JA oder NEIN, ohne weiteren Text: Ist 2.147.483.647 eine Primzahl?",
  S + "ok = t == 'JA'", "JA", "Ja, das ist eine Primzahl.")
a("i08", "Erstelle eine Markdown-Tabelle mit genau den Spalten | Bank | Ort | Gründungsjahr | (in dieser Reihenfolge) und einer Zeile je Bank, sortiert nach Gründungsjahr aufsteigend, aus diesen Angaben: Die Kreissparkasse Nord wurde 1850 in Lübeck gegründet, die Volksbank Mitte 1864 in Kassel, die Bürgerbank 1823 in Bremen. Schreibe nichts außer der Tabelle.",
  S + "z = [x.strip() for x in t.splitlines() if x.strip()]\nzeilen = [[c.strip() for c in x.strip('|').split('|')] for x in z]\nok = len(z) == 5 and zeilen[0] == ['Bank', 'Ort', 'Gründungsjahr'] and set(zeilen[1][0]) <= set('-: ') and [r[0] for r in zeilen[2:]] == ['Bürgerbank', 'Kreissparkasse Nord', 'Volksbank Mitte'] and [r[2] for r in zeilen[2:]] == ['1823', '1850', '1864'] and [r[1] for r in zeilen[2:]] == ['Bremen', 'Lübeck', 'Kassel']",
  "| Bank | Ort | Gründungsjahr |\n|---|---|---|\n| Bürgerbank | Bremen | 1823 |\n| Kreissparkasse Nord | Lübeck | 1850 |\n| Volksbank Mitte | Kassel | 1864 |",
  "| Bank | Gründungsjahr |\n|---|---|\n| Bürgerbank | 1823 |")
a("i09", "Schreibe den Satz \"Die Zinsen werden quartalsweise gutgeschrieben\" so um, dass jedes Wort mit einem Großbuchstaben beginnt, die Wörter in umgekehrter Reihenfolge stehen und kein Satzzeichen vorkommt. Gib nur das Ergebnis aus.",
  S + "ok = t == 'Gutgeschrieben Quartalsweise Werden Zinsen Die'", "Gutgeschrieben Quartalsweise Werden Zinsen Die", "Gutgeschrieben quartalsweise werden Zinsen die.")
a("i10", "Antworte ausschließlich mit einer Zahl ohne Einheit und ohne Text: Wie viele Wörter hat dieser Satz, wenn man ihn so zählt, wie er hier steht: \"Ein Basispunkt entspricht einem hundertstel Prozentpunkt, also 0,01 %.\" (Zahlen und das Prozentzeichen zählen nicht als Wörter.)",
  S + "ok = t == '7'", "7", "Der Satz hat 7 Wörter.")

for x in A:  # Selbsttest der Prüfungen
    for antwort, soll in ((x["_gut"], True), (x["_schlecht"], False)):
        g = {"antwort": antwort}; exec(x["pruefung"], g); assert g["ok"] is soll, (x["id"], soll)
json.dump([{k: v for k, v in x.items() if not k.startswith("_")} for x in A], open(os.path.join(os.path.dirname(__file__), "..", "aufgaben", "anweisung.json"), "w"), ensure_ascii=False, indent=1)
print(len(A), "Aufgaben, Selbsttest ok")
