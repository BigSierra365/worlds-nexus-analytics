# %% [md]
# # 02 — Silver y calidad (bloques C y E)
#
# **Parte A — datos reales 2020–2025:** bronze vigente → tipado (porcentajes a decimal, vacíos y
# `-` a nulo, negativos conservados, año desde el nombre del fichero, región desde
# `config/equipos_region.csv`) → reglas R1–R7 → `MERGE` en `wn_silver.equipo_anio` y
# `wn_silver.campeon_anio`, cuarentena y métricas.
#
# **Parte B — pruebas de fallo sobre la muestra (`wn_muestra_*`):** un fichero con 3 filas sucias
# (R2, R3, R7) y un fichero duplicado (R8). Se hacen sobre la muestra para no alterar los datos
# reales.
#
# **Qué demuestra:** tipado, separación válidos/rechazados con motivo, métricas y parada ante R8.
# **Qué no demuestra:** que se detecte cualquier error posible; solo los casos construidos.

# %%
import sys

sys.path.insert(0, "/opt/proyecto/src")      # paquete del proyecto (solo en el driver)
sys.path.insert(0, "/opt/proyecto/scripts")

from pyspark.sql import functions as F

import preparar_carga_incremental as prep
from worlds_nexus import bronze, calidad, ops, silver
from worlds_nexus import io as wio

cfg = wio.cargar_config()
spark = ops.crear_sesion(cfg, "02_silver_calidad")
ANIOS = cfg["anios"]["carga_inicial"]

# %% [md]
# ## Parte A — Silver con los datos reales (2020–2025)

# %%
ops.asegurar_catalogo(spark, cfg, "real")
id_a = ops.nuevo_id_ejecucion()
res = silver.construir_silver(spark, cfg, "real", id_a, ANIOS)
print("Ejecución:", id_a)
for k, v in res.items():
    print(f"{k}: {v}")

# %% [md]
# ### Filas leídas, válidas y en cuarentena por fichero

# %%
leidas = (spark.table("wn_bronze.teams_raw").select("_fichero_origen")
          .unionByName(spark.table("wn_bronze.champions_raw").select("_fichero_origen"))
          .groupBy("_fichero_origen").count().withColumnRenamed("count", "leidas"))
validas = (spark.table("wn_silver.equipo_anio").select("_fichero_origen")
           .unionByName(spark.table("wn_silver.campeon_anio").select("_fichero_origen"))
           .groupBy("_fichero_origen").count().withColumnRenamed("count", "validas"))
cuar = (spark.table("wn_silver.cuarentena").where(F.col("id_ejecucion") == id_a)
        .groupBy("_fichero_origen").agg(F.countDistinct("clave").alias("en_cuarentena")))
(leidas.join(validas, "_fichero_origen", "left").join(cuar, "_fichero_origen", "left")
 .fillna(0).withColumn("cuadra", F.col("leidas") == F.col("validas") + F.col("en_cuarentena"))
 .orderBy("_fichero_origen").show(20, truncate=False))

# %% [md]
# ### Tipado: ejemplo de equipos y de campeones (porcentajes como decimal, negativos, nulos)

# %%
(spark.table("wn_silver.equipo_anio").where("anio = 2024")
 .select("anio", "equipo", "region", "partidas", "victorias", "derrotas", "dif_oro_15",
         "pct_primera_sangre", "pct_dragon_ancestral").orderBy("equipo").show(5))
(spark.table("wn_silver.campeon_anio").where("anio = 2025 AND posicion IN ('ninguna', 'medio')")
 .select("anio", "campeon", "posicion", "partidas", "pct_ban", "pct_victorias",
         "victorias_estimadas").orderBy("posicion", "campeon").show(6))

# %% [md]
# ### Métricas de calidad de esta ejecución

# %%
(spark.table("wn_silver.calidad_metricas").where(F.col("id_ejecucion") == id_a)
 .select("entidad", "regla", "revisados", "validos", "rechazados", "resultado")
 .orderBy("entidad", "regla").show(20))

