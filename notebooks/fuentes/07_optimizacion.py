# %% [md]
# # 07 — Optimización medida (bloque G)
#
# Consulta representativa (`sql/04_optimizacion.sql`, [Q]): hechos de campeones ⋈ dimensiones,
# agregada por año y rol. Se mide el estado inicial (plan, tiempo, tareas, tamaño) y cada mejora con
# el **mismo método**: 1 ejecución de calentamiento + 3 medidas con `collect()`; tareas contadas con
# la API REST de la Spark UI.
#
# **Los tiempos son observaciones con ~700 filas, no benchmarks.** Si la mejora es nula, se dice.

# %%
import json
import re
import statistics
import sys
import time
import urllib.request

sys.path.insert(0, "/opt/proyecto/src")  # paquete del proyecto (solo en el driver)

from worlds_nexus import ops
from worlds_nexus import io as wio

cfg = wio.cargar_config()
spark = ops.crear_sesion(cfg, "07_optimizacion")
texto = (wio.RAIZ_REPO / "sql" / "04_optimizacion.sql").read_text(encoding="utf-8")
bloques = {re.search(r"-- \[(\w)\]", b).group(1): "\n".join(
    ln for ln in b.splitlines() if not ln.strip().startswith("--")).replace("${prefijo}", "wn_")
    for b in re.split(r";\s*$", texto, flags=re.M) if re.search(r"-- \[(\w)\]", b)}
APP = spark.sparkContext.applicationId


def tareas_totales():
    url = f"http://localhost:4040/api/v1/applications/{APP}/stages?status=complete"
    return sum(s["numTasks"] for s in json.load(urllib.request.urlopen(url)))


def medir(nombre, consulta=bloques["Q"], repeticiones=3):
    spark.sql(consulta).collect()  # calentamiento
    t0 = tareas_totales()
    tiempos = []
    for _ in range(repeticiones):
        inicio = time.perf_counter()
        filas = spark.sql(consulta).collect()
        tiempos.append(time.perf_counter() - inicio)
    tareas = (tareas_totales() - t0) / repeticiones
    r = {"escenario": nombre, "mediana_s": round(statistics.median(tiempos), 3),
         "min_s": round(min(tiempos), 3), "tareas_por_ejecucion": tareas, "filas": len(filas)}
    print(r)
    return r


# %% [md]
# ## Estado inicial: configuración por defecto

# %%
print("spark.sql.shuffle.partitions =", spark.conf.get("spark.sql.shuffle.partitions"))
print("spark.sql.adaptive.enabled   =", spark.conf.get("spark.sql.adaptive.enabled"))
print("autoBroadcastJoinThreshold   =", spark.conf.get("spark.sql.autoBroadcastJoinThreshold"))
spark.sql(bloques["D"]).select("numFiles", "sizeInBytes").show()
spark.sql(bloques["Q"]).explain("formatted")
resultados = [medir("1. por defecto (200 particiones de shuffle, AQE activo)")]

# %% [md]
# ## Contraste: sin AQE ni broadcast automático (peor caso, para ver qué aporta el optimizador)

# %%
spark.conf.set("spark.sql.adaptive.enabled", "false")
spark.conf.set("spark.sql.autoBroadcastJoinThreshold", "-1")
spark.sql(bloques["Q"]).explain()
resultados.append(medir("2. sin AQE ni broadcast (contraste)"))
spark.conf.set("spark.sql.adaptive.enabled", "true")
spark.conf.unset("spark.sql.autoBroadcastJoinThreshold")

# %% [md]
# ## Mejora 1: particiones de shuffle ajustadas al clúster (6 = 2 × 3 executors)

# %%
spark.conf.set("spark.sql.shuffle.partitions", "6")
resultados.append(medir("3. shuffle.partitions = 6"))

# %% [md]
# ## Mejora 2: `OPTIMIZE ... ZORDER BY (anio)` sobre el hecho tras las cargas con MERGE

# %%
spark.sql(bloques["D"]).select("numFiles", "sizeInBytes").show()
spark.sql(bloques["O"]).select("metrics.numFilesAdded", "metrics.numFilesRemoved").show()
spark.sql(bloques["D"]).select("numFiles", "sizeInBytes").show()
resultados.append(medir("4. shuffle = 6 + OPTIMIZE ZORDER"))

# %% [md]
# ## Comparación

# %%
base = resultados[0]["mediana_s"]
print(f"{'escenario':<58}{'mediana s':>10}{'mín s':>8}{'tareas':>8}{'vs 1':>8}")
for r in resultados:
    print(f"{r['escenario']:<58}{r['mediana_s']:>10}{r['min_s']:>8}"
          f"{r['tareas_por_ejecucion']:>8.0f}{r['mediana_s'] / base:>8.2f}")

# %% [md]
# ## VACUUM: solo DRY RUN con la retención mínima segura (168 h)

# %%
spark.sql(bloques["V"]).show(truncate=False)

# %%
spark.stop()
print("Sesión cerrada")
