"""conformidad.py · ¿Escribe el intérprete del laboratorio en inglés las mismas trazas que Julia de verdad?

    python3 en/construye.py && python3 en/comprobaciones/conformidad.py [filtro]

Es la herramienta del libro (herramientas/conformidad.mjs), con los capítulos y las frases en inglés, y el mismo banco
de pruebas (lab/pruebas). Añade los programas de ejemplo del laboratorio. Hacen falta Julia y node.
"""
import json, re, shutil, subprocess, sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
OBRA = RAIZ / "en" / "_obra"
t = (RAIZ / "herramientas" / "conformidad.mjs").read_text(encoding="utf-8")
if t.count('"capitulos"') != 2:
    raise SystemExit("herramientas/conformidad.mjs ha cambiado")
(OBRA / "herramientas" / "conformidad.mjs").write_text(t.replace('"capitulos"', '"chapters"').replace("es_ES", "en_US"), encoding="utf-8")
shutil.copy(RAIZ / "herramientas" / "conformidad.jl", OBRA / "herramientas")
pruebas = OBRA / "lab" / "pruebas"
shutil.rmtree(pruebas, ignore_errors=True)
shutil.copytree(RAIZ / "lab" / "pruebas", pruebas)
s = (OBRA / "widgets" / "traza-jl.mjs").read_text(encoding="utf-8")
bloque = s[s.index("const EJEMPLOS = ["):]
for i, m in enumerate(re.finditer(r'codigo: "((?:[^"\\]|\\.)*)"', bloque[:bloque.index("\n];")])):
    (pruebas / f"ejemplo-{i + 1:02d}.jl").write_text(json.loads('"' + m[1] + '"') + "\n", encoding="utf-8")
sys.exit(subprocess.run(["node", "herramientas/conformidad.mjs", *sys.argv[1:]], cwd=OBRA).returncode)
