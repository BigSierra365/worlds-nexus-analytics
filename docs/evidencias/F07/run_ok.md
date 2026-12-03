Estado: Acreditado — salida literal de un comando ejecutado por el agente (Observado)

# F07 — Ejecución completa del pipeline (muestra)

Ejecución completa de las 5 tareas con el dataset sample (2020–2026) y pausa de 75 s al final para capturar la Spark UI. El filtro quita la línea NOTE de la JVM y los avisos WARN. Esto demuestra la ejecución encadenada, el registro y la verificación; no es Lakeflow Jobs.

Fecha: 2026-12-03 04:33:13 +0100 · Código de salida: 0

```bash
docker exec -w /opt/proyecto -e PYTHONPATH=/opt/proyecto/src nexus-jupyter python3 -m worlds_nexus.run_pipeline --config config/pipeline.yaml --dataset sample --pausa-ui 75 2>&1 | grep -v -E 'NOTE: Picked up|WARN|incubator|chgrp'; echo "codigo de salida: ${PIPESTATUS[0]}"
```

```text
2026-12-03 03:29:30 INFO Inicio de la ejecución 20261203T032913-57f004 (dataset=sample, años=todos, parámetros={'config': 'config/pipeline.yaml', 'dataset': 'sample', 'anios': None, 'entrada': None, 'full_refresh': False, 'fallo_forzado': None, 'reintentos': 0, 'pausa_ui': 75, 'solo': None})
2026-12-03 03:29:30 INFO Tarea ingesta_bronze: intento 1
2026-12-03 03:29:49 INFO ingesta_bronze: 1 ficheros cargados, 13 omitidos (ya cargados), 8 filas
2026-12-03 03:29:53 INFO Tarea ingesta_bronze: ok en 21.4 s
2026-12-03 03:29:53 INFO Tarea validar_silver: intento 1
2026-12-03 03:30:49 INFO validar_silver: 210 leídas, válidas {'equipo_anio': 56, 'campeon_anio': 154}, insertadas/actualizadas 0, rechazos por regla {'equipo_anio': {}, 'campeon_anio': {}}
2026-12-03 03:30:51 INFO Tarea validar_silver: ok en 56.6 s
2026-12-03 03:30:51 INFO Tarea construir_gold: intento 1
2026-12-03 03:31:14 INFO construir_gold: {'dim_anio': 7, 'dim_equipo': 8, 'dim_campeon': 23, 'dim_rol': 6, 'fact_equipo_anio': {'operacion': 'create', 'insertadas': 56, 'actualizadas': 0}, 'fact_campeon_anio': {'operacion': 'create', 'insertadas': 154, 'actualizadas': 0}}
2026-12-03 03:31:17 INFO Tarea construir_gold: ok en 24.7 s
2026-12-03 03:31:17 INFO Tarea publicar_marts: intento 1
2026-12-03 03:31:33 INFO publicar_marts: {'mart_equipo_anio': 56, 'mart_campeon_anio': 154, 'mart_rol_anio': 35, 'mart_region_anio': 35}
2026-12-03 03:31:36 INFO Tarea publicar_marts: ok en 17.6 s
2026-12-03 03:31:36 INFO Tarea verificar: intento 1
2026-12-03 03:31:52 INFO comprobación                                                 |   esperado |       obtenido | resultado
2026-12-03 03:31:52 INFO filas CSV = bronze: teams_2026_main_event.csv (4400f670)     |          8 |              8 | OK
2026-12-03 03:31:52 INFO filas CSV = bronze: teams_2024_main_event.csv (247553e7)     |          8 |              8 | OK
2026-12-03 03:31:52 INFO filas CSV = bronze: teams_2025_main_event.csv (79625177)     |          8 |              8 | OK
2026-12-03 03:31:52 INFO filas CSV = bronze: teams_2021_main_event.csv (d5d0e2dd)     |          8 |              8 | OK
2026-12-03 03:31:52 INFO filas CSV = bronze: teams_2023_main_event.csv (56101d0a)     |          8 |              8 | OK
2026-12-03 03:31:52 INFO filas CSV = bronze: teams_2026_main_event.csv (4f8df458)     |         11 |             11 | OK
2026-12-03 03:31:52 INFO filas CSV = bronze: teams_2020_main_event.csv (c14041be)     |          8 |              8 | OK
2026-12-03 03:31:52 INFO filas CSV = bronze: teams_2022_main_event.csv (b402ca6b)     |          8 |              8 | OK
2026-12-03 03:31:52 INFO filas CSV = bronze: champions_2026_main_event.csv (190098ad) |         22 |             22 | OK
2026-12-03 03:31:52 INFO filas CSV = bronze: champions_2022_main_event.csv (7f8ef2ff) |         21 |             21 | OK
2026-12-03 03:31:52 INFO filas CSV = bronze: champions_2025_main_event.csv (e6136d4f) |         21 |             21 | OK
2026-12-03 03:31:52 INFO filas CSV = bronze: champions_2021_main_event.csv (177be719) |         23 |             23 | OK
2026-12-03 03:31:52 INFO filas CSV = bronze: champions_2020_main_event.csv (be6138b4) |         22 |             22 | OK
2026-12-03 03:31:52 INFO filas CSV = bronze: champions_2024_main_event.csv (b310242a) |         23 |             23 | OK
2026-12-03 03:31:52 INFO filas CSV = bronze: champions_2023_main_event.csv (f2bcd70f) |         22 |             22 | OK
2026-12-03 03:31:52 INFO bronze vigente = silver + cuarentena: equipo_anio            |         56 |         56 + 0 | OK
2026-12-03 03:31:52 INFO bronze vigente = silver + cuarentena: campeon_anio           |        154 |        154 + 0 | OK
2026-12-03 03:31:52 INFO partidas 2020: dim = equipos/2 = campeones/10                |         12 |        12 / 12 | OK
2026-12-03 03:31:52 INFO partidas 2021: dim = equipos/2 = campeones/10                |         14 |        14 / 14 | OK
2026-12-03 03:31:52 INFO partidas 2022: dim = equipos/2 = campeones/10                |         16 |        16 / 16 | OK
2026-12-03 03:31:52 INFO partidas 2023: dim = equipos/2 = campeones/10                |         18 |        18 / 18 | OK
2026-12-03 03:31:52 INFO partidas 2024: dim = equipos/2 = campeones/10                |         20 |        20 / 20 | OK
2026-12-03 03:31:52 INFO partidas 2025: dim = equipos/2 = campeones/10                |         22 |        22 / 22 | OK
2026-12-03 03:31:52 INFO partidas 2026: dim = equipos/2 = campeones/10                |         24 |        24 / 24 | OK
2026-12-03 03:31:52 INFO filas silver = hecho = mart: equipo_anio                     |         56 |        56 / 56 | OK
2026-12-03 03:31:52 INFO filas silver = hecho = mart: campeon_anio                    |        154 |      154 / 154 | OK
2026-12-03 03:31:52 INFO Verificación: 26 OK, 0 KO
2026-12-03 03:31:54 INFO Tarea verificar: ok en 16.1 s
2026-12-03 03:31:56 INFO Fin de la ejecución 20261203T032913-57f004: estado=ok, código de salida=0
2026-12-03 03:31:56 INFO Pausa de 75 s para consultar la Spark UI
codigo de salida: 0
```
