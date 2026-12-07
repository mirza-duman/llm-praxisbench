"""Code-Aufgaben mit versteckten Tests (Referenzlösungen und Zufallstests liegen nur im Test)."""
CODE = []

def aufgabe(id, frage, test):
    CODE.append({"id": id, "art": "code", "frage": frage, "test": test})

aufgabe("c01", "Schreibe eine Python-Funktion `count_inversions(xs: list[int]) -> int`, die die Anzahl der Paare i < j mit xs[i] > xs[j] zählt. Sie muss eine Liste mit 1.000.000 Elementen in wenigen Sekunden schaffen.", r'''
import random, time
def ref(xs):
    return sum(1 for i in range(len(xs)) for j in range(i + 1, len(xs)) if xs[i] > xs[j])
r = random.Random(1)
for n in [0, 1, 2, 5, 50, 300]:
    for _ in range(5):
        xs = [r.randrange(-20, 20) for _ in range(n)]
        assert count_inversions(list(xs)) == ref(xs), (xs)
big = [r.randrange(10**9) for _ in range(1_000_000)]
t = time.time(); v = count_inversions(big); assert time.time() - t < 20
import bisect
assert count_inversions(list(range(10**6, 0, -1))) == 10**6 * (10**6 - 1) // 2
''')

aufgabe("c02", "Schreibe eine Python-Funktion `full_match(pattern: str, text: str) -> bool` ohne das Modul `re`. Das Muster besteht aus Kleinbuchstaben, `.` (beliebiges Zeichen), Zeichenklassen wie `[a-d]`, `[xyz]` oder negiert `[^ab]` (Bereiche und Einzelzeichen gemischt, z. B. `[a-cx]`), und jedes dieser Elemente kann von genau einem Quantor `*` (0 oder mehr), `+` (1 oder mehr) oder `?` (0 oder 1) gefolgt sein. Die Funktion gibt zurück, ob das Muster den gesamten Text beschreibt. Sie muss auch bei Mustern wie `a*a*a*a*a*a*b` auf Texten aus 30 a schnell sein.", r'''
import random, re, time
r = random.Random(2)
def elem():
    k = r.randrange(4)
    if k == 0: return r.choice("abc")
    if k == 1: return "."
    if k == 2:
        a = r.choice("ab"); return "[" + ("^" if r.random() < 0.4 else "") + a + "-" + r.choice("bc") + ("c" if r.random() < 0.3 else "") + "]"
    return "[" + ("^" if r.random() < 0.4 else "") + "".join(r.sample("abc", 2)) + "]"
for _ in range(3000):
    p = "".join(elem() + r.choice(["", "", "*", "+", "?"]) for _ in range(r.randrange(0, 6)))
    t = "".join(r.choice("abcd") for _ in range(r.randrange(0, 8)))
    assert full_match(p, t) == bool(re.fullmatch(p, t)), (p, t)
t0 = time.time()
assert full_match("a*a*a*a*a*a*a*a*b", "a" * 30) is False
assert full_match("a*a*a*a*a*a*a*a*", "a" * 30) is True
assert time.time() - t0 < 5
''')

aufgabe("c03", "Schreibe eine Python-Funktion `evaluate(expr: str) -> fractions.Fraction`, die einen arithmetischen Ausdruck exakt auswertet. Erlaubt sind nichtnegative ganze Zahlen, Leerzeichen, Klammern, die binären Operatoren `+ - * /` (links-assoziativ, Punkt vor Strich), der Potenzoperator `^` (rechts-assoziativ, bindet stärker als `*` und als ein vorangestelltes Minus, Exponent ist immer eine ganze Zahl, auch negativ) und das einstellige Minus (auch mehrfach, z. B. `--3`). Es gilt also `-2^2 = -4`, `2^-1 = 1/2` und `2^3^2 = 512`. Verwende nicht `eval`.", r'''
from fractions import Fraction as F
cases = {"1+2*3": F(7), "(1+2)*3": F(9), "-2^2": F(-4), "(-2)^2": F(4), "2^3^2": F(512), "2^-1": F(1, 2),
 "--3": F(3), "1-2-3": F(-4), "8/4/2": F(1), "2*-3": F(-6), "-(2+3)*4": F(-20), "2^-2^2": F(1, 16),
 "3 - -2 ^ 2": F(7), "1/3+1/6": F(1, 2), "((7))": F(7), "10/4": F(5, 2), "2^(1+2)*3": F(24), "-3^2*2": F(-18),
 "2^-(1+1)": F(1, 4), "  4 /  ( 1 - 3 ) ^ 2": F(1), "0^0": F(1), "100-99+-1": F(0), "2*3^2^0": F(6)}
for e, v in cases.items():
    got = evaluate(e)
    assert got == v and isinstance(got, F), (e, got, v)
''')

