"""Erzeugt den schweren Prüfsatz: Aufgaben mit per Code berechneten Lösungen und Code-Aufgaben mit versteckten Tests.
Aufruf: python3 erzeugen.py > aufgaben.json"""
import itertools, json, math, random
from fractions import Fraction
from math import comb, factorial

A = []

def zahl(id, frage, wert):
    A.append({"id": id, "art": "zahl", "frage": frage, "soll": str(wert)})

# M1 Permutationen ohne Nachfolger, Formel und Gegenprobe per Brute Force
def succ_free(n):
    return sum((-1) ** k * comb(n - 1, k) * factorial(n - k) for k in range(n))
assert succ_free(7) == sum(1 for p in itertools.permutations(range(7)) if all(p[i + 1] != p[i] + 1 for i in range(6)))
zahl("m01", "Wie viele Permutationen (p1, ..., p10) der Zahlen 1 bis 10 gibt es, in denen für kein i gilt: p(i+1) = p(i) + 1?", succ_free(10))

# M2 Domino-Pflasterungen 3x12 per Profil-DP
def tilings(rows, cols):
    from functools import lru_cache
    @lru_cache(None)
    def go(col, mask):
        if col == cols:
            return 1 if mask == 0 else 0
        res = 0
        def fill(r, cur, nxt):
            nonlocal res
            if r == rows:
                res += go(col + 1, nxt); return
            if cur >> r & 1:
                fill(r + 1, cur, nxt); return
            fill(r + 1, cur | 1 << r, nxt | 1 << r)          # waagerecht
            if r + 1 < rows and not cur >> (r + 1) & 1:
                fill(r + 2, cur | 3 << r, nxt)                 # senkrecht
        fill(0, mask, 0)
        return res
    return go(0, 0)
assert tilings(2, 4) == 5 and tilings(3, 2) == 3
zahl("m02", "Auf wie viele Arten lässt sich ein Rechteck aus 3 x 12 Feldern lückenlos und überschneidungsfrei mit Dominosteinen der Größe 1 x 2 belegen?", tilings(3, 12))

# M3 Teilmengen mit Summe durch 7 teilbar
dp = [1] + [0] * 6
for x in range(1, 31):
    dp = [dp[r] + dp[(r - x) % 7] for r in range(7)]
zahl("m03", "Wie viele Teilmengen von {1, 2, ..., 30} (einschließlich der leeren Menge) haben eine Elementsumme, die durch 7 teilbar ist?", dp[0])

# M4 letzte sechs Ziffern
v = pow(2, 3 ** 100, 10 ** 6); assert v >= 100000
zahl("m04", "Wie lauten die letzten sechs Ziffern der Zahl 2^(3^100)? Gib sie als sechsstellige Zahl an.", v)

# M5 Erwartungswert Muster 6,1,6 per Markov-Kette mit Brüchen
def expected(pattern, sides=6):
    m = len(pattern)
    def nxt(state, face):
        s = list(pattern[:state]) + [face]
        for k in range(min(len(s), m), -1, -1):
            if s[len(s) - k:] == list(pattern[:k]):
                return k
    # E[s] = 1 + sum_f E[nxt]/6, E[m] = 0, lineares System per Gauß mit Fraction
    n = m
    M = [[Fraction(0)] * (n + 1) for _ in range(n)]
    for s in range(n):
        M[s][s] += 1; M[s][n] = Fraction(1)
        for f in range(1, sides + 1):
            t = nxt(s, f)
            if t < m:
                M[s][t] -= Fraction(1, sides)
    for i in range(n):
        p = next(r for r in range(i, n) if M[r][i] != 0); M[i], M[p] = M[p], M[i]
        for r in range(n):
            if r != i and M[r][i] != 0:
                f = M[r][i] / M[i][i]; M[r] = [a - f * b for a, b in zip(M[r], M[i])]
    return M[0][n] / M[0][0]
