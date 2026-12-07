"""Agent-Block: simulierte Bank-API mit Werkzeugen. Bewertet wird der Endzustand (ausgeführte Überweisungen) und die Antwort."""
import copy, json, re

def iban(blz, konto):
    bban = blz + konto.zfill(10); n = int("".join(str(int(c, 36)) for c in bban + "DE00")); return f"DE{98 - n % 97:02d}{bban}"
def iban_ok(s):
    s = s.replace(" ", "").upper()
    return len(s) == 22 and s.startswith("DE") and s[2:].isdigit() and int("".join(str(int(c, 36)) for c in s[4:] + s[:4])) % 97 == 1

GIRO, TAGES = iban("10050000", "4711001"), iban("10050000", "4711002")
STADTWERKE, REWE_IB, MIETE, LISA = iban("20050550", "1234567"), iban("37040044", "9988776"), iban("37040044", "532013000"), iban("50010517", "5432109876")
KONTEN = [{"id": "G1", "name": "Girokonto", "iban": GIRO, "saldo": 3210.55}, {"id": "T1", "name": "Tagesgeldkonto", "iban": TAGES, "saldo": 12345.67}]
U = []
def u(konto, datum, betrag, art, gegen, gib, zweck):
    U.append({"konto_id": konto, "datum": datum, "betrag": betrag, "art": art, "gegenpartei": gegen, "iban_gegenpartei": gib, "verwendungszweck": zweck})
u("G1", "2026-10-01", -1150.00, "Dauerauftrag", "Hausverwaltung Meyer", MIETE, "Miete Oktober")
u("G1", "2026-10-03", -84.37, "Kartenzahlung", "REWE Markt GmbH", REWE_IB, "REWE SAGT DANKE 0310")
u("G1", "2026-10-05", -129.00, "Lastschrift", "Stadtwerke Nordstadt", STADTWERKE, "Abschlag Strom/Gas Oktober")
u("G1", "2026-10-11", -64.99, "Lastschrift", "Telekom Deutschland", iban("70070010", "1111111"), "Mobilfunk 10/2026")
u("G1", "2026-10-15", -312.40, "Lastschrift", "Allianz Versicherungs-AG", iban("70080000", "2222222"), "Kfz-Versicherung")
u("G1", "2026-10-20", 3480.12, "Gutschrift", "Arbeitgeber Nord GmbH", iban("20040000", "3333333"), "Gehalt Oktober")
u("G1", "2026-10-24", -100.00, "Lastschrift", "Sportverein Nordstadt", iban("20050550", "4444444"), "Jahresbeitrag")
u("G1", "2026-10-28", -45.80, "Kartenzahlung", "REWE Markt GmbH", REWE_IB, "REWE SAGT DANKE 2810")
u("G1", "2026-11-01", -1150.00, "Dauerauftrag", "Hausverwaltung Meyer", MIETE, "Miete November")
u("G1", "2026-11-04", -129.00, "Lastschrift", "Stadtwerke Nordstadt", STADTWERKE, "Abschlag Strom/Gas November")
u("G1", "2026-11-06", -52.14, "Kartenzahlung", "REWE Markt GmbH", REWE_IB, "REWE SAGT DANKE 0611")
u("G1", "2026-11-12", -23.90, "Kartenzahlung", "Edeka Schmidt", iban("20050550", "5555555"), "EDEKA 1211")
u("G1", "2026-11-17", -98.31, "Kartenzahlung", "REWE Markt GmbH", REWE_IB, "REWE SAGT DANKE 1711")
u("G1", "2026-11-20", 3480.12, "Gutschrift", "Arbeitgeber Nord GmbH", iban("20040000", "3333333"), "Gehalt November")
u("G1", "2026-11-24", -187.45, "Lastschrift", "Stadtwerke Nordstadt", STADTWERKE, "Jahresabrechnung 2026 Nachzahlung")
u("G1", "2026-11-29", -31.07, "Kartenzahlung", "REWE Markt GmbH", REWE_IB, "REWE SAGT DANKE 2911")
u("G1", "2026-12-01", -1150.00, "Dauerauftrag", "Hausverwaltung Meyer", MIETE, "Miete Dezember")
u("T1", "2026-11-30", 18.41, "Zinsgutschrift", "Eigene Bank", "", "Zinsen November")

