"""Programmieraufgaben aus dem Bankumfeld mit versteckten Tests gegen Referenzlösungen."""
CODE = []
def aufgabe(id, frage, test):
    CODE.append({"id": id, "art": "code", "frage": frage, "test": test})

aufgabe("fc01", "Schreibe zwei Python-Funktionen für deutsche IBANs: `iban_bilden(blz: str, konto: str) -> str` bildet aus einer 8-stelligen Bankleitzahl und einer Kontonummer (bis 10 Stellen, links mit Nullen auf 10 Stellen auffüllen) die IBAN ohne Leerzeichen, inklusive korrekter Prüfziffer nach ISO 13616 (Modulo 97). `iban_pruefen(iban: str) -> bool` prüft eine beliebige deutsche IBAN; Leerzeichen und Kleinbuchstaben sollen toleriert werden, falsche Länge, falsches Länderkennzeichen oder falsche Prüfziffer ergeben False.", r'''
import random
def _ref_bilden(blz, konto):
    bban = blz + konto.zfill(10); n = int("".join(str(int(c, 36)) for c in bban + "DE00")); return f"DE{98 - n % 97:02d}{bban}"
def _ref_pruefen(s):
    s = s.replace(" ", "").upper()
    if len(s) != 22 or not s.startswith("DE") or not s[2:].isdigit(): return False
    return int("".join(str(int(c, 36)) for c in s[4:] + s[:4])) % 97 == 1
assert iban_bilden("37040044", "532013000") == "DE89370400440532013000"
r = random.Random(11)
for _ in range(300):
    blz = "".join(r.choice("0123456789") for _ in range(8)); konto = str(r.randrange(1, 10**10))
    assert iban_bilden(blz, konto) == _ref_bilden(blz, konto), (blz, konto)
    i = _ref_bilden(blz, konto); assert iban_pruefen(i) is True
    assert iban_pruefen(" ".join(i[k:k+4] for k in range(0, 22, 4)).lower()) is True
    j = i[:-1] + str((int(i[-1]) + 1) % 10); assert iban_pruefen(j) == _ref_pruefen(j)
assert iban_pruefen("AT89370400440532013000") is False and iban_pruefen("DE8937040044053201300") is False and iban_pruefen("") is False
''')

aufgabe("fc02", "Schreibe eine Python-Funktion `tilgungsplan(betrag: float, zins_pa: float, rate: float) -> list[tuple[int, float, float, float]]` für ein Annuitätendarlehen mit monatlicher Zahlung. Jeder Monat liefert (Monat ab 1, Zinsanteil, Tilgungsanteil, Restschuld danach). Regeln: Zinsanteil = Restschuld × zins_pa / 12, kaufmännisch auf Cent gerundet (0,5 Cent wird aufgerundet); Tilgung = rate − Zinsanteil; Restschuld wird nach jedem Monat auf Cent geführt. Im letzten Monat wird nur noch die Restschuld getilgt (Tilgung = Restschuld, Restschuld danach 0.0). Ist die Rate nicht größer als der Zinsanteil des ersten Monats, wird ValueError ausgelöst. Beträge als float mit zwei Nachkommastellen.", r'''
from decimal import Decimal, ROUND_HALF_UP
def _ref(betrag, zins, rate):
    c = lambda x: Decimal(x).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    s = c(str(betrag)); r = c(str(rate)); z = Decimal(str(zins)); out = []; m = 0
    if r <= c(s * z / 12): raise ValueError
    while s > 0:
        m += 1; zi = c(s * z / 12); t = r - zi
        if t >= s: t = s
        s = s - t; out.append((m, float(zi), float(t), float(s)))
    return out
for b, z, r in [(10000, 0.05, 300), (250000, 0.0365, 1200), (1234.56, 0.1199, 100.01), (5000, 0.0, 999.99), (80000, 0.042, 2500)]:
    got = tilgungsplan(b, z, r); ref = _ref(b, z, r)
    assert len(got) == len(ref), (b, z, r, len(got), len(ref))
    for g, e in zip(got, ref):
        assert g[0] == e[0] and all(abs(x - y) < 0.005 for x, y in zip(g[1:], e[1:])), (b, z, r, g, e)
try:
    tilgungsplan(100000, 0.06, 500); assert False
except ValueError:
    pass
''')

