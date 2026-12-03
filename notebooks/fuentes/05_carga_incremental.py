# %% [md]
# # 05 — Segunda carga incremental (bloques D y E)
#
# Sobre la carga inicial real (2020–2025) se aplica una **segunda carga** preparada por
# `scripts/preparar_carga_incremental.py` en `data/lake/entrada/carga2/` (raw/ no se toca):
#
# - `teams_2026` y `champions_2026` (año nuevo); al fichero de equipos se le añaden 3 filas sucias
#   (R2, R3, R7);
# - `teams_2025` **corregido** (un valor cambiado);
# - carga 2a: además, `teams_2027`, **copia exacta** de `teams_2025` (duplicado → R8).
#
# Se ejecuta con el orquestador (`run_pipeline`) reutilizando esta sesión Spark.
#
# **Qué demuestra:** MERGE con inserciones y actualizaciones, rechazo del duplicado, cuarentena,
# historial, time travel e idempotencia. **Qué no demuestra:** una segunda carga real del origen
# (los ficheros corregido, duplicado y sucio están preparados).

# %%
import json
import sys

sys.path.insert(0, "/opt/proyecto/src")      # paquete del proyecto (solo en el driver)
sys.path.insert(0, "/opt/proyecto/scripts")

import preparar_carga_incremental as prep
from worlds_nexus import ops
from worlds_nexus import io as wio
from worlds_nexus import run_pipeline as rp

cfg = wio.cargar_config()
spark = ops.crear_sesion(cfg, "05_carga_incremental")
CARGA2 = "data/lake/entrada/carga2"


def conteos():
    filas = spark.sql("""
        SELECT 'equipo_anio' AS tabla, anio, count(*) AS filas FROM wn_silver.equipo_anio GROUP BY anio
        UNION ALL
        SELECT 'campeon_anio', anio, count(*) FROM wn_silver.campeon_anio GROUP BY anio""").collect()
    return {(r.tabla, r.anio): r.filas for r in filas}


def version(tabla):
    return spark.sql(f"DESCRIBE HISTORY {tabla} LIMIT 1").first()["version"]


# %% [md]
# ## Estado antes de la segunda carga

# %%
antes = conteos()
v_eq_antes = version("wn_silver.equipo_anio")
v_ca_antes = version("wn_silver.campeon_anio")
print("Versión de wn_silver.equipo_anio:", v_eq_antes, "| campeon_anio:", v_ca_antes)
print("Filas por tabla y año:", dict(sorted(antes.items())))

# %% [md]
# ## Carga 2a: con el fichero duplicado → R8 detiene la carga (código 2)

# %%
m = prep.preparar("real", wio.resolver_ruta(CARGA2), False, True)
for nombre, f in m["ficheros"].items():
    print(f"{nombre:<32} {f['filas']:>4} filas  {f['sha256'][:12]}  {f['cambio']}")
codigo_2a = rp.main(["--dataset", "real", "--entrada", CARGA2], spark=spark)
print("Código de salida carga 2a:", codigo_2a)
print("¿Silver sin cambios?:", conteos() == antes, "| versión equipo_anio:",
      version("wn_silver.equipo_anio"))

# %% [md]
# ## Carga 2b: sin el duplicado → año 2026, fichero corregido y filas sucias

# %%
m = prep.preparar("real", wio.resolver_ruta(CARGA2), False, False)
for nombre, f in m["ficheros"].items():
    print(f"{nombre:<32} {f['filas']:>4} filas  {f['sha256'][:12]}  {f['cambio']}")
codigo_2b = rp.main(["--dataset", "real", "--entrada", CARGA2], spark=spark)
print("Código de salida carga 2b:", codigo_2b)

# %% [md]
# ## Antes / después

# %%
despues = conteos()
print(f"{'tabla':<14}{'año':>6}{'antes':>8}{'después':>9}{'diferencia':>11}")
for clave in sorted(set(antes) | set(despues)):
    a, d = antes.get(clave, 0), despues.get(clave, 0)
    print(f"{clave[0]:<14}{clave[1]:>6}{a:>8}{d:>9}{d - a:>11}")