assert expected((6, 6)) == 42
zahl("m05", "Ein fairer Würfel wird so lange geworfen, bis zum ersten Mal die Augenzahlen 6, 1, 6 direkt hintereinander (in dieser Reihenfolge) erscheinen. Wie viele Würfe sind im Erwartungswert nötig? Gib den exakten Wert an.", expected((6, 1, 6)))

# M6 Gitterwege, die Punkte mit zwei Primkoordinaten meiden
P = {2, 3, 5, 7}
W = [[0] * 11 for _ in range(11)]
for x in range(11):
    for y in range(11):
        if x in P and y in P:
            continue
        W[x][y] = 1 if x == y == 0 else (W[x - 1][y] if x else 0) + (W[x][y - 1] if y else 0)
zahl("m06", "Ein Weg führt von (0,0) nach (10,10) und macht nur Schritte (x,y) -> (x+1,y) oder (x,y) -> (x,y+1). Wie viele solche Wege gibt es, die keinen Gitterpunkt betreten, dessen beide Koordinaten Primzahlen sind?", W[10][10])

# M7 Anzahlen von Endnullen, die nie vorkommen
def z(n):
    c = 0
    while n:
        n //= 5; c += n
    return c
vals = {z(n) for n in range(1, 6000)}
zahl("m07", "Für wie viele ganze Zahlen k mit 1 <= k <= 1000 gibt es keine natürliche Zahl n, sodass n! im Dezimalsystem auf genau k Nullen endet?", sum(1 for k in range(1, 1001) if k not in vals))