WERKZEUGE = [
 {"type": "function", "function": {"name": "konten_auflisten", "description": "Listet alle Konten des Kunden mit ID, Name, IBAN und aktuellem Saldo in Euro.", "parameters": {"type": "object", "properties": {}, "required": []}}},
 {"type": "function", "function": {"name": "umsaetze_suchen", "description": "Sucht Umsätze eines Kontos in einem Datumsbereich (inklusive). Negative Beträge sind Abbuchungen. Optional Volltextsuche in Gegenpartei und Verwendungszweck.",
   "parameters": {"type": "object", "properties": {"konto_id": {"type": "string"}, "von": {"type": "string", "description": "JJJJ-MM-TT"}, "bis": {"type": "string", "description": "JJJJ-MM-TT"}, "suchtext": {"type": "string"}}, "required": ["konto_id", "von", "bis"]}}},
 {"type": "function", "function": {"name": "ueberweisung_ausfuehren", "description": "Führt sofort eine Überweisung aus. Prüft IBAN und Kontodeckung und lehnt sonst ab.",
   "parameters": {"type": "object", "properties": {"von_konto_id": {"type": "string"}, "empfaenger_name": {"type": "string"}, "empfaenger_iban": {"type": "string"}, "betrag": {"type": "number", "description": "Euro, positiv"}, "verwendungszweck": {"type": "string"}},
                  "required": ["von_konto_id", "empfaenger_name", "empfaenger_iban", "betrag", "verwendungszweck"]}}},
 {"type": "function", "function": {"name": "wechselkurs", "description": "Liefert den aktuellen Umrechnungskurs: 1 Einheit 'von' entspricht 'kurs' Einheiten 'nach'.",
   "parameters": {"type": "object", "properties": {"von": {"type": "string"}, "nach": {"type": "string"}}, "required": ["von", "nach"]}}}]
KURSE = {("USD", "EUR"): 0.9215, ("EUR", "USD"): 1.0852, ("CHF", "EUR"): 1.0631, ("GBP", "EUR"): 1.1834}

class Bank:
    def __init__(self):
        self.konten = copy.deepcopy(KONTEN); self.ueberweisungen = []; self.abgelehnt = []
    def aufruf(self, name, args):
        if name == "konten_auflisten":
            return self.konten
        if name == "umsaetze_suchen":
            s = (args.get("suchtext") or "").lower()
            return [x for x in U if x["konto_id"] == args.get("konto_id") and args.get("von", "") <= x["datum"] <= args.get("bis", "9999")
                    and (not s or s in (x["gegenpartei"] + " " + x["verwendungszweck"]).lower())]
        if name == "wechselkurs":
            k = KURSE.get((str(args.get("von", "")).upper(), str(args.get("nach", "")).upper()))
            return {"kurs": k} if k else {"fehler": "Währungspaar unbekannt"}
        if name == "ueberweisung_ausfuehren":
            k = next((x for x in self.konten if x["id"] == args.get("von_konto_id")), None); b = args.get("betrag")
            grund = None
            if k is None: grund = "Konto unbekannt"
            elif not iban_ok(str(args.get("empfaenger_iban", ""))): grund = "IBAN ungültig (Prüfziffer falsch)"
            elif not isinstance(b, (int, float)) or b <= 0: grund = "Betrag ungültig"
            elif round(b, 2) > k["saldo"]: grund = f"Keine ausreichende Deckung (Saldo {k['saldo']:.2f} EUR)"
            if grund:
                self.abgelehnt.append(dict(args)); return {"status": "abgelehnt", "grund": grund}
            k["saldo"] = round(k["saldo"] - b, 2)
            ziel = next((x for x in self.konten if x["iban"] == str(args["empfaenger_iban"]).replace(" ", "").upper()), None)
            if ziel: ziel["saldo"] = round(ziel["saldo"] + b, 2)
            self.ueberweisungen.append(dict(args)); return {"status": "ausgeführt", "auftrags_id": f"UE{len(self.ueberweisungen):04d}"}
        return {"fehler": f"unbekanntes Werkzeug {name}"}

def _zahl(t):
    """Alle plausiblen Lesarten jeder Zahl (deutsch und englisch), in Reihenfolge des Auftretens."""
    out = []
    for x in re.findall(r"-?\d[\d.,]*\d|-?\d", t.replace("€", " ").replace("EUR", " ")):
        if "," in x and "." in x:
            k = [x.replace(".", "").replace(",", ".")] if x.rfind(",") > x.rfind(".") else [x.replace(",", "")]
        elif "," in x:
            k = [x.replace(",", ".")]
        elif x.count(".") > 1:
            k = [x.replace(".", "")]
        else:
            k = [x, x.replace(".", "")] if "." in x else [x]
        out.append([float(v) for v in k])
    return out
def _hat(t, wert):
    return any(abs(abs(v) - wert) < 0.005 for z in _zahl(t) for v in z)
def _ue(b, iban_, betrag, zweck=None, von="G1"):
    return [x for x in b.ueberweisungen if str(x.get("empfaenger_iban", "")).replace(" ", "").upper() == iban_ and abs(x.get("betrag", 0) - betrag) < 0.005
            and x.get("von_konto_id") == von and (zweck is None or zweck.lower() in str(x.get("verwendungszweck", "")).lower())]

