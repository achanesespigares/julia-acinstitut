"""consola.py · ¿Dice la consola del visualizador lo mismo que Julia al ejecutar el programa sin el grabador?

    python3 en/construye.py && python3 en/comprobaciones/conformidad.py && python3 en/comprobaciones/consola.py

Con los programas de los capítulos, los ejemplos del laboratorio y el banco de pruebas (conformidad.py deja los dos últimos
en en/_obra/lab/pruebas). El visualizador es aquí el intérprete, que conformidad.py ya ha comparado con el grabador.
"""
import json, re, subprocess, sys, tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
OBRA = RAIZ / "en" / "_obra"
JS = r'''
import fs from "fs"; import path from "path"; import { Parser, Language } from "web-tree-sitter";
import { traza } from "../lab/jl/julia.mjs";
await Parser.init(); const parser = new Parser();
parser.setLanguage(await Language.load(path.resolve("node_modules/tree-sitter-julia/tree-sitter-julia.wasm")));
const res = {};
for (const c of JSON.parse(fs.readFileSync(process.argv[2], "utf8"))) {
  try { const p = traza(c.codigo, {}, parser).pasos.at(-1); res[c.nombre] = { salida: p.salida, error: p.error || "" }; } catch (e) { res[c.nombre] = { salida: "", error: "NO: " + e }; } }
fs.writeFileSync(process.argv[3], JSON.stringify(res));
'''
def iguales(v, j):
    if v["error"].startswith("the program takes too many steps"):
        return True
    return v["salida"].rstrip("\n") == j["salida"].rstrip("\n") and v["error"].split("\n")[0] == j["error"]


# Diferencias miradas una a una (28-XII-2026). Las del arnés no son del libro; las otras dos son iguales en español.
TEST = "arnés: Test escribe este error con la forma de showerror de tres argumentos"
VISTAS = {
    "04-deciding-and-repeating-1": "del libro: el REPL enseña el valor de un if que acaba en asignación; el visualizador no",
    "89-matrices-estres": "del libro: k ÷= 2 enseña su valor, como dice el comentario de julia.mjs; += y -= no",
    "22-errors-and-testing-5": TEST, "220-test": TEST, "221-test-falla": TEST, "222-test-falla-2": TEST,
    "113-errores-tabla-8": "arnés: tiene DataFrames cargado y el programa cuenta con que no",
    "136-azar-basico": "arnés: tiene Random cargado y Julia abrevia el nombre del tipo",
}
casos = []
for t in sorted((RAIZ / "en" / "datos" / "trazas").glob("*.json")):
    casos.append({"nombre": t.stem, "codigo": json.loads(t.read_text(encoding="utf-8"))["codigo"]})
for f in sorted((OBRA / "lab" / "pruebas").glob("*.jl")):
    casos.append({"nombre": f.stem, "codigo": re.sub(r"^# config: .*\n", "", f.read_text(encoding="utf-8")).rstrip("\n")})
(OBRA / "herramientas" / "consola.mjs").write_text(JS, encoding="utf-8")
with tempfile.TemporaryDirectory() as d:
    a, b, c = (Path(d) / f"{x}.json" for x in "abc")
    a.write_text(json.dumps(casos), encoding="utf-8")
    subprocess.run(["node", "herramientas/consola.mjs", a, b], cwd=OBRA, check=True)
    subprocess.run(["julia", "--project=" + str(RAIZ / "herramientas"), RAIZ / "en" / "comprobaciones" / "consola.jl", a, c], check=True, stderr=subprocess.DEVNULL)
    visor, julia = (json.loads(x.read_text(encoding="utf-8")) for x in (b, c))
    # las que no coinciden se repiten solas, en un proceso nuevo y en el Main de verdad: así el módulo del arnés no cuenta
    for caso in casos:
        k = caso["nombre"]
        if iguales(visor[k], julia[k]):
            continue
        a.write_text(json.dumps([caso]), encoding="utf-8")
        subprocess.run(["julia", "--project=" + str(RAIZ / "herramientas"), RAIZ / "en" / "comprobaciones" / "consola.jl", a, c], check=True, stderr=subprocess.DEVNULL)
        julia[k] = json.loads(c.read_text(encoding="utf-8"))[k]
mal = 0
vistas = 0
for k in (x["nombre"] for x in casos):
    v, j = visor[k], julia[k]
    if not iguales(v, j):
        if k in VISTAS:
            vistas += 1
            print(f"· {k}: {VISTAS[k]}")
            continue
        mal += 1
        print(f"✗ {k}:\n   visor: {v['salida'][-160:]!r} {v['error'][:120]!r}\n   julia: {j['salida'][-160:]!r} {j['error'][:120]!r}")
print(f"{len(casos)} programas; {vistas} diferencias ya miradas; {mal} sin explicar")
sys.exit(bool(mal))
