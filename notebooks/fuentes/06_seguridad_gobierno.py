# %% [md]
# # 06 — Seguridad y gobierno (bloque B)
#
# Medidas aplicadas con `sql/03_seguridad.sql` sobre los datos reales (`wn_`):
# (1) comentarios de tabla y columna, (2) propiedades de gobierno (propietario, clasificación, capa),
# (3) vistas restringidas por rol (columnas y filas), (4) linaje en `wn_ops.linaje` y
# (5) intento real de `GRANT` con su error.
#
# **Qué demuestra:** metadatos de gobierno consultables y vistas que limitan columnas y filas.
# **Qué no demuestra:** control de acceso efectivo: Spark OSS sin Unity Catalog no aplica permisos
# y solo hay una identidad (LIM-03).

# %%
import sys

sys.path.insert(0, "/opt/proyecto/src")  # paquete del proyecto (solo en el driver)

from worlds_nexus import ops
from worlds_nexus import io as wio

cfg = wio.cargar_config()
spark = ops.crear_sesion(cfg, "06_seguridad_gobierno")
texto = (wio.RAIZ_REPO / "sql" / "03_seguridad.sql").read_text(encoding="utf-8")
sentencias = ops.sentencias_sql(texto, {"prefijo": "wn_"})
for s in sentencias:
    spark.sql(s)
print("Sentencias ejecutadas:", len(sentencias))
print("Usuario actual de Spark:", spark.sql("SELECT current_user()").first()[0])

# %% [md]
# ## (1) Comentarios de tabla y de columna

# %%
spark.sql("DESCRIBE TABLE EXTENDED wn_gold.mart_equipo_anio").where(
    "col_name IN ('region', 'winrate', 'wilson_inf', 'wilson_sup', 'Comment', 'Type')").show(
    truncate=False)

# %% [md]
# ## (2) Propiedades de gobierno

# %%
for t in ("wn_gold.mart_equipo_anio", "wn_silver.equipo_anio", "wn_silver.cuarentena"):
    print(t)
    spark.sql(f"SHOW TBLPROPERTIES {t}").where("key LIKE 'gobierno.%'").show(truncate=False)

# %% [md]
# ## (3) Vistas restringidas: tabla base frente a vista

# %%
base = spark.table("wn_gold.mart_equipo_anio")
caster = spark.table("wn_gold.vw_caster_equipo_anio")
print("Columnas de la tabla base:", base.columns)
print("Columnas de la vista caster:", caster.columns)
print("Ocultas al caster:", sorted(set(base.columns) - set(caster.columns)))
print("Filas base:", base.count(), "| filas vista caster:", caster.count())
caster.groupBy("anio").count().orderBy("anio").show()

analista = spark.table("wn_gold.vw_analista_campeon_anio")
print("Campeones base:", spark.table("wn_gold.mart_campeon_anio").count(),
      "| vista analista (>= 5 partidas, sin solo baneados):", analista.count(),
      "| mínimo de partidas en la vista:", analista.agg({"partidas": "min"}).first()[0])

ing = spark.table("wn_silver.vw_ingenieria_equipo_anio")
print("Columnas técnicas visibles para ingeniería:", [c for c in ing.columns if c.startswith("_")])

# %% [md]
# ## (4) Linaje registrado por el orquestador (última ejecución con datos reales)

# %%
spark.sql("""SELECT tarea, origen, destino, operacion, filas FROM wn_ops.linaje
             WHERE id_ejecucion = (SELECT max(id_ejecucion) FROM wn_ops.linaje)
             ORDER BY tarea, destino""").show(30, truncate=False)

# %% [md]
# ## (5) Intento real de GRANT

# %%
try:
    spark.sql("GRANT SELECT ON TABLE wn_gold.vw_caster_equipo_anio TO `caster`")
    print("GRANT aceptado (no esperado)")
except Exception as e:  # noqa: BLE001
    print("GRANT rechazado:", type(e).__name__)
    print(str(e)[:600])

# %%
spark.stop()
print("Sesión cerrada")
