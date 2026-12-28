"""proyectos.py · los dos proyectos que se descargan: se abren los .zip, se pasan sus pruebas y se comparan con el capítulo.

    python3 en/construye.py && python3 en/comprobaciones/proyectos.py

Hacen falta Julia y red (la primera vez instala Plots). Los cuadernos de Pluto se abrieron aparte, con Pluto 1.1.2.
"""
import re, subprocess, sys, tempfile, zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
ZIPS = RAIZ / "en" / "_obra" / "datos" / "proyectos"
mal = []


def corre(d, *a):
    r = subprocess.run(["julia", "--project=.", *a], cwd=d, capture_output=True, text=True)
    return r.stdout + r.stderr                                       # Pkg.test() escribe por la salida de errores


def sin_tiempos(t):
    return re.sub(r"\s+", " ", re.sub(r"\d+\.\ds", "", t))


cap = {n: (RAIZ / "en" / "chapters" / n).read_text(encoding="utf-8") for n in ("26-flu-project.md", "27-derivative-project.md")}
with tempfile.TemporaryDirectory() as d:
    for z in ("flu", "Derivatives"):
        zipfile.ZipFile(ZIPS / f"{z}.zip").extractall(d)
    d = Path(d)
    corre(d / "flu", "-e", "using Pkg; Pkg.instantiate()")
    sale = corre(d / "flu", "analysis.jl")
    texto = re.search(r"\$ julia --project=\. analysis\.jl\n(.*?)```", cap["26-flu-project.md"], re.S)[1]
    if sin_tiempos(texto).strip() not in sin_tiempos(sale):
        mal.append("analysis.jl no escribe lo que dice el capítulo:\n" + sale)
    a, b = (p.read_text(encoding="utf-8").split("\n")[1:] for p in (RAIZ / "datos/proyectos/gripe/datos/gripe_internado.csv", d / "flu/data/boarding_school.csv"))
    if a != b:
        mal.append("los datos de la gripe no son los mismos")
    sale = corre(d / "Derivatives", "-e", "using Pkg; Pkg.test()")
    for linea in re.search(r"with `\(op == :\+ \|\| op == :\*\)`:\n\n```text\n(.*?)```", cap["27-derivative-project.md"], re.S)[1].strip().split("\n"):
        if sin_tiempos(linea).strip() not in sin_tiempos(sale):
            mal.append("Pkg.test() no escribe: " + linea)
    toml = re.search(r"```toml\n(.*?)```", cap["27-derivative-project.md"], re.S)[1]
    if toml.strip() != (d / "Derivatives/Project.toml").read_text(encoding="utf-8").strip():
        mal.append("el Project.toml del capítulo 27 no es el del paquete")
    # las celdas de los cuadernos, tal como las enseña cada capítulo
    for z, n in (("flu", "26-flu-project.md"), ("Derivatives", "27-derivative-project.md")):
        t = (d / z / "notebook.jl").read_text(encoding="utf-8")
        celdas = [c.split("\n", 1)[1].strip().replace("\t", "    ") for c in t.split("# ╔═╡ ")[1:] if not c.startswith(("00000000", "Cell order"))]
        faltan = [c for c in celdas if c not in cap[n] and not c.startswith('md"""\n# ')]
        if faltan:
            mal.append(f"{n}: celdas del cuaderno que no están igual en el capítulo: {faltan}")
print("\n".join(mal) or "los dos proyectos descargados pasan sus pruebas y son los del capítulo")
sys.exit(bool(mal))
