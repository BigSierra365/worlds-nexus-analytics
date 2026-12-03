Estado: Acreditado — salida literal de un comando ejecutado por el agente (Observado)

# F07 — Estado observable: pipeline_ejecuciones, pipeline_tareas, linaje y vista

Consultas sobre wn_muestra_ops tras las ejecuciones de F07. Esto demuestra que cada ejecución, intento de tarea y movimiento de datos queda registrado y consultable.

Fecha: 2026-12-03 04:46:05 +0100 · Código de salida: 0

```bash
docker exec nexus-jupyter /opt/spark/bin/spark-sql --conf spark.ui.showConsoleProgress=false -e "SELECT id_ejecucion, estado, codigo_salida, round(duracion_s,1) AS dur_s, substr(mensaje_error,1,90) AS error FROM wn_muestra_ops.pipeline_ejecuciones ORDER BY inicio; SELECT id_ejecucion, orden, tarea, intento, estado, round(duracion_s,1) AS dur_s, filas_leidas, filas_escritas, substr(mensaje_error,1,60) AS error FROM wn_muestra_ops.pipeline_tareas WHERE id_ejecucion >= '20261203T0333' ORDER BY id_ejecucion, orden, intento; SELECT tarea, origen, destino, operacion, filas FROM wn_muestra_ops.linaje WHERE id_ejecucion = '20261203T033957-9caa7d' ORDER BY tarea, destino; SELECT id_ejecucion, estado, codigo_salida FROM wn_muestra_ops.vw_ultima_ejecucion; SELECT entidad, regla, rechazados, resultado, id_ejecucion FROM wn_muestra_silver.calidad_metricas WHERE regla = 'R8'" 2>&1 | grep -v -E 'NOTE: Picked up|WARN|incubator|^Time taken|^Spark'
```

```text
20261203T032913-57f004	ok	0	148.0	NULL
20261203T033328-42451e	fallida	1	87.2	construir_gold: FalloForzado: fallo forzado en construir_gold (intento 1)
20261203T033521-4b7276	ok	0	176.1	NULL
20261203T033957-9caa7d	ok	0	188.0	NULL
20261203T034338-04efad	parada	2	67.5	R8 fichero duplicado: ['teams_2024_main_event.csv', 'teams_2027_main_event.csv'] tienen el
20261203T033328-42451e	1	ingesta_bronze	1	ok	16.6	0	0	NULL
20261203T033328-42451e	2	validar_silver	1	ok	50.2	210	0	NULL
20261203T033328-42451e	3	construir_gold	1	fallida	0.0	NULL	NULL	FalloForzado: fallo forzado en construir_gold (intento 1)
20261203T033328-42451e	4	publicar_marts	0	omitida	NULL	NULL	NULL	NULL
20261203T033328-42451e	5	verificar	0	omitida	NULL	NULL	NULL	NULL
20261203T033521-4b7276	1	ingesta_bronze	1	ok	17.9	0	0	NULL
20261203T033521-4b7276	2	validar_silver	1	ok	53.8	210	0	NULL
20261203T033521-4b7276	3	construir_gold	1	fallida	0.0	NULL	NULL	FalloForzado: fallo forzado en construir_gold (intento 1)
20261203T033521-4b7276	3	construir_gold	2	ok	36.7	NULL	NULL	NULL
20261203T033521-4b7276	4	publicar_marts	1	ok	26.2	NULL	280	NULL
20261203T033521-4b7276	5	verificar	1	ok	17.6	NULL	NULL	NULL
20261203T033957-9caa7d	1	ingesta_bronze	1	ok	18.1	0	0	NULL
20261203T033957-9caa7d	2	validar_silver	1	ok	52.9	210	0	NULL
20261203T033957-9caa7d	3	construir_gold	1	ok	42.7	NULL	NULL	NULL
20261203T033957-9caa7d	4	publicar_marts	1	ok	27.2	NULL	280	NULL
20261203T033957-9caa7d	5	verificar	1	ok	19.0	NULL	NULL	NULL
20261203T034338-04efad	1	ingesta_bronze	1	fallida	28.6	NULL	NULL	R8 fichero duplicado: ['teams_2024_main_event.csv', 'teams_2
20261203T034338-04efad	2	validar_silver	0	omitida	NULL	NULL	NULL	NULL
20261203T034338-04efad	3	construir_gold	0	omitida	NULL	NULL	NULL	NULL
20261203T034338-04efad	4	publicar_marts	0	omitida	NULL	NULL	NULL	NULL
20261203T034338-04efad	5	verificar	0	omitida	NULL	NULL	NULL	NULL
construir_gold	wn_muestra_silver.equipo_anio	wn_muestra_gold.dim_anio	overwrite	NULL
construir_gold	wn_muestra_silver.campeon_anio	wn_muestra_gold.dim_campeon	overwrite	NULL
construir_gold	wn_muestra_silver.equipo_anio	wn_muestra_gold.dim_equipo	overwrite	NULL
construir_gold	wn_muestra_silver.campeon_anio	wn_muestra_gold.fact_campeon_anio	merge	NULL
construir_gold	wn_muestra_silver.equipo_anio	wn_muestra_gold.fact_equipo_anio	merge	NULL
publicar_marts	wn_muestra_gold.fact_campeon_anio	wn_muestra_gold.mart_campeon_anio	overwrite	154
publicar_marts	wn_muestra_gold.fact_equipo_anio	wn_muestra_gold.mart_equipo_anio	overwrite	56
publicar_marts	wn_muestra_gold.fact_equipo_anio	wn_muestra_gold.mart_region_anio	overwrite	35
publicar_marts	wn_muestra_gold.fact_campeon_anio	wn_muestra_gold.mart_rol_anio	overwrite	35
validar_silver	wn_muestra_bronze.champions_raw	wn_muestra_silver.campeon_anio	merge	154
validar_silver	wn_muestra_bronze.*_raw	wn_muestra_silver.cuarentena	merge	0
validar_silver	wn_muestra_bronze.teams_raw	wn_muestra_silver.equipo_anio	merge	56
20261203T034338-04efad	parada	2
fichero	R8	1	parada	20261203T034338-04efad
fichero	R8	1	parada	20261203T031228-d91bad
```
