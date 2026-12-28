"""bloques.py · ejecuta todos los bloques de código Julia de los capítulos, en las dos lenguas, y los compara.

    python3 en/comprobaciones/bloques.py [-v] [07 12 …]

De cada bloque (los que llevan visualizador y los que no) mira si da error, de qué tipo, y qué números escribe: tienen
que ser los mismos en español y en inglés. Los que usan paquetes que no están en herramientas/ se cuentan aparte.
"""
import json, re, subprocess, sys, tempfile
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
ES = {p.name[:2]: p for p in (RAIZ / "capitulos").glob("[0-9]*.md")}
EN = {p.name[:2]: p for p in (RAIZ / "en" / "chapters").glob("[0-9]*.md")}
# los que cambian a propósito: (capítulo, bloque) → por qué
ESPERADOS = {("06", 1): "«hola» → “hello”: cinco letras en vez de cuatro",
             ("07", 6): "Int(hash(…)) en vez de hash(…), que sale en hexadecimal (errata del original)"}
elegidos = [a for a in sys.argv[1:] if a.isdigit()] or sorted(ES)


def entradas(c):
    """De una conversación con el REPL (julia> …), solo lo que se escribe."""
    if not re.search(r"^julia> ", c, re.M):
        return c
    return "\n".join(l[7:] for l in c.split("\n") if l.startswith("julia> "))


def bloques(p):
    t = p.read_text(encoding="utf-8")
    return [(m[2] == "{code-cell} julia", entradas(re.sub(r"^" + m[1], "", m[3], flags=re.M)))
            for m in re.finditer(r"^( *)```(julia|\{code-cell\} julia)\n(.*?)^\1```$", t, re.S | re.M)]


def corre(lista):
    casos = [{"codigo": c, "antes": [d for cel, d in lista[:i] if cel] + [d for cel, d in lista[i + 1:] if cel]} for i, (_, c) in enumerate(lista)]
    with tempfile.TemporaryDirectory() as d:
        a, b = Path(d) / "a.json", Path(d) / "b.json"
        a.write_text(json.dumps(casos), encoding="utf-8")
        subprocess.run(["julia", "--project=" + str(RAIZ / "herramientas"), AQUI / "bloques.jl", a, b], cwd=d, check=True, capture_output=True)
        return json.loads(b.read_text(encoding="utf-8"))


numeros = lambda t: sorted(re.findall(r"(?<![\w.])-?\d+(?:\.\d+)?(?:e-?\d+)?|\btrue\b|\bfalse\b", re.sub(r"0x[0-9a-f]+|\x1b\[[\d;]*m|.* seconds \(.*", "", t)))
tipo = lambda e: (re.match(r"\w+(?:Error|Exception)\b", e) or [bool(e)])[0]
malos = total = sin = 0
for n in elegidos:
    a, b = bloques(ES[n]), bloques(EN[n])
    if len(a) != len(b):
        print(f"✗ {EN[n].name}: {len(a)} bloques en español y {len(b)} en inglés"); malos += 1; continue
    if not a:
        continue
    ra, rb = corre(a), corre(b)
    total += len(a)
    for i, (x, y) in enumerate(zip(ra, rb), 1):
        falta = "not found in current path" in x["error"] and "not found in current path" in y["error"]
        sin += falta
        dif = [k for k, f in (("estado", lambda r: r["estado"]), ("error", lambda r: tipo(r["error"])), ("números", lambda r: numeros(r["salida"]))) if f(x) != f(y)]
        if dif and (n, i) not in ESPERADOS:
            malos += 1
            print(f"✗ {EN[n].name}, bloque {i}: {', '.join(dif)}")
        if "-v" in sys.argv and (dif or y["estado"] != "bien"):
            print(f"· {EN[n].name}, bloque {i}:")
            for l, r in (("es", x), ("en", y)):
                print(f"   {l}:", r["estado"], r["error"][:160].replace("\n", " ⏎ "), "|", r["salida"][-200:].replace("\n", " ⏎ "))
print(f"{total} bloques en cada lengua; {malos} diferencias; {sin} no se pueden ejecutar aquí (paquetes que no están en herramientas/)")
sys.exit(1 if malos else 0)
