"""construye.py · monta el libro en inglés en en/_obra y, con --web, lo construye con MyST en /en.

    python3 en/construye.py              capítulos, visualizadores, laboratorio y datos (sin web)
    python3 en/construye.py --web        además, la web en en/_obra/_build/html, lista para copiar a /en
    python3 en/construye.py --graba      antes, vuelve a ejecutar en Julia los programas en inglés de los capítulos y
                                         guarda lo que contestan en en/datos (trazas y gráficos)
    python3 en/construye.py --comprobar  lo mismo, sin guardar nada: se para si algo ha cambiado

Lo que contesta Julia se guarda en el repositorio, como hace el libro en español con datos/: al publicar no hace falta
Julia. Tras cambiar un programa hay que pasar --graba. Hacen falta Julia 1.13.4 y los paquetes de herramientas/
(julia --project=herramientas -e 'using Pkg; Pkg.instantiate()').
"""
import json, os, re, shutil, subprocess, sys, zipfile
from pathlib import Path

EN = Path(__file__).resolve().parent
RAIZ, OBRA = EN.parent, EN / "_obra"
WIDGETS = [f"widgets/{n}.mjs" for n in ("traza-jl", "rutas")]
GRABADO = ("trazas", "graficos")
PROYECTOS = ("flu", "Derivatives")
TITULO_A_FONDO = 'content:"A fondo"', 'content:"In depth"'


def corre(*a, **k):
    subprocess.run([str(x) for x in a], check=True, **k)


def traduce(archivos, tabla="{}.txt"):
    corre(sys.executable, EN / "traduce.py", *[x for f in archivos for x in (RAIZ / f, EN / "textos" / tabla.format(Path(f).name), OBRA / f)])


shutil.rmtree(OBRA, ignore_errors=True)
OBRA.mkdir()
shutil.copytree(EN / "chapters", OBRA / "chapters")
for f in ("index.md", "myst.yml"):
    shutil.copy(EN / f, OBRA / f)
if (EN / "datos").exists():
    shutil.copytree(EN / "datos", OBRA / "datos")

