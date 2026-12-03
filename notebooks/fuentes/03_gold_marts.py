# %% [md]
# # 03 — Gold y marts (bloques C y D, punto 1)
#
# Construye el modelo dimensional (`dim_anio`, `dim_equipo`, `dim_campeon`, `dim_rol`,
# `fact_equipo_anio`, `fact_campeon_anio`) y los 4 marts con winrate, **intervalo de Wilson al 95 %**
# y partidas jugadas siempre visibles, para los datos reales 2020–2025.
#
# **Qué demuestra:** el modelo y los marts existen y son coherentes con silver (conciliación en el
# notebook 04). **Qué no demuestra:** conclusiones deportivas; las victorias de campeones son
# estimadas a partir del W% redondeado del origen.

# %%
import sys

sys.path.insert(0, "/opt/proyecto/src")  # paquete del proyecto (solo en el driver)

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from pyspark.sql import functions as F  # noqa: E402

from worlds_nexus import gold, ops  # noqa: E402
from worlds_nexus import io as wio  # noqa: E402

cfg = wio.cargar_config()
spark = ops.crear_sesion(cfg, "03_gold_marts")

# %% [md]
# ## Dimensiones y hechos

# %%
res_gold = gold.construir_gold(spark, cfg, "real")
for k, v in res_gold.items():
    print(f"{k:<20} {v}")

# %% [md]
# ## Marts

# %%
res_marts = gold.publicar_marts(spark, cfg, "real")
for k, v in res_marts.items():
    print(f"{k:<20} {v} filas")
spark.sql("SHOW TABLES IN wn_gold").show(20, truncate=False)

# %% [md]
# ### `mart_equipo_anio` — 2025 por posición en el ranking (límite inferior de Wilson)

# %%
(spark.table("wn_gold.mart_equipo_anio").where("anio = 2025").orderBy("ranking_winrate_anio")
 .select("ranking_winrate_anio", "equipo", "region", "partidas", "victorias", "winrate",
         "wilson_inf", "wilson_sup").show(16, truncate=False))

# %% [md]
# ### `mart_campeon_anio` — ejemplo con poca muestra: intervalo ancho y GP visible

# %%
(spark.table("wn_gold.mart_campeon_anio").where("anio = 2025 AND partidas IN (1, 2, 20)")
 .orderBy("partidas", "campeon")
 .select("campeon", "rol", "partidas", "victorias_estimadas", "winrate", "wilson_inf",
         "wilson_sup").show(8, truncate=False))

# %% [md]
# ### `mart_rol_anio` y `mart_region_anio`

# %%
spark.table("wn_gold.mart_rol_anio").where("anio = 2025").orderBy("rol").show(truncate=False)
(spark.table("wn_gold.mart_region_anio").where("anio = 2025").orderBy(F.desc("wilson_inf"))
 .show(truncate=False))
spark.table("wn_gold.vw_resumen_anio").orderBy("anio").show(truncate=False)

# %% [md]
# ## Figura: winrate por región con intervalo de Wilson (pandas solo para pintar Gold agregado)

# %%
pdf = (spark.table("wn_gold.mart_region_anio")
       .where(F.col("region").isin("LCK", "LPL", "LEC", "LCS")).orderBy("anio").toPandas())
fig, ax = plt.subplots(figsize=(9, 4.5))
for i, (region, d) in enumerate(pdf.groupby("region")):
    x = d["anio"] + (i - 1.5) * 0.12
    y = d["winrate"].astype(float)
    err = [y - d["wilson_inf"].astype(float), d["wilson_sup"].astype(float) - y]
    ax.errorbar(x, y, yerr=err, fmt="o-", capsize=3, label=region)
ax.axhline(0.5, color="grey", lw=0.8, ls="--")
ax.set_xlabel("Año")
ax.set_ylabel("Winrate (intervalo de Wilson 95 %)")
ax.set_title("Winrate por región en el Main Event de los Worlds (2020–2025)")
ax.legend()
fig.tight_layout()
salida = wio.RAIZ_REPO / "docs" / "assets" / "figuras" / "f05_winrate_region.png"
salida.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(salida, dpi=120)
print("Figura guardada en docs/assets/figuras/f05_winrate_region.png")

# %%
spark.stop()
print("Sesión cerrada")
