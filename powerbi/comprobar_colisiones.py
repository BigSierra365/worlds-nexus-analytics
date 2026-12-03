# ruff: noqa: E501, B023  (salida en una línea; walk() se llama dentro del mismo bucle)
"""Comprueba el paquete powerbi/: colisiones de nombre medida-columna y referencias rotas.

Uso: python powerbi/comprobar_colisiones.py powerbi

Lee las columnas de datos/*.csv y de consultas_powerquery.m, las medidas de medidas.dax y del
modelo TMDL, y las referencias de los visuales PBIR. Power BI no distingue mayúsculas: una medida
no puede llamarse como una columna de su misma tabla (PFE_XL_MEASURE_COLUMN_ALREADY_EXIST).
"""

import csv
import json
import pathlib
import re
import sys
from collections import defaultdict

pb = pathlib.Path(sys.argv[1])
cols = defaultdict(set)
# 1) Columnas de los CSV
for f in sorted((pb / "datos").glob("*.csv")):
    with open(f, encoding="utf-8") as h:
        cols[f.stem] |= set(next(csv.reader(h)))
# 2) Columnas de consultas_powerquery.m
m = (pb / "consultas_powerquery.m").read_text(encoding="utf-8")
for b in re.split(r"// ===== Consulta: ", m)[1:]:
    t = b.split()[0]
    if t == "fnCargarCsv":
        continue
    cols[t] |= set(re.findall(r'\{"([A-Za-z0-9_]+)", (?:Int64\.Type|type number|type text)\}', b))
# 3) Medidas de medidas.dax (tabla = último encabezado "// ===== Tabla: X")
med = defaultdict(set)
tabla = None
for linea in (pb / "medidas.dax").read_text(encoding="utf-8").splitlines():
    mt = re.match(r"// ===== Tabla: (\S+)", linea) or re.match(r"// Tabla (\S+)", linea)
    if mt:
        tabla = mt.group(1)
        continue
    mm = re.match(r"^([^/\s][^=]*?) =\s*(.*)$", linea)
    if mm and tabla and not linea.startswith("VAR "):
        med[("medidas.dax", tabla)].add(mm.group(1).strip())
# 4) Columnas y medidas del modelo TMDL
tm = pb / "worlds_nexus.SemanticModel" / "definition" / "tables"
tcols = defaultdict(set)
for f in sorted(tm.glob("*.tmdl")) if tm.exists() else []:
    t = f.stem.strip("'")
    for linea in f.read_text(encoding="utf-8").splitlines():
        a = re.match(r"^\tcolumn ('(?:[^']|'')+'|\S+)", linea)
        b = re.match(r"^\tmeasure ('(?:[^']|'')+'|[^=\s]+)", linea)
        if a:
            tcols[t].add(a.group(1).strip("'"))
        if b:
            med[("tmdl", t)].add(b.group(1).strip("'").replace("''", "'"))
n_med = sum(len(v) for v in med.values())
print(f"Tablas con columnas (CSV + M): {len(cols)}; columnas: {sum(len(v) for v in cols.values())}")
print(
    f"Tablas TMDL: {len(tcols) + len([k for k in med if k[0] == 'tmdl' and k[1] not in tcols])}; medidas analizadas: {n_med}"
)
for (origen, t), ms in sorted(med.items()):
    print(
        f"  {origen:11} {t:18} {len(ms):2} medidas, {len(cols.get(t, set()) | tcols.get(t, set())):2} columnas"
    )
total = 0
for (origen, t), ms in sorted(med.items()):
    todas = {c.lower(): c for c in cols.get(t, set()) | tcols.get(t, set())}
    for x in sorted(ms):
        if x.lower() in todas:
            total += 1
            print(f"COLISIÓN [{origen}] tabla {t}: medida '{x}' = columna '{todas[x.lower()]}'")
# Medidas duplicadas entre sí dentro del modelo (también prohibido)
vistos = defaultdict(list)
for (origen, t), ms in med.items():
    if origen == "tmdl":
        for x in ms:
            vistos[x.lower()].append(t)
for k, v in vistos.items():
    if len(v) > 1:
        total += 1
        print(f"COLISIÓN medida repetida '{k}' en {v}")
print(f"Total de colisiones: {total}")
# 5) Referencias: medidas usadas en DAX y en los visuales deben existir

casa = {x: t for (o, t), ms in med.items() if o == "tmdl" for x in ms}
todas_med = set(casa)
todas_col = {(t, c) for t, cs in tcols.items() for c in cs}
rotas = 0
for f in sorted(tm.glob("*.tmdl")) if tm.exists() else []:
    txt = f.read_text(encoding="utf-8")
    for tabla_ref, c in re.findall(r"(\w+)\[([^\]]+)\]", txt):
        if (tabla_ref, c) not in todas_col:
            rotas += 1
            print(f"REF ROTA columna {tabla_ref}[{c}] en {f.name}")
    for c in re.findall(r"(?<![\w\]])\[([^\]]+)\]", txt):
        if (
            c not in todas_med
            and not c.startswith(("auxiliar", "IsParameterQuery"))
            and "=" not in c
        ):
            rotas += 1
            print(f"REF ROTA medida [{c}] en {f.name}")
rep = pb / "worlds_nexus.Report"
usadas = set()
for f in sorted(rep.rglob("*.json")) if rep.exists() else []:

    def walk(o):
        global rotas
        if isinstance(o, dict):
            if "Measure" in o and isinstance(o["Measure"], dict) and "Property" in o["Measure"]:
                ent = o["Measure"]["Expression"]["SourceRef"].get("Entity")
                p = o["Measure"]["Property"]
                usadas.add(p)
                if p not in todas_med or (ent and ent != casa[p]):
                    rotas += 1
                    print(f"REF ROTA visual {f.parent.name}: {ent}.{p}")
            if "Column" in o and isinstance(o["Column"], dict) and "Property" in o["Column"]:
                ent = o["Column"]["Expression"]["SourceRef"].get("Entity")
                if ent and (ent, o["Column"]["Property"]) not in todas_col:
                    rotas += 1
                    print(f"REF ROTA visual {f.parent.name}: {ent}.{o['Column']['Property']}")
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)

    walk(json.loads(f.read_text(encoding="utf-8")))
if rep.exists():
    print(f"Medidas usadas en visuales: {len(usadas)}; referencias rotas (DAX + visuales): {rotas}")