# los dos proyectos: las carpetas que lee el capítulo 26 y los archivos que se descargan
for p in PROYECTOS:
    carpeta = OBRA / "datos" / "proyectos" / p
    shutil.copytree(EN / "projects" / p, carpeta)
    if p == "flu":                                                                    # los mismos paquetes, en las mismas versiones
        shutil.copy(RAIZ / "datos" / "proyectos" / "gripe" / "Manifest.toml", carpeta)
    with zipfile.ZipFile(carpeta.parent / f"{p}.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(q for q in carpeta.rglob("*") if q.is_file()):
            i = zipfile.ZipInfo(f"{p}/" + f.relative_to(carpeta).as_posix(), (2026, 12, 28, 0, 0, 0))
            i.external_attr, i.compress_type = 0o644 << 16, zipfile.ZIP_DEFLATED
            z.writestr(i, f.read_bytes())

shutil.copytree(RAIZ / "estilo", OBRA / "estilo")
css = OBRA / "estilo" / "ac-institut.css"
texto = css.read_text(encoding="utf-8")
if texto.count(TITULO_A_FONDO[0]) != 1:
    raise SystemExit("estilo/ac-institut.css: ya no está la cápsula «A fondo»")
css.write_text(texto.replace(*TITULO_A_FONDO) + (EN / "estilo-en.css").read_text(encoding="utf-8"), encoding="utf-8")
(OBRA / "node_modules").symlink_to(RAIZ / "node_modules")
shutil.copy(RAIZ / "package.json", OBRA)

# los visualizadores, el grabador de trazas y el intérprete del laboratorio (los módulos sin tabla no tienen frases)
traduce(WIDGETS)
traduce(["herramientas/trazar.jl"], "herramientas-{}.txt")
for f in ("Project.toml", "Manifest.toml"):
    shutil.copy(RAIZ / "herramientas" / f, OBRA / "herramientas")
modulos = sorted(f"lab/jl/{p.name}" for p in (RAIZ / "lab" / "jl").glob("*.mjs"))
con_tabla = [m for m in modulos if (EN / "textos" / (Path(m).name + ".txt")).exists()]
traduce(con_tabla)
for m in set(modulos) - set(con_tabla):
    shutil.copy(RAIZ / m, OBRA / m)
shutil.copytree(RAIZ / "lab" / "vendor", OBRA / "lab" / "vendor")


def grabaciones(d):
    """Lo grabado, para compararlo. Plots numera al azar los recortes de sus gráficos: el número no cuenta."""
    return {p.relative_to(d).as_posix(): re.sub(r"\bclip\d+", "clip", p.read_text(encoding="utf-8"))
            for g in GRABADO for p in sorted((d / g).glob("*.*"))}


if "--graba" in sys.argv or "--comprobar" in sys.argv:
    antes = grabaciones(EN / "datos") if (EN / "datos").exists() else {}
    for d in GRABADO:
        shutil.rmtree(OBRA / "datos" / d, ignore_errors=True)
        (OBRA / "datos" / d).mkdir(parents=True)
    corre("julia", "--project=herramientas", "herramientas/trazar.jl", *[f"chapters/{c.name}" for c in sorted((OBRA / "chapters").glob("*.md"))],
          cwd=OBRA, env={**os.environ, "LANG": "en_US.UTF-8", "LC_ALL": "en_US.UTF-8"})
    # el grabador reescribe la línea de cada visualizador en el capítulo: tiene que decir lo mismo que en en/chapters
    for c in sorted((EN / "chapters").glob("*.md")):
        a, b = ([json.loads(l) for l in (d / c.name).read_text(encoding="utf-8").split("\n") if re.match(r'\{"(config|archivo)"', l)]
                for d in (EN / "chapters", OBRA / "chapters"))
        if a != b:
            raise SystemExit(f"{c.name}: la configuración de un visualizador o su archivo no son los que se han grabado")
        shutil.copy(c, OBRA / "chapters" / c.name)
    ahora = grabaciones(OBRA / "datos")
    cambian = [f for f in sorted({*antes, *ahora}) if antes.get(f) != ahora.get(f)]
    if "--graba" in sys.argv:
        for f in cambian:                                                             # lo que no ha cambiado no se toca
            (EN / "datos" / f).unlink(missing_ok=True)
            if f in ahora:
                (EN / "datos" / f).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy(OBRA / "datos" / f, EN / "datos" / f)
        print(f"{len(ahora)} grabaciones, {len(cambian)} nuevas o cambiadas")
    elif cambian:
        raise SystemExit("ha cambiado lo que contesta Julia: " + ", ".join(cambian))
    else:
        print(f"{len(ahora)} grabaciones, iguales que las guardadas")
if "--web" in sys.argv:
    corre(RAIZ / "node_modules" / ".bin" / "myst", "build", "--html", cwd=OBRA, env={**os.environ, "BASE_URL": "/en"})
    web = OBRA / "_build" / "html"
    shutil.copytree(OBRA / "datos", web / "datos")
    shutil.copytree(OBRA / "lab", web / "lab")
    # las descargas que enlazan los capítulos tienen que estar en la web, y las trazas y los gráficos, también
    capitulos = {c.name: c.read_text(encoding="utf-8") for c in (EN / "chapters").glob("*.md")}
    enlaces = {(n, e) for n, t in capitulos.items()
               for e in re.findall(r"\(https://julia\.antonychanes\.com/en/([^)#]+\.\w+)\)", t) + re.findall(r'"archivo":"([^"]+)"', t)}
    for t in sorted((web / "datos" / "trazas").glob("*.json")):
        enlaces |= {(t.name, p["svg"]) for p in json.loads(t.read_text(encoding="utf-8"))["pasos"] if "svg" in p}
    if rotos := [f"{c}: {e}" for c, e in sorted(enlaces) if not (web / e).exists()]:
        raise SystemExit("archivos que no están en la web: " + ", ".join(rotos))