aufgabe("fc03", "Schreibe eine Python-Funktion `xirr(zahlungen: list[tuple[datetime.date, float]]) -> float`, die den internen Zinsfuß für unregelmäßige Zahlungstermine berechnet: gesucht ist r mit Summe von Betrag / (1 + r)^((Datum − erstes Datum).days / 365) = 0, wobei das früheste Datum als erstes Datum gilt (die Liste muss nicht sortiert sein). Ergebnis als Dezimalzahl (0.05 für 5 %), Genauigkeit mindestens 1e-7. Haben alle Beträge dasselbe Vorzeichen, wird ValueError ausgelöst.", r'''
import random, datetime as dt
def _npv(r, zs):
    t0 = min(d for d, _ in zs); return sum(b / (1 + r) ** ((d - t0).days / 365) for d, b in zs)
def _ref(zs):
    lo, hi = -0.99, 10.0
    for _ in range(300):
        m = (lo + hi) / 2
        if _npv(lo, zs) * _npv(m, zs) <= 0: hi = m
        else: lo = m
    return (lo + hi) / 2
zs = [(dt.date(2024, 1, 1), -10000), (dt.date(2024, 7, 15), 2500), (dt.date(2025, 3, 1), 4000), (dt.date(2026, 1, 1), 5000)]
assert abs(xirr(zs) - _ref(zs)) < 1e-6
assert abs(xirr(list(reversed(zs))) - _ref(zs)) < 1e-6
r = random.Random(12)
for _ in range(60):
    d0 = dt.date(2020, 1, 1) + dt.timedelta(days=r.randrange(1000)); zs = [(d0, -r.randrange(1000, 100000))]
    for _ in range(r.randrange(2, 8)):
        zs.append((d0 + dt.timedelta(days=r.randrange(30, 3000)), r.randrange(100, 40000)))
    if _npv(-0.99, zs) * _npv(10, zs) > 0: continue
    assert abs(xirr(zs) - _ref(zs)) < 1e-6, zs
try:
    xirr([(dt.date(2024, 1, 1), 100), (dt.date(2025, 1, 1), 50)]); assert False
except ValueError:
    pass
''')

aufgabe("fc04", "Schreibe eine Python-Funktion `jahresbruchteil(start: datetime.date, ende: datetime.date, methode: str) -> float` für Zinstage-Konventionen. methode ist \"act/360\" (tatsächliche Tage / 360), \"act/365\" (tatsächliche Tage / 365), \"30E/360\" (Eurobond-Basis: ein Tag 31 wird bei Start und Ende zu 30, dann (360·ΔJahre + 30·ΔMonate + ΔTage) / 360) oder \"act/act\" (ISDA: die Tage in jedem Kalenderjahr geteilt durch 365 bzw. 366 in Schaltjahren, aufsummiert). Für ende < start wird ValueError ausgelöst, bei unbekannter Methode ebenfalls.", r'''
import random, datetime as dt, calendar
def _ref(s, e, m):
    if e < s: raise ValueError
    if m == "act/360": return (e - s).days / 360
    if m == "act/365": return (e - s).days / 365
    if m == "30E/360":
        d1, d2 = min(s.day, 30), min(e.day, 30); return (360 * (e.year - s.year) + 30 * (e.month - s.month) + d2 - d1) / 360
    if m == "act/act":
        if s.year == e.year: return (e - s).days / (366 if calendar.isleap(s.year) else 365)
        a = (dt.date(s.year + 1, 1, 1) - s).days / (366 if calendar.isleap(s.year) else 365)
        b = (e - dt.date(e.year, 1, 1)).days / (366 if calendar.isleap(e.year) else 365)
        return a + b + (e.year - s.year - 1)
    raise ValueError
r = random.Random(13)
fix = [(dt.date(2024, 1, 31), dt.date(2024, 3, 31)), (dt.date(2023, 12, 15), dt.date(2024, 6, 15)), (dt.date(2020, 2, 29), dt.date(2025, 2, 28)), (dt.date(2025, 5, 31), dt.date(2025, 5, 31))]
for _ in range(200):
    s = dt.date(2018, 1, 1) + dt.timedelta(days=r.randrange(3000)); fix.append((s, s + dt.timedelta(days=r.randrange(0, 2500))))
for s, e in fix:
    for m in ("act/360", "act/365", "30E/360", "act/act"):
        assert abs(jahresbruchteil(s, e, m) - _ref(s, e, m)) < 1e-9, (s, e, m)
for bad in [(dt.date(2025, 1, 2), dt.date(2025, 1, 1), "act/360"), (dt.date(2025, 1, 1), dt.date(2025, 2, 1), "30/365")]:
    try:
        jahresbruchteil(*bad); assert False
    except ValueError:
        pass
''')