aufgabe("c04", "Schreibe eine Python-Funktion `distinct_subsequences(s: str) -> int`, die die Anzahl verschiedener nicht leerer Teilfolgen (nicht notwendig zusammenhängend) von s modulo 1_000_000_007 zurückgibt. s kann bis zu 200.000 Zeichen lang sein.", r'''
import itertools, random, time
def ref(s):
    return len({"".join(c) for k in range(1, len(s) + 1) for c in itertools.combinations(s, k)}) % 1_000_000_007
r = random.Random(4)
for _ in range(300):
    s = "".join(r.choice("abc") for _ in range(r.randrange(0, 11)))
    assert distinct_subsequences(s) == ref(s), s
M = 1_000_000_007
def fast(s):
    dp = 1; last = {}
    for ch in s:
        new = dp * 2 - last.get(ch, 0); last[ch] = dp; dp = new % M
    return (dp - 1) % M
big = "".join(r.choice("abcdefghij") for _ in range(200_000))
t = time.time(); assert distinct_subsequences(big) == fast(big); assert time.time() - t < 10
''')

aufgabe("c05", "Schreibe eine Python-Funktion `cheapest(n: int, edges: list[tuple[int, int, int]], s: int, t: int, k: int) -> int`. Der Graph ist ungerichtet mit Knoten 0 bis n-1 und Kanten (u, v, w) mit Gewicht w >= 0 (Mehrfachkanten möglich). Bei höchstens k Kanten des Weges darf das Gewicht auf 0 gesetzt werden. Gib die minimalen Kosten eines Weges von s nach t zurück, oder -1, wenn t unerreichbar ist. n bis 20.000, Kanten bis 100.000, k bis 10.", r'''
import heapq, random, time, itertools
def ref(n, edges, s, t, k):
    adj = [[] for _ in range(n)]
    for u, v, w in edges:
        adj[u].append((v, w)); adj[v].append((u, w))
    INF = float("inf"); d = {(s, 0): 0}; pq = [(0, s, 0)]
    while pq:
        c, u, j = heapq.heappop(pq)
        if c > d.get((u, j), INF): continue
        for v, w in adj[u]:
            for nj, nc in ((j, c + w), (j + 1, c)):
                if nj <= k and nc < d.get((v, nj), INF):
                    d[(v, nj)] = nc; heapq.heappush(pq, (nc, v, nj))
    best = min((d.get((t, j), INF) for j in range(k + 1)), default=INF)
    return -1 if best == INF else best
r = random.Random(5)
for _ in range(400):
    n = r.randrange(1, 9); m = r.randrange(0, 14)
    edges = [(r.randrange(n), r.randrange(n), r.randrange(0, 20)) for _ in range(m)]
    s, t, k = r.randrange(n), r.randrange(n), r.randrange(0, 4)
    assert cheapest(n, edges, s, t, k) == ref(n, edges, s, t, k), (n, edges, s, t, k)
n = 20000; edges = [(r.randrange(n), r.randrange(n), r.randrange(1, 1000)) for _ in range(100000)]
t0 = time.time(); assert cheapest(n, edges, 0, n - 1, 10) == ref(n, edges, 0, n - 1, 10); assert time.time() - t0 < 30
''')

