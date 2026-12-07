"""Finanzmathematik: Aufgaben mit vorgegebenen Konventionen und per Code berechneten Lösungen.
Aufruf: python3 finanz.py -> aufgaben/finanz.json"""
import json, math, os
from datetime import date
A = []
def f(id, frage, soll, tol):
    A.append({"id": id, "art": "zahl", "frage": frage, "soll": f"{soll}", "tol": tol})
R = lambda x, n=2: round(x + 1e-12, n)

# f01 Annuität
K, i, n = 320_000, 0.0365, 25 * 12; q = i / 12
f("f01", "Ein Annuitätendarlehen über 320.000 Euro hat einen Sollzins von 3,65 % p. a. Die Raten sind monatlich nachschüssig, die Zinsen werden monatlich mit Sollzins/12 berechnet, das Darlehen ist nach genau 25 Jahren vollständig getilgt. Wie hoch ist die gleichbleibende Monatsrate in Euro, auf Cent gerundet?",
  R(K * q / (1 - (1 + q) ** -n)), 0.01)

# f02 Restschuld mit Anfangstilgung, Zinsen monatlich auf Cent gerundet
K, i, t = 400_000.00, 0.039, 0.02; rate = round(K * (i + t) / 12, 2); s = K
for m in range(120):
    z = round(s * i / 12 + 1e-9, 2); s = round(s - (rate - z), 2)
f("f02", "Ein Darlehen über 400.000 Euro hat einen Sollzins von 3,9 % p. a. und eine anfängliche Tilgung von 2 % p. a. Die Monatsrate beträgt (Sollzins + anfängliche Tilgung) × Darlehensbetrag / 12, auf Cent gerundet, und bleibt konstant. Die Zinsen werden jeden Monat mit Sollzins/12 auf die Restschuld berechnet und auf Cent gerundet. Wie hoch ist die Restschuld nach 10 Jahren (120 Raten) in Euro? Runde auf ganze Euro.",
  round(s), 1)

# f03 Effektivzins aus Nominalzins mit monatlicher Verzinsung
f("f03", "Ein Kredit hat einen Sollzins von 4,2 % p. a. mit monatlicher Zinsverrechnung (4,2 %/12 pro Monat). Wie hoch ist der effektive Jahreszins in Prozent, auf zwei Nachkommastellen gerundet?",
  R(((1 + 0.042 / 12) ** 12 - 1) * 100), 0.005)

# f04 Effektivzins mit Gebühr (interner Zinsfuß, Jahreszins aus Monatsabzinsung (1+r)^(k/12))
def eff(auszahlung, rate, n):
    lo, hi = 0.0, 1.0
    for _ in range(200):
        r = (lo + hi) / 2; bw = sum(rate / (1 + r) ** (k / 12) for k in range(1, n + 1))
        lo, hi = (r, hi) if bw > auszahlung else (lo, r)
    return r
f("f04", "Ein Ratenkredit über 10.000 Euro wird nach Abzug einer Bearbeitungsgebühr von 200 Euro mit 9.800 Euro ausgezahlt. Zurückgezahlt werden 24 Monatsraten zu je 450 Euro, die erste einen Monat nach Auszahlung. Wie hoch ist der effektive Jahreszins r in Prozent, wenn gilt: 9.800 = Summe über k=1..24 von 450 / (1 + r)^(k/12)? Runde auf zwei Nachkommastellen.",
  R(eff(9800, 450, 24) * 100), 0.01)

# f05 Kapitalwert, f06 interner Zinsfuß
cf = [-150_000, 30_000, 35_000, 40_000, 40_000, 45_000]
npv = lambda r: sum(c / (1 + r) ** t for t, c in enumerate(cf))
f("f05", "Eine Investition kostet heute 150.000 Euro und bringt am Ende der Jahre 1 bis 5 Rückflüsse von 30.000, 35.000, 40.000, 40.000 und 45.000 Euro. Wie hoch ist der Kapitalwert bei einem Kalkulationszins von 6 % p. a.? Antworte in Euro, auf ganze Euro gerundet.", round(npv(0.06)), 1)
lo, hi = 0.0, 1.0
for _ in range(200):
    m = (lo + hi) / 2; lo, hi = (m, hi) if npv(m) > 0 else (lo, m)
f("f06", "Wie hoch ist der interne Zinsfuß der Investition: heute -150.000 Euro, am Ende der Jahre 1 bis 5 Rückflüsse von 30.000, 35.000, 40.000, 40.000 und 45.000 Euro? Antworte in Prozent mit zwei Nachkommastellen.", R(lo * 100), 0.01)

# f07 Anleihekurs, f08 Macaulay-Duration
c, y, T = 3.5, 0.041, 7
kurs = sum(c / (1 + y) ** t for t in range(1, T + 1)) + 100 / (1 + y) ** T
dur = (sum(t * c / (1 + y) ** t for t in range(1, T + 1)) + T * 100 / (1 + y) ** T) / kurs
f("f07", "Eine Anleihe mit Nennwert 100 zahlt jährlich nachschüssig einen Kupon von 3,5 % und hat am heutigen Kupontermin (Kupon gerade gezahlt) eine Restlaufzeit von genau 7 Jahren. Wie hoch ist der Kurs in Prozent des Nennwerts bei einer Rendite von 4,1 % p. a. (jährliche Abzinsung)? Antworte mit drei Nachkommastellen.", R(kurs, 3), 0.002)
f("f08", "Wie hoch ist die Macaulay-Duration in Jahren der Anleihe mit Nennwert 100, jährlichem Kupon 3,5 %, Restlaufzeit genau 7 Jahre (am Kupontermin) und Rendite 4,1 % p. a.? Antworte mit zwei Nachkommastellen.", R(dur), 0.01)

