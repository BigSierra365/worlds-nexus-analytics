Estado: Acreditado — salida literal de un comando ejecutado por el agente (Observado)

# F06 — RESTORE tras el fallo del notebook (INC-05)

El primer intento del notebook 05 ejecutó las cargas 2a y 2b y falló después en una consulta (INC-05). Para repetir la demostración desde el estado de la carga inicial se devuelven bronze, silver y los hechos de gold a su versión anterior con RESTORE de Delta (las dimensiones y los marts se reescriben en la siguiente ejecución). Las tablas de operación y de calidad conservan el registro del intento. Esto demuestra la recuperación por versión de Delta.

Fecha: 2026-12-03 05:01:54 +0100 · Código de salida: 0

```bash
docker exec nexus-jupyter /opt/spark/bin/spark-sql --conf spark.ui.showConsoleProgress=false -e "RESTORE TABLE wn_bronze.teams_raw TO VERSION AS OF 1; RESTORE TABLE wn_bronze.champions_raw TO VERSION AS OF 1; RESTORE TABLE wn_silver.equipo_anio TO VERSION AS OF 0; RESTORE TABLE wn_silver.campeon_anio TO VERSION AS OF 0; RESTORE TABLE wn_gold.fact_equipo_anio TO VERSION AS OF 0; RESTORE TABLE wn_gold.fact_campeon_anio TO VERSION AS OF 0; SELECT 'teams_raw', count(*) FROM wn_bronze.teams_raw; SELECT 'champions_raw', count(*) FROM wn_bronze.champions_raw; SELECT 'equipo_anio', count(*) FROM wn_silver.equipo_anio; SELECT 'campeon_anio', count(*) FROM wn_silver.campeon_anio; SELECT 'fact_equipo_anio', count(*) FROM wn_gold.fact_equipo_anio; SELECT 'fact_campeon_anio', count(*) FROM wn_gold.fact_campeon_anio;" 2>&1 | grep -v -E 'NOTE: Picked up|WARN|incubator|^Time taken|^Spark'
```

```text
41366	3	2	0	24841	0
70826	3	1	0	18233	0
903037	77	1	77	29535	903037
2032730	196	1	196	93405	2032730
44645	3	1	3	26391	44645
145255	7	1	7	93386	145255
teams_raw	96
champions_raw	600
equipo_anio	96
campeon_anio	600
fact_equipo_anio	96
fact_campeon_anio	600
```