# %% [md]
# ## Parte B — Pruebas de fallo con la muestra
#
# Se carga la muestra 2020–2025 en `wn_muestra_*` y después un fichero `teams_2026` con 3 filas
# sucias añadidas por `scripts/preparar_carga_incremental.py --prueba-fallo`:
# `Equipo Prueba R2` (GP = "doce"), `Equipo Prueba R3` (W + L ≠ GP) y `Equipo Prueba R7`
# (sin región).

# %%
ops.asegurar_catalogo(spark, cfg, "sample")
id_b = ops.nuevo_id_ejecucion()
r = bronze.ingerir(spark, cfg, "sample", wio.descubrir_ficheros(cfg, "sample", ANIOS), id_b)
print("Muestra 2020–2025 en bronze: filas escritas", r.filas_escritas, "| omitidos", len(r.omitidos))
m = prep.preparar("sample", wio.resolver_ruta("data/lake/entrada/prueba_fallo"), True, False)
for nombre, f in m["ficheros"].items():
    print(nombre, f["filas"], "filas |", f["cambio"])
sucio = wio.descubrir_ficheros(cfg, "sample", entrada="data/lake/entrada/prueba_fallo")
r = bronze.ingerir(spark, cfg, "sample", sucio, id_b)
print("Entrada de prueba en bronze: filas escritas", r.filas_escritas)
res_b = silver.construir_silver(spark, cfg, "sample", id_b)
print("Cuarentena por regla:", res_b["cuarentena"])
print("Válidas:", res_b["validas"])

# %%
(spark.table("wn_muestra_silver.cuarentena").where(F.col("id_ejecucion") == id_b)
 .select("entidad", "regla", "clave", "motivo", "_fichero_origen").orderBy("regla")
 .show(truncate=False))
(spark.table("wn_muestra_silver.cuarentena").where(F.col("id_ejecucion") == id_b)
 .select("regla", "registro").limit(1).show(truncate=False))

# %%
print("Equipos 2026 válidos en silver (8 reales de la muestra; las filas sucias no entran):")
spark.table("wn_muestra_silver.equipo_anio").where("anio = 2026").groupBy("anio").count().show()

# %% [md]
# ### R8: fichero duplicado → la carga se detiene sin escribir
#
# `--con-duplicado` añade una copia exacta de `teams_2024` con el nombre `teams_2027`.

# %%
m = prep.preparar("sample", wio.resolver_ruta("data/lake/entrada/prueba_r8"), True, True)
for nombre, f in m["ficheros"].items():
    print(nombre, f["sha256"][:12], "|", f["cambio"])
antes = spark.table("wn_muestra_bronze.teams_raw").count()
id_r8 = ops.nuevo_id_ejecucion()
try:
    bronze.ingerir(spark, cfg, "sample",
                   wio.descubrir_ficheros(cfg, "sample", entrada="data/lake/entrada/prueba_r8"),
                   id_r8)
    print("ERROR: la carga no se detuvo")
except bronze.ParadaR8 as e:
    print("ParadaR8:", e)
    calidad.escribir_metricas(spark, "wn_muestra_silver.calidad_metricas",
                              [{"entidad": "fichero", "regla": "R8", "revisados": 0,
                                "validos": 0, "rechazados": 1, "resultado": "parada"}],
                              id_r8, "parada")
despues = spark.table("wn_muestra_bronze.teams_raw").count()
print(f"Filas en wn_muestra_bronze.teams_raw antes: {antes} | después: {despues}")

# %%
(spark.table("wn_muestra_silver.calidad_metricas").where(F.col("id_ejecucion").isin(id_b, id_r8))
 .select("entidad", "regla", "revisados", "validos", "rechazados", "resultado")
 .orderBy("entidad", "regla").show(20))

# %%
spark.stop()
print("Sesión cerrada")
