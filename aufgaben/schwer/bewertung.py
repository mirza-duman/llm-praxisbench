"""Auswertung der Antworten: Zahlen, Namen und Code mit versteckten Tests."""
import ast, os, re, subprocess, sys, tempfile
from fractions import Fraction

def antwortzeile(text):
    t = text.replace("**", "").replace("\\boxed{", "").replace("$", "")
    m = re.findall(r"ANTWORT?\s*:\s*(.+)", t)
    return m[-1].strip() if m else ""

def zahl_ok(soll, ist):
    if "/" in soll:
        f = re.search(r"\\frac\{(-?\d+)\}\{(\d+)\}", ist) or re.search(r"(-?\d+)\s*/\s*(\d+)", ist)
        return bool(f) and Fraction(int(f.group(1)), int(f.group(2))) == Fraction(soll)
    if len(soll) == 4 and soll.isdigit():
        z = re.sub(r"[\s.’']", "", ist); m = re.search(r"\d+", z)
        return bool(m) and m.group(0).lstrip("0") == soll.lstrip("0")
    z = re.sub(r"(?<=\d)[\s.,’'](?=\d{3}\b)", "", ist); m = re.search(r"-?\d+", z)
    return bool(m) and int(m.group(0)) == int(soll)

def namen_ok(soll, ist):
    alle = ["Anna", "Bernd", "Clara", "David", "Emil", "Frieda"]
    return {n for n in alle if re.search(rf"\b{n}\b", ist)} == set(soll.split(", "))

def nur_definitionen(code):
    """Importe, Funktionen, Klassen, Konstanten und Rekursionslimit; eigene Testaufrufe und Ausgaben des Modells fallen weg."""
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return code
    keep = []
    for n in tree.body:
        if isinstance(n, (ast.Import, ast.ImportFrom, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Assign, ast.AnnAssign, ast.Try)):
            keep.append(n)
        elif isinstance(n, ast.If) and "__name__" not in ast.unparse(n.test):
            keep.append(n)
        elif isinstance(n, ast.Expr) and isinstance(n.value, ast.Call) and "setrecursionlimit" in ast.unparse(n.value) or \
                isinstance(n, ast.Expr) and isinstance(n.value, ast.Call) and "stack_size" in ast.unparse(n.value):
            keep.append(n)
    return ast.unparse(ast.Module(body=keep, type_ignores=[]))

def code_ok(a, text):
    blocks = re.findall(r"```(?:python|py)?\s*\n(.*?)```", text, re.S)
    name = re.search(r"`(\w+)\(", a["frage"]).group(1)
    blocks = [b for b in blocks if re.search(rf"def\s+{name}\s*\(", b)]
    if not blocks:
        return False, "kein Codeblock mit der Funktion"
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False, dir="/tmp") as f:
        f.write(nur_definitionen(blocks[-1]) + "\n\n" + a["test"] + "\nprint('TEST_OK')\n")
    try:
        p = subprocess.run([sys.executable, "-I", f.name], capture_output=True, text=True, timeout=180, cwd="/tmp")
        return p.stdout.strip().endswith("TEST_OK"), p.stderr[-300:]
    except subprocess.TimeoutExpired:
        return False, "Zeitlimit"
    finally:
        os.unlink(f.name)

def bewerte(a, text):
    if a["art"] == "code":
        return code_ok(a, text)
    zeile = antwortzeile(text)
    ok = bool(zeile) and (zahl_ok(a["soll"], zeile) if a["art"] == "zahl" else namen_ok(a["soll"], zeile))
    return ok, zeile[:120]
