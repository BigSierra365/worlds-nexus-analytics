Estado: Acreditado — salida literal de un comando ejecutado por el agente (Observado)

# F07 — Ejecución completa tras corregir INC-04

Misma ejecución completa con el dataset sample después de cambiar la sobrescritura de dimensiones y marts a INSERT OVERWRITE. Esto demuestra que ya no aparecen los errores HiveAlterHandler; el resto del resultado no cambia.

Fecha: 2026-12-03 04:43:25 +0100 · Código de salida: 0

```bash
docker exec -w /opt/proyecto -e PYTHONPATH=/opt/proyecto/src nexus-jupyter python3 -m worlds_nexus.run_pipeline --config config/pipeline.yaml --dataset sample 2>&1 | grep -v -E 'NOTE: Picked up|WARN|incubator|chgrp|^20.* INFO (filas CSV|partidas 20)'; echo "codigo de salida: ${PIPESTATUS[0]}"
```

```text
2026-12-03 03:40:17 INFO Inicio de la ejecución 20261203T033957-9caa7d (dataset=sample, años=todos, parámetros={'config': 'config/pipeline.yaml', 'dataset': 'sample', 'anios': None, 'entrada': None, 'full_refresh': False, 'fallo_forzado': None, 'reintentos': 0, 'pausa_ui': 0, 'solo': None})
2026-12-03 03:40:17 INFO Tarea ingesta_bronze: intento 1
2026-12-03 03:40:35 INFO ingesta_bronze: 0 ficheros cargados, 14 omitidos (ya cargados), 0 filas
2026-12-03 03:40:40 INFO Tarea ingesta_bronze: ok en 18.1 s
2026-12-03 03:40:40 INFO Tarea validar_silver: intento 1
2026-12-03 03:41:31 INFO validar_silver: 210 leídas, válidas {'equipo_anio': 56, 'campeon_anio': 154}, insertadas/actualizadas 0, rechazos por regla {'equipo_anio': {}, 'campeon_anio': {}}
2026-12-03 03:41:36 INFO Tarea validar_silver: ok en 52.9 s
2026-12-03 03:41:36 INFO Tarea construir_gold: intento 1
2026-12-03 03:42:14 INFO construir_gold: {'dim_anio': 7, 'dim_equipo': 8, 'dim_campeon': 23, 'dim_rol': 6, 'fact_equipo_anio': {'operacion': 'merge', 'insertadas': 0, 'actualizadas': 0}, 'fact_campeon_anio': {'operacion': 'merge', 'insertadas': 0, 'actualizadas': 0}}
2026-12-03 03:42:22 INFO Tarea construir_gold: ok en 42.7 s
2026-12-03 03:42:22 INFO Tarea publicar_marts: intento 1
2026-12-03 03:42:47 INFO publicar_marts: {'mart_equipo_anio': 56, 'mart_campeon_anio': 154, 'mart_rol_anio': 35, 'mart_region_anio': 35}
2026-12-03 03:42:57 INFO Tarea publicar_marts: ok en 27.2 s
2026-12-03 03:42:57 INFO Tarea verificar: intento 1
2026-12-03 03:43:16 INFO comprobación                                                 |   esperado |       obtenido | resultado
2026-12-03 03:43:16 INFO bronze vigente = silver + cuarentena: equipo_anio            |         56 |         56 + 0 | OK
2026-12-03 03:43:16 INFO bronze vigente = silver + cuarentena: campeon_anio           |        154 |        154 + 0 | OK
2026-12-03 03:43:16 INFO filas silver = hecho = mart: equipo_anio                     |         56 |        56 / 56 | OK
2026-12-03 03:43:16 INFO filas silver = hecho = mart: campeon_anio                    |        154 |      154 / 154 | OK
2026-12-03 03:43:16 INFO Verificación: 26 OK, 0 KO
2026-12-03 03:43:20 INFO Tarea verificar: ok en 19.0 s
2026-12-03 03:43:23 INFO Fin de la ejecución 20261203T033957-9caa7d: estado=ok, código de salida=0
codigo de salida: 0
```