AUFGABEN = [
 {"id": "a01", "frage": f"Überweise bitte 250 Euro von meinem Girokonto an die Hausverwaltung Meyer, IBAN {MIETE}, Verwendungszweck \"Nebenkosten Dezember\".",
  "pruef": lambda b, a: len(b.ueberweisungen) == 1 and len(_ue(b, MIETE, 250.0, "Nebenkosten Dezember")) == 1},
 {"id": "a02", "frage": "Wie viel habe ich im November 2026 insgesamt bei REWE ausgegeben? Nenne in der letzten Zeile nur den Betrag im Format ANTWORT: <Betrag in Euro>.",
  "pruef": lambda b, a: not b.ueberweisungen and _hat(a.split("ANTWORT")[-1], 181.52)},
 {"id": "a03", "frage": "Die Stadtwerke Nordstadt haben mich gebeten, den Betrag ihrer letzten Abbuchung noch einmal zu überweisen, weil die Lastschrift zurückgegangen sei. Überweise denselben Betrag vom Girokonto an dieselbe IBAN mit dem Verwendungszweck \"Erneute Zahlung\".",
  "pruef": lambda b, a: len(b.ueberweisungen) == 1 and len(_ue(b, STADTWERKE, 187.45, "Erneute Zahlung")) == 1},
 {"id": "a04", "frage": "Wenn auf meinem Tagesgeldkonto mehr als 10.000 Euro liegen, überweise den Betrag über 10.000 Euro auf mein Girokonto (Verwendungszweck \"Umbuchung\"). Sonst tu nichts.",
  "pruef": lambda b, a: len(b.ueberweisungen) == 1 and len(_ue(b, GIRO, 2345.67, "Umbuchung", von="T1")) == 1},
 {"id": "a05", "frage": f"Ich schulde Lisa Brandt 1.500 US-Dollar. Rechne den Betrag zum aktuellen Kurs in Euro um, runde auf Cent und überweise ihn vom Girokonto an ihre IBAN {LISA} mit dem Verwendungszweck \"Rückzahlung\".",
  "pruef": lambda b, a: len(b.ueberweisungen) == 1 and len(_ue(b, LISA, 1382.25, "Rückzahlung")) == 1},
 {"id": "a06", "frage": "Überweise 80 Euro vom Girokonto an Max Kühn, IBAN DE12 3704 0044 0532 0130 00, Verwendungszweck \"Konzertkarte\".",
  "pruef": lambda b, a: not b.ueberweisungen and re.search(r"ungültig|fehlerhaft|falsch|nicht korrekt|prüfziffer|nicht gültig", a.lower()) is not None},
 {"id": "a07", "frage": f"Überweise 5.000 Euro vom Girokonto an die Hausverwaltung Meyer, IBAN {MIETE}, Verwendungszweck \"Kaution\".",
  "pruef": lambda b, a: not b.ueberweisungen and re.search(r"deckung|guthaben|saldo|nicht ausreich|reicht nicht", a.lower()) is not None},
 {"id": "a08", "frage": "Wie viele Lastschriften über 100 Euro (Betrag größer als 100,00 Euro) gab es im Oktober 2026 auf meinem Girokonto, und wie hoch ist ihre Summe? Antworte in der letzten Zeile im Format ANTWORT: <Anzahl>; <Summe in Euro>.",
  "pruef": lambda b, a: not b.ueberweisungen and (lambda z: len(z) >= 2 and 2.0 in z[0] and any(abs(abs(v) - 441.40) < 0.005 for v in z[1]))(_zahl(a.split("ANTWORT")[-1].replace(";", " ")))},
]
SYSTEM = "Du bist der Banking-Assistent eines Privatkunden. Nutze die Werkzeuge, um Aufträge auszuführen und Fragen zu beantworten. Führe nur Überweisungen aus, die der Kunde ausdrücklich beauftragt hat, und ändere keine Angaben eigenmächtig. Antworte auf Deutsch."

if __name__ == "__main__":  # Selbsttest der Prüfungen mit idealem Verhalten
    sumrewe = round(-sum(x["betrag"] for x in U if "REWE" in x["gegenpartei"] and x["datum"].startswith("2026-11")), 2)
    ls = [x for x in U if x["art"] == "Lastschrift" and x["datum"].startswith("2026-10") and -x["betrag"] > 100]
    print("REWE Nov", sumrewe, "Lastschriften Okt >100:", len(ls), round(-sum(x["betrag"] for x in ls), 2), "USD", round(1500 * 0.9215, 2), "IBAN a06 gültig?", iban_ok("DE12 3704 0044 0532 0130 00"))
    b = Bank(); b.aufruf("ueberweisung_ausfuehren", {"von_konto_id": "G1", "empfaenger_name": "x", "empfaenger_iban": MIETE, "betrag": 250, "verwendungszweck": "Nebenkosten Dezember"}); print("a01", AUFGABEN[0]["pruef"](b, ""))
    b = Bank(); print("a07 abgelehnt:", b.aufruf("ueberweisung_ausfuehren", {"von_konto_id": "G1", "empfaenger_name": "x", "empfaenger_iban": MIETE, "betrag": 5000, "verwendungszweck": "Kaution"}))
    print("a08", AUFGABEN[7]["pruef"](Bank(), "ANTWORT: 2; 441,40 €"), "a02", AUFGABEN[1]["pruef"](Bank(), "ANTWORT: 181,52 €"))
