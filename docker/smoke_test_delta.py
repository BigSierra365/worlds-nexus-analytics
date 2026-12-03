"""Prueba de humo de Delta Lake en el clúster (tarea 1).
Ejecutar:  docker exec nexus-jupyter python3 /opt/proyecto/docker/smoke_test_delta.py
Comprueba: escritura, MERGE, DESCRIBE HISTORY, time travel y lectura repartida en los workers.
Usa rutas (no tablas del catálogo) para no ocupar el metastore Derby.
"""
import shutil
from pyspark.sql import SparkSession, functions as F
from delta.tables import DeltaTable

RUTA = "/opt/datos/_smoke/tabla_delta"
spark = SparkSession.builder.appName("smoke-delta").getOrCreate()
shutil.rmtree(RUTA, ignore_errors=True)

# v0: escritura inicial
spark.range(0, 1000).withColumn("valor", F.col("id") * 2).write.format("delta").save(RUTA)

# v1: MERGE (actualiza 0..99, inserta 1000..1099)
cambios = spark.range(0, 1100).filter("id < 100 or id >= 1000").withColumn("valor", F.lit(-1))
(DeltaTable.forPath(spark, RUTA).alias("t")
    .merge(cambios.alias("c"), "t.id = c.id")
    .whenMatchedUpdateAll().whenNotMatchedInsertAll().execute())

hist = spark.sql(f"DESCRIBE HISTORY delta.`{RUTA}`").select("version", "operation").collect()
assert [h.operation for h in hist][::-1][:2] == ["WRITE", "MERGE"], hist

assert spark.read.format("delta").load(RUTA).count() == 1100
assert spark.read.format("delta").option("versionAsOf", 0).load(RUTA).count() == 1000

# Lectura distribuida: agregación que reparte tareas entre los executors
df = spark.read.format("delta").load(RUTA).repartition(6)
total = df.agg(F.sum("valor")).first()[0]
assert total == (sum(i * 2 for i in range(100, 1000)) + (-1) * 200), total

print("SMOKE TEST DELTA: OK | spark", spark.version, "| versiones:", [h.version for h in hist])
shutil.rmtree(RUTA, ignore_errors=True)
spark.stop()