# M8 ganzzahlige Lösungen x^2+xy+y^2 = 7^4*13^2
N = 7 ** 4 * 13 ** 2; L = int(math.isqrt(4 * N // 3)) + 2
zahl("m08", f"Wie viele geordnete Paare ganzer Zahlen (x, y) erfüllen x^2 + x*y + y^2 = {N}?",
     sum(1 for x in range(-L, L + 1) for y in range(-L, L + 1) if x * x + x * y + y * y == N))

# M9 n | 2^n + 1
zahl("m09", "Bestimme die Summe aller natürlichen Zahlen n mit 1 <= n <= 1000, für die n ein Teiler von 2^n + 1 ist.",
     sum(n for n in range(1, 1001) if (pow(2, n, n) + 1) % n == 0))

# M10 Quadratzahl-Nim
lose = [True] + [False] * 300
for n in range(1, 301):
    lose[n] = not any(lose[n - k * k] for k in range(1, math.isqrt(n) + 1))
zahl("m10", "Zwei Personen nehmen abwechselnd von einem Haufen eine positive Quadratzahl an Steinen weg (1, 4, 9, ...). Wer nicht mehr ziehen kann, verliert. Für wie viele Startgrößen n mit 1 <= n <= 300 verliert der Spieler, der zuerst zieht, bei optimalem Spiel beider Seiten?",
     sum(lose[1:301]))

# M11 Urne bis zwei Rote hintereinander
tot = Fraction(0); cnt = 0
for reds in itertools.combinations(range(12), 5):
    s = set(reds); k = next((i + 1 for i in range(1, 12) if i in s and i - 1 in s), 12)
    tot += k; cnt += 1
zahl("m11", "Eine Urne enthält 5 rote und 7 blaue Kugeln. Es wird ohne Zurücklegen gezogen, bis zum ersten Mal zwei rote Kugeln direkt nacheinander gezogen wurden, höchstens aber alle 12 Kugeln. Wie viele Ziehungen sind im Erwartungswert nötig? Gib das Ergebnis als vollständig gekürzten Bruch a/b an.",
     tot / cnt)

# M12 Dreiecke mit ganzzahligen Seiten, Umfang 100
zahl("m12", "Wie viele nicht kongruente Dreiecke mit ganzzahligen Seitenlängen und Umfang 100 gibt es (nicht entartet, also echte Dreiecksungleichung)?",
     sum(1 for a in range(1, 100) for b in range(a, 100) for c in [100 - a - b] if c >= b and a + b > c))

# L1, L2 Ritter und Schurken mit eindeutiger Lösung
NAMEN = ["Anna", "Bernd", "Clara", "David", "Emil", "Frieda"]
def aussagen(rng):
    out = []
    for i in range(6):
        t = rng.randrange(5); j, k = rng.sample([x for x in range(6) if x != i], 2)
        if t == 0:
            out.append((f"{NAMEN[j]} ist ein Schurke.", lambda w, j=j: not w[j]))
        elif t == 1:
            out.append((f"{NAMEN[j]} und {NAMEN[k]} sind vom selben Typ.", lambda w, j=j, k=k: w[j] == w[k]))
        elif t == 2:
            n = rng.randrange(1, 5)
            out.append((f"Genau {n} von uns sechs sind Ritter.", lambda w, n=n: sum(w) == n))
        elif t == 3:
            out.append((f"Mindestens einer von {NAMEN[j]} und {NAMEN[k]} ist ein Schurke.", lambda w, j=j, k=k: not (w[j] and w[k])))
        else:
            out.append((f"Wenn {NAMEN[j]} ein Ritter ist, dann ist auch {NAMEN[k]} ein Ritter.", lambda w, j=j, k=k: (not w[j]) or w[k]))
    return out
rng = random.Random(2026); gefunden = 0
while gefunden < 2:
    st = aussagen(rng)
    sol = [w for w in itertools.product([True, False], repeat=6) if all(st[i][1](w) == w[i] for i in range(6))]
    if len(sol) == 1 and 2 <= sum(sol[0]) <= 4:
        gefunden += 1
        text = "Auf einer Insel leben Ritter, die immer die Wahrheit sagen, und Schurken, die immer lügen. Sechs Bewohner sagen:\n" + \
               "\n".join(f"{NAMEN[i]}: \"{st[i][0]}\"" for i in range(6)) + \
               "\nWer von ihnen ist ein Ritter? Gib die Namen der Ritter alphabetisch sortiert und durch Komma getrennt an."
        A.append({"id": f"l0{gefunden}", "art": "namen", "frage": text, "soll": ", ".join(sorted(NAMEN[i] for i in range(6) if sol[0][i]))})

# L3 Codeschloss (Mastermind-Stil), eindeutig
def bewertung(code, tipp):
    exakt = sum(a == b for a, b in zip(code, tipp)); return exakt, len(set(code) & set(tipp)) - exakt
alle = list(itertools.permutations(range(10), 4)); rng = random.Random(77)
while True:
    geheim = rng.choice(alle); tipps = []; kand = alle
    while len(kand) > 1 and len(tipps) < 7:
        t = rng.choice(alle); b = bewertung(geheim, t); tipps.append((t, b)); kand = [c for c in kand if bewertung(c, t) == b]
    if len(kand) == 1 and len(tipps) >= 6:
        break
zeilen = "\n".join(f"{''.join(map(str, t))}: {b[0]} Ziffer(n) richtig und an der richtigen Stelle, {b[1]} Ziffer(n) richtig, aber an der falschen Stelle" for t, b in tipps)
zahl("l03", "Ein Zahlenschloss hat einen Code aus vier verschiedenen Ziffern (0 bis 9, die erste Ziffer darf 0 sein). Zu folgenden Versuchen ist die Bewertung bekannt:\n" + zeilen +
     "\nDer Code ist dadurch eindeutig bestimmt. Wie lautet er? Gib ihn als vierstellige Ziffernfolge an.", "".join(map(str, geheim)))

json.dump(A, open(__file__.rsplit("/", 1)[0] + "/aufgaben_zahl.json", "w"), ensure_ascii=False, indent=1)
for a in A:
    print(a["id"], a["soll"])