# %% [md]
# ### Métricas del MERGE en el historial Delta

# %%
for t in ("wn_silver.equipo_anio", "wn_silver.campeon_anio", "wn_gold.fact_equipo_anio"):
    print(t)
    (spark.sql(f"DESCRIBE HISTORY {t}")
     .selectExpr("version", "operation",
                 "operationMetrics.numTargetRowsInserted AS insertadas",
                 "operationMetrics.numTargetRowsUpdated AS actualizadas",
                 "operationMetrics.numTargetRowsCopied AS copiadas")
     .show(5, truncate=False))

# %% [md]
# ### Cuarentena de la carga 2b (filas sucias de 2026)

# %%
spark.sql("""SELECT regla, clave, motivo FROM wn_silver.cuarentena
             WHERE id_ejecucion = (SELECT max(id_ejecucion) FROM wn_silver.calidad_metricas
                                   WHERE regla = 'R1')
             ORDER BY regla""").show(truncate=False)

# %% [md]
# ## Time travel: el valor corregido antes y después

# %%
corregido = m["ficheros"]["teams_2025_main_event.csv"]["cambio"]
print("Cambio aplicado:", corregido)
equipo = corregido.split('"')[1]
spark.sql(f"""
    SELECT 'antes (versión {v_eq_antes})' AS momento, equipo, duracion_media_min
    FROM wn_silver.equipo_anio VERSION AS OF {v_eq_antes} WHERE anio = 2025 AND equipo = '{equipo}'
    UNION ALL
    SELECT 'después (actual)', equipo, duracion_media_min
    FROM wn_silver.equipo_anio WHERE anio = 2025 AND equipo = '{equipo}'""").show(truncate=False)
print("Filas de 2026 en la versión anterior:",
      spark.sql(f"SELECT count(*) FROM wn_silver.equipo_anio VERSION AS OF {v_eq_antes} "
                "WHERE anio = 2026").first()[0])

# %% [md]
# ## Idempotencia: repetir la carga 2b no cambia nada

# %%
v_antes_rep = version("wn_silver.equipo_anio")
codigo_rep = rp.main(["--dataset", "real", "--entrada", CARGA2], spark=spark)
print("Código de salida de la repetición:", codigo_rep)
print("¿Mismos recuentos?:", conteos() == despues)
(spark.sql("DESCRIBE HISTORY wn_silver.equipo_anio")
 .selectExpr("version", "operation", "operationMetrics.numTargetRowsInserted AS insertadas",
             "operationMetrics.numTargetRowsUpdated AS actualizadas")
 .show(3, truncate=False))

# %% [md]
# ## Recuentos esperados actualizados (2020–2026) para `verificar`

# %%
tablas = ["wn_silver.equipo_anio", "wn_silver.campeon_anio", "wn_gold.dim_anio",
          "wn_gold.dim_equipo", "wn_gold.dim_campeon", "wn_gold.dim_rol",
          "wn_gold.fact_equipo_anio", "wn_gold.fact_campeon_anio", "wn_gold.mart_equipo_anio",
          "wn_gold.mart_campeon_anio", "wn_gold.mart_rol_anio", "wn_gold.mart_region_anio"]
obs = {t: spark.table(t).count() for t in tablas}
ruta_ref = wio.resolver_ruta(cfg["referencia"])
ref = json.loads(ruta_ref.read_text(encoding="utf-8"))
ref["esperado_pipeline"]["real"] = {
    "anios": [2020, 2021, 2022, 2023, 2024, 2025, 2026],
    "origen": "Observado en F06 (notebook 05_carga_incremental.ipynb) tras la carga 2b",
    "tablas": obs, "cuarentena_carga2": 3}
ruta_ref.write_text(json.dumps(ref, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
for t, n in obs.items():
    print(f"{t:<28} {n}")

# %%
spark.stop()
print("Sesión cerrada")
