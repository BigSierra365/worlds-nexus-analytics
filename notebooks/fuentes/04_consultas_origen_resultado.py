# %% [md]
# # 04 — Consultas origen-resultado (bloque C)
#
# Compara el origen (CSV contados con el módulo `csv`, `docs/expected_counts.json`) con bronze,
# silver y gold, y ejecuta las consultas de análisis de `sql/02_consultas.sql`.
#
# **Qué demuestra:** que no se pierden ni duplican filas entre capas y que las partidas por año
# cuadran. **Qué no demuestra:** que los valores de origen sean correctos (se aceptan tal cual).

# %%
import json
import re
import sys

sys.path.insert(0, "/opt/proyecto/src")  # paquete del proyecto (solo en el driver)

from worlds_nexus import ops
from worlds_nexus import io as wio

cfg = wio.cargar_config()
spark = ops.crear_sesion(cfg, "04_consultas_origen_resultado")
ref = json.loads(wio.resolver_ruta(cfg["referencia"]).read_text(encoding="utf-8"))

# %% [md]
# ## CSV (referencia independiente) frente a bronze

# %%
esperado = ref["datasets"]["real"]["ficheros"]
bronze = {r["_fichero_origen"]: r["n"] for t in ("teams_raw", "champions_raw") for r in spark.sql(
    f"SELECT _fichero_origen, count(*) AS n FROM wn_bronze.{t} GROUP BY _fichero_origen").collect()}
ok = 0
for nombre in sorted(bronze):
    e = esperado[nombre]["filas"]
    print(f"{nombre:<34} csv={e:>4} bronze={bronze[nombre]:>4} {'OK' if e == bronze[nombre] else 'KO'}")
    ok += e == bronze[nombre]
print(f"{ok}/{len(bronze)} ficheros cuadran")

# %% [md]
# ## Consultas de `sql/02_consultas.sql`

# %%
texto = (wio.RAIZ_REPO / "sql" / "02_consultas.sql").read_text(encoding="utf-8")
variables = {"prefijo": "wn_", "dataset": "real",
             "umbral": str(cfg["calidad"]["umbral_partidas_mart"])}
for bloque in re.split(r";\s*$", texto, flags=re.M):
    titulo = re.search(r"^-- (\[[CA]\d\].*)$", bloque, flags=re.M)
    if not titulo:
        continue
    sql = "\n".join(ln for ln in bloque.splitlines() if not ln.strip().startswith("--"))
    for k, v in variables.items():
        sql = sql.replace("${" + k + "}", v)
    print("\n" + titulo.group(1))
    df = spark.sql(sql)
    df.show(40, truncate=False)
    if "resultado" in df.columns:
        n_ko = df.where("resultado <> 'OK'").count()
        print("Comprobaciones KO:", n_ko)

# %% [md]
# ## Recuentos observados (se guardan como esperado del pipeline para `verificar`)

# %%
observado = {}
for capa, tablas in {"silver": ["equipo_anio", "campeon_anio"],
                     "gold": ["dim_anio", "dim_equipo", "dim_campeon", "dim_rol",
                              "fact_equipo_anio", "fact_campeon_anio", "mart_equipo_anio",
                              "mart_campeon_anio", "mart_rol_anio", "mart_region_anio"]}.items():
    for t in tablas:
        observado[f"wn_{capa}.{t}"] = spark.table(f"wn_{capa}.{t}").count()
for k, v in observado.items():
    print(f"{k:<28} {v}")

# %%
spark.stop()
print("Sesión cerrada")
