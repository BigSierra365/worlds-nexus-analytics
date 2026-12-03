Estado: Acreditado — salida literal de un comando ejecutado por el agente (Observado)

# F02 — Bases de datos y tablas del catálogo

SHOW DATABASES y SHOW TABLES de cada capa (prefijo wn_). Esto demuestra qué objetos existen y su convención de nombres; no demuestra que tengan datos (se cargan desde F03).

Fecha: 2026-12-03 03:54:23 +0100 · Código de salida: 0

```bash
docker exec nexus-jupyter /opt/spark/bin/spark-sql --conf spark.ui.showConsoleProgress=false -e "SHOW DATABASES LIKE 'wn_*'; SHOW TABLES IN wn_bronze; SHOW TABLES IN wn_silver; SHOW TABLES IN wn_gold; SHOW TABLES IN wn_ops;" 2>&1 | grep -v -E 'NOTE: Picked up|WARN|^Spark Web UI|^Spark master|incubator modules|^Time taken'
```

```text
wn_bronze
wn_gold
wn_ops
wn_silver
champions_raw
teams_raw
calidad_metricas
cuarentena
linaje
pipeline_ejecuciones
pipeline_tareas
vw_ultima_ejecucion
```
