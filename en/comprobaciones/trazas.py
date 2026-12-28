"""trazas.py · ¿Hacen lo mismo los programas en inglés que los del original? Compara las trazas grabadas, paso a paso.

    python3 en/comprobaciones/trazas.py

De cada programa: los mismos pasos, en las mismas líneas y del mismo tipo; las mismas llamadas abiertas; los mismos
números y valores lógicos en la memoria, en la tabla y en la consola; y el mismo tipo de error. Lo que se sale de ahí
se escribe: tiene que estar en en/diferencias.txt.
"""
import json, re, sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
es = {p.stem[:2] + "-" + p.stem.rsplit("-", 1)[1]: p for p in (RAIZ / "datos" / "trazas").glob("*.json")}
en = {p.stem[:2] + "-" + p.stem.rsplit("-", 1)[1]: p for p in (RAIZ / "en" / "datos" / "trazas").glob("*.json")}
NUM = re.compile(r"(?<![\w.])-?\d+(?:\.\d+)?(?:e-?\d+)?(?:/\d+)?|\btrue\b|\bfalse\b|\bmissing\b|\bnothing\b")
numeros = lambda t: sorted(NUM.findall(t)) if isinstance(t, str) else t


def valor(v):
    """El valor de una variable, sin los nombres ni los textos: su tipo de caja y sus números."""
    if not isinstance(v, dict):
        return numeros(json.dumps(v, ensure_ascii=False))
    return sorted(NUM.findall(json.dumps({k: x for k, x in v.items() if k not in ("t", "cols", "nombre")}, ensure_ascii=False)))


def tipo_error(p):
    """El tipo de un error de Julia (BoundsError, UndefVarError…); de uno que lanza el programa con su texto, solo que lo hay."""
    e = p.get("error")
    m = e and re.match(r"(\w+(?:Error|Exception))\b", e)
    return m[1] if m else bool(e)


mal = 0
if set(es) != set(en):
    print("faltan o sobran trazas:", sorted(set(es) ^ set(en))); mal += 1
for k in sorted(set(es) & set(en)):
    a, b = (json.loads(d[k].read_text(encoding="utf-8")) for d in (es, en))
    dif = []
    if a["codigo"].count("\n") != b["codigo"].count("\n"): dif.append("no tienen las mismas líneas")
    if len(a["pasos"]) != len(b["pasos"]): dif.append(f"pasos: {len(a['pasos'])} y {len(b['pasos'])}")
    if len(a["filas"]) != len(b["filas"]) or [sorted(map(numeros, f.values())) for f in a["filas"]] != [sorted(map(numeros, f.values())) for f in b["filas"]]:
        dif.append("la tabla de traza no tiene los mismos números")
    for i, (p, q) in enumerate(zip(a["pasos"], b["pasos"])):
        for c in ("linea", "tipo", "nfilas", "desde", "vuelta"):
            if p.get(c) != q.get(c): dif.append(f"paso {i}: {c} {p.get(c)} y {q.get(c)}")
        if len(p.get("marcos") or []) != len(q.get("marcos") or []): dif.append(f"paso {i}: llamadas abiertas")
        # dos variables que nacen en la misma línea salen por orden alfabético: no se mira el orden
        if sorted(valor(p["estado"][n]) for n in p["orden"]) != sorted(valor(q["estado"][n]) for n in q["orden"]):
            dif.append(f"paso {i} (línea {p['linea']}): la memoria no tiene los mismos números: {', '.join(p['orden'])}")
        if numeros(p["salida"]) != numeros(q["salida"]) or p["salida"].count("\n") != q["salida"].count("\n"):
            dif.append(f"paso {i} (línea {p['linea']}): la consola no tiene los mismos números")
        if tipo_error(p) != tipo_error(q):
            dif.append(f"paso {i}: error «{p.get('error')}» y «{q.get('error')}»")
    if dif:
        mal += 1
        print(f"{en[k].stem}: {dif[0]}" + (f" (y {len(dif) - 1} más)" if len(dif) > 1 else ""))
print(f"{len(set(es) & set(en))} programas comparados, {mal} con alguna diferencia")
sys.exit(bool(mal))
