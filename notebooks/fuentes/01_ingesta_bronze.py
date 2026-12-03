# %% [md]
# # 01 — Ingesta bronze: carga inicial 2020–2025 (bloques C y D)
#
# Carga los CSV reales de `raw/` (años 2020–2025) en `wn_bronze.teams_raw` y
# `wn_bronze.champions_raw` como **texto**, con las columnas técnicas `_fichero_origen`,
# `_hash_fichero` (SHA-256), `_fecha_ingesta`, `_id_ejecucion` y `_dataset`.
# Antes de escribir se comprueba **R8** (fichero duplicado o deriva de esquema).
#
# **Qué demuestra:** que la carga es fiel (filas = filas del CSV) e idempotente.
# **Qué no demuestra:** la calidad de los datos (se valida en silver, F04).

# %%
import json
import sys

sys.path.insert(0, "/opt/proyecto/src")  # paquete del proyecto (solo en el driver)

from pyspark.sql import functions as F

from worlds_nexus import bronze, ops
from worlds_nexus import io as wio

cfg = wio.cargar_config()
spark = ops.crear_sesion(cfg, "01_ingesta_bronze")
ops.asegurar_catalogo(spark, cfg, "real")
ANIOS = cfg["anios"]["carga_inicial"]
print("Años de la carga inicial:", ANIOS)

# %% [md]
# ## Ficheros de origen y su SHA-256

# %%
ficheros = wio.descubrir_ficheros(cfg, "real", ANIOS)
for f in ficheros:
    print(f"{f.nombre:<34} {f.entidad:<10} {f.anio}  {f.sha256}")
print("Total:", len(ficheros), "ficheros")

# %% [md]
# ## Ingesta (R8 antes de escribir)

# %%
id_ejec = ops.nuevo_id_ejecucion()
res = bronze.ingerir(spark, cfg, "real", ficheros, id_ejec)
print("Ejecución:", id_ejec)
print("Ficheros cargados:", len(res.cargados), "| omitidos (ya cargados):", len(res.omitidos))
print("Filas escritas:", res.filas_escritas)

# %% [md]
# ## Comprobación: filas en bronze frente a la referencia independiente (`docs/expected_counts.json`)

# %%
ref = json.loads(wio.resolver_ruta(cfg["referencia"]).read_text(encoding="utf-8"))
esperado = ref["datasets"]["real"]["ficheros"]
conteos = {}
for entidad, tabla in bronze.TABLAS.items():
    for r in (spark.table(f"wn_bronze.{tabla}").groupBy("_fichero_origen", "_hash_fichero")
              .count().collect()):
        conteos[r["_fichero_origen"]] = (r["_hash_fichero"], r["count"])
ok = True
print(f"{'fichero':<34}{'esperado':>9}{'bronze':>8}  hash   resultado")
for f in ficheros:
    h, n = conteos.get(f.nombre, ("", 0))
    e = esperado[f.nombre]
    bien = n == e["filas"] and h == e["sha256"]
    ok &= bien
    print(f"{f.nombre:<34}{e['filas']:>9}{n:>8}  {'igual' if h == e['sha256'] else 'DISTINTO'}  "
          f"{'OK' if bien else 'KO'}")
print("RESULTADO GLOBAL:", "OK" if ok else "KO")

# %% [md]
# ## Muestra de bronze: los valores se guardan tal cual (texto)

# %%
(spark.table("wn_bronze.teams_raw")
 .select("team", "gp", "w", "l", "gd15", "fb_pct", "eld_pct", "_fichero_origen")
 .where(F.col("_fichero_origen") == "teams_2024_main_event.csv").show(5, truncate=False))
(spark.table("wn_bronze.champions_raw").where(F.col("pos") == "-")
 .select("champion", "pos", "gp", "b_pct", "w_pct", "_fichero_origen").show(5, truncate=False))

# %% [md]
# ## Idempotencia: repetir la ingesta no añade filas

# %%
antes = {t: spark.table(f"wn_bronze.{t}").count() for t in bronze.TABLAS.values()}
res2 = bronze.ingerir(spark, cfg, "real", ficheros, ops.nuevo_id_ejecucion())
despues = {t: spark.table(f"wn_bronze.{t}").count() for t in bronze.TABLAS.values()}
print("Antes:", antes)
print("Después:", despues)
print("Filas escritas en la repetición:", res2.filas_escritas, "| omitidos:", len(res2.omitidos))

# %% [md]
# ## Historial Delta de bronze

# %%
for t in bronze.TABLAS.values():
    print(t)
    (spark.sql(f"DESCRIBE HISTORY wn_bronze.{t}")
     .select("version", "operation", F.col("operationMetrics.numOutputRows").alias("filas"))
     .show(truncate=False))

# %%
spark.stop()
print("Sesión cerrada")
