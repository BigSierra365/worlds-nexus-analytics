# %% [md]
# # 00 — Entorno y cómputo (bloque A)
#
# Comprueba el clúster Spark Standalone del proyecto: versiones, recursos de la aplicación,
# workers registrados en el master, executors asignados y una escritura/lectura Delta.
#
# **Qué demuestra:** que la aplicación se ejecuta en el clúster con los recursos configurados.
# **Qué no demuestra:** que los workers sean máquinas físicas distintas (son contenedores en un
# mismo equipo).

# %%
import json
import platform
import urllib.request
from pathlib import Path

from pyspark.sql import SparkSession
from pyspark.sql import functions as F

spark = (SparkSession.builder.appName("00_entorno")
         .config("spark.ui.showConsoleProgress", "false").getOrCreate())
spark.sparkContext.setLogLevel("ERROR")
print("Spark:", spark.version)
print("Python:", platform.python_version())
print("JAR de Delta:", sorted(p.name for p in Path("/opt/spark/jars").glob("delta-*.jar")))

# %% [md]
# ## Recursos solicitados por la aplicación (`spark-defaults.conf`)

# %%
for clave in ["spark.master", "spark.executor.cores", "spark.executor.memory", "spark.cores.max",
              "spark.sql.extensions", "spark.sql.catalog.spark_catalog", "spark.sql.warehouse.dir"]:
    print(f"{clave:<35} {spark.conf.get(clave, '(no definido)')}")

# %% [md]
# ## Workers y aplicaciones según el master (API JSON de la UI, puerto 8080)

# %%
estado = json.load(urllib.request.urlopen("http://spark-master:8080/json/"))
print("Estado del master:", estado["status"])
print("Workers vivos:", estado["aliveworkers"], "| núcleos totales:", estado["cores"],
      "| memoria total (MB):", estado["memory"])
for w in estado["workers"]:
    print(f"  {w['host']:<12} estado={w['state']:<6} núcleos={w['cores']} usados={w['coresused']} "
          f"memoria={w['memory']} MB")
for app in estado["activeapps"]:
    print(f"App activa: {app['name']} núcleos={app['cores']} memoria/executor={app['memoryperexecutor']} MB")

# %% [md]
# ## Executors asignados a esta aplicación

# %%
infos = spark.sparkContext._jsc.sc().statusTracker().getExecutorInfos()
for e in infos:
    print(f"  {e.host()}:{e.port()}  tareas en curso={e.numRunningTasks()}")
print("Total (incluye el driver):", len(infos))

# %% [md]
# ## Escritura y lectura Delta en el almacenamiento compartido (`/opt/datos`)
#
# Se usa una ruta temporal (no el catálogo) para no ocupar el metastore Derby.

# %%
ruta = "/opt/datos/tmp/f01_delta"
df = spark.range(0, 1000).withColumn("doble", F.col("id") * 2).repartition(6)
df.write.format("delta").mode("overwrite").save(ruta)
leido = spark.read.format("delta").load(ruta)
print("Filas leídas:", leido.count(), "| suma de 'doble':", leido.agg(F.sum("doble")).first()[0])
spark.sql(f"DESCRIBE HISTORY delta.`{ruta}`").select("version", "operation").show()

# %%
spark.stop()
print("Sesión cerrada")