# f09 Stückzinsen act/act ICMA, jährlicher Kupon
tage = (date(2026, 9, 2) - date(2026, 3, 15)).days; periode = (date(2027, 3, 15) - date(2026, 3, 15)).days
f("f09", "Eine Anleihe im Nominalwert von 50.000 Euro hat einen Kupon von 2,75 % p. a., zahlbar jährlich am 15. März. Letzter Kupontermin war der 15.03.2026, Valuta des Kaufs ist der 02.09.2026. Wie hoch sind die Stückzinsen nach der Methode act/act (ICMA), also Kupon × Tage seit letztem Kupontermin (bis ausschließlich Valuta) / Tage der Kuponperiode? Antworte in Euro auf Cent.",
  R(50000 * 0.0275 * tage / periode), 0.01)

# f10 Expected Loss mit Sicherheiten
kred = [(1_200_000, 0.012, 0.45, 300_000, 0.20), (850_000, 0.035, 0.60, 0, 0), (2_500_000, 0.004, 0.35, 1_000_000, 0.30)]
el = sum(pd * lgd * max(ead - sw * (1 - hc), 0) for ead, pd, lgd, sw, hc in kred)
f("f10", "Ein Kreditportfolio besteht aus drei Krediten. Kredit A: EAD 1.200.000 Euro, PD 1,2 %, LGD 45 %, Sicherheit 300.000 Euro mit Haircut 20 %. Kredit B: EAD 850.000 Euro, PD 3,5 %, LGD 60 %, keine Sicherheit. Kredit C: EAD 2.500.000 Euro, PD 0,4 %, LGD 35 %, Sicherheit 1.000.000 Euro mit Haircut 30 %. Die Sicherheit reduziert die EAD um Sicherheitswert × (1 − Haircut), EL = PD × LGD × verbleibende EAD. Wie hoch ist der Expected Loss des Portfolios in Euro, auf ganze Euro gerundet?",
  round(el), 1)

# f11 Parametrischer VaR mit Wurzel-Zeit-Regel
f("f11", "Ein Portfolio hat einen Wert von 2.500.000 Euro und eine tägliche Volatilität der Rendite von 1,35 %. Berechne den parametrischen Value at Risk bei 99 % Konfidenz (z = 2,326) für eine Haltedauer von 10 Tagen mit der Wurzel-Zeit-Regel. Antworte in Euro, auf ganze Euro gerundet.",
  round(2_500_000 * 0.0135 * 2.326 * math.sqrt(10)), 1)

# f12 Abgeltungsteuer mit Kirchensteuer nach vorgegebener Formel
E = 3840 - 1000; k = 0.09; ast = E / (4 + k); soli = ast * 0.055; kist = ast * k
f("f12", "Kapitalerträge von 3.840 Euro, Sparer-Pauschbetrag 1.000 Euro. Es gilt: Abgeltungsteuer = E / (4 + k) mit E = steuerpflichtige Kapitalerträge nach Abzug des Pauschbetrags und k = Kirchensteuersatz 0,09; Solidaritätszuschlag 5,5 % der Abgeltungsteuer; Kirchensteuer 9 % der Abgeltungsteuer. Runde jede der drei Steuern einzeln auf Cent ab (abschneiden). Wie hoch ist die Summe der drei Steuern in Euro?",
  R(math.floor(ast * 100) / 100 + math.floor(soli * 100) / 100 + math.floor(kist * 100) / 100), 0.01)

# f13 reale Rendite (Fisher exakt)
f("f13", "Eine Anlage erzielt eine nominale Rendite von 5,2 % p. a., die Inflationsrate beträgt 2,9 % p. a. Wie hoch ist die exakte reale Rendite in Prozent (nicht die Näherung Nominal minus Inflation)? Antworte mit zwei Nachkommastellen.", R((1.052 / 1.029 - 1) * 100), 0.005)

# f14 Sparplan
q = 0.05 / 12; n = 360
f("f14", "Ein Sparplan zahlt 30 Jahre lang monatlich nachschüssig 250 Euro ein. Die Verzinsung beträgt 5 % p. a. mit monatlicher Gutschrift von 5 %/12. Wie hoch ist das Endvermögen nach der letzten Einzahlung? Antworte in Euro, auf ganze Euro gerundet.",
  round(250 * ((1 + q) ** n - 1) / q), 1)

os.makedirs(os.path.join(os.path.dirname(__file__), "..", "aufgaben"), exist_ok=True)
json.dump(A, open(os.path.join(os.path.dirname(__file__), "..", "aufgaben", "finanz.json"), "w"), ensure_ascii=False, indent=1)
for a in A: print(a["id"], a["soll"])