aufgabe("c06", "Schreibe eine Python-Funktion `max_points_on_line(points: list[tuple[int, int]]) -> int`, die die größte Anzahl der Punkte zurückgibt, die auf einer gemeinsamen Geraden liegen. Punkte können mehrfach vorkommen (jedes Vorkommen zählt), Koordinaten sind ganze Zahlen bis 10^9 im Betrag, es gibt bis zu 1500 Punkte. Für eine leere Liste ist das Ergebnis 0.", r'''
import random, time
def ref(ps):
    n = len(ps)
    if n <= 2: return n
    best = 0
    for i in range(n):
        for j in range(n):
            if i == j: continue
            (x1, y1), (x2, y2) = ps[i], ps[j]
            if (x1, y1) == (x2, y2):
                c = sum(1 for p in ps if p == ps[i])
            else:
                c = sum(1 for (x, y) in ps if (x2 - x1) * (y - y1) == (y2 - y1) * (x - x1))
            best = max(best, c)
    return best
r = random.Random(6)
for _ in range(300):
    n = r.randrange(0, 12); B = r.choice([2, 3, 10**9])
    ps = [(r.randrange(-B, B + 1), r.randrange(-B, B + 1)) for _ in range(n)]
    if n and r.random() < 0.5: ps += [ps[0]] * r.randrange(1, 3)
    assert max_points_on_line(list(ps)) == ref(ps), ps
big = [(i * 999_983 % 10**9, (i * i) % 10**9) for i in range(1499)] + [(10**9 - 1, 10**9 - 1)]
t = time.time(); max_points_on_line(big); assert time.time() - t < 20
line = [(3 * i - 10**9 + 7, -7 * i + 10**9 - 5) for i in range(700)] + [(r.randrange(-10**9, 10**9), r.randrange(-10**9, 10**9)) for _ in range(800)]
assert max_points_on_line(line) == 700
''')

aufgabe("c07", "Schreibe eine Python-Funktion `solve_sudoku(grid: list[list[int]]) -> list[list[int]]`, die ein 9x9-Sudoku löst (0 = leer) und das gelöste Gitter zurückgibt. Sie muss auch extrem schwere Rätsel in wenigen Sekunden lösen.", r'''
import time, copy
P = ["800000000003600000070090200050007000000045700000100030001000068008500010090000400",
     "100007090030020008009600500005300900010080002600004000300000010040000007007000300",
     "000000010400000000020000000000050407008000300001090000300400200050100000000806000"]
t = time.time()
for s in P:
    g = [[int(s[r * 9 + c]) for c in range(9)] for r in range(9)]
    out = solve_sudoku(copy.deepcopy(g))
    assert all(sorted(row) == list(range(1, 10)) for row in out)
    assert all(sorted(out[r][c] for r in range(9)) == list(range(1, 10)) for c in range(9))
    assert all(sorted(out[br + r][bc + c] for r in range(3) for c in range(3)) == list(range(1, 10)) for br in (0, 3, 6) for bc in (0, 3, 6))
    assert all(g[r][c] in (0, out[r][c]) for r in range(9) for c in range(9))
assert time.time() - t < 60
''')

aufgabe("c08", "Schreibe eine Python-Funktion `count_lis(xs: list[int]) -> int`, die die Anzahl der streng aufsteigenden Teilfolgen maximaler Länge zurückgibt (Teilfolgen werden nach Indexpositionen unterschieden). Listen bis 200.000 Elemente müssen in wenigen Sekunden laufen; das Ergebnis kann sehr groß werden und wird exakt (ohne Modulo) zurückgegeben.", r'''
import itertools, random, time, bisect
def ref(xs):
    n = len(xs)
    if not n: return 0
    L = [1] * n; C = [1] * n
    for i in range(n):
        for j in range(i):
            if xs[j] < xs[i]:
                if L[j] + 1 > L[i]: L[i], C[i] = L[j] + 1, C[j]
                elif L[j] + 1 == L[i]: C[i] += C[j]
    m = max(L); return sum(c for l, c in zip(L, C) if l == m)
r = random.Random(8)
for _ in range(400):
    xs = [r.randrange(0, r.choice([3, 8, 50])) for _ in range(r.randrange(0, 12))]
    assert count_lis(list(xs)) == ref(xs), xs
xs = [r.randrange(10**6) for _ in range(2000)]; assert count_lis(xs) == ref(xs)
big = [r.randrange(10**9) for _ in range(200_000)]
t = time.time(); count_lis(big); assert time.time() - t < 20
assert count_lis([1, 0] * 30) == 2 ** 30 or count_lis([1, 0] * 30) == ref([1, 0] * 30)
''')
