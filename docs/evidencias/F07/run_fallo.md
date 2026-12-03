Estado: Acreditado — salida literal de un comando ejecutado por el agente (Observado)

# F07 — Fallo forzado sin reintentos

--fallo-forzado construir_gold --reintentos 0: la tarea falla en su primer (y único) intento, las tareas siguientes se omiten y el código de salida es 1. Esto demuestra el tratamiento de errores y su registro; el fallo es provocado, no un error real.

Fecha: 2026-12-03 04:35:13 +0100 · Código de salida: 0

```bash
docker exec -w /opt/proyecto -e PYTHONPATH=/opt/proyecto/src nexus-jupyter python3 -m worlds_nexus.run_pipeline --config config/pipeline.yaml --dataset sample --fallo-forzado construir_gold --reintentos 0 2>&1 | grep -v -E 'NOTE: Picked up|WARN|incubator|chgrp|^20.* INFO (filas CSV|partidas 20)'; echo "codigo de salida: ${PIPESTATUS[0]}"
```

```text
2026-12-03 03:33:47 INFO Inicio de la ejecución 20261203T033328-42451e (dataset=sample, años=todos, parámetros={'config': 'config/pipeline.yaml', 'dataset': 'sample', 'anios': None, 'entrada': None, 'full_refresh': False, 'fallo_forzado': 'construir_gold', 'reintentos': 0, 'pausa_ui': 0, 'solo': None})
2026-12-03 03:33:47 INFO Tarea ingesta_bronze: intento 1
2026-12-03 03:34:03 INFO ingesta_bronze: 0 ficheros cargados, 14 omitidos (ya cargados), 0 filas
2026-12-03 03:34:07 INFO Tarea ingesta_bronze: ok en 16.6 s
2026-12-03 03:34:07 INFO Tarea validar_silver: intento 1
2026-12-03 03:34:56 INFO validar_silver: 210 leídas, válidas {'equipo_anio': 56, 'campeon_anio': 154}, insertadas/actualizadas 0, rechazos por regla {'equipo_anio': {}, 'campeon_anio': {}}
2026-12-03 03:34:59 INFO Tarea validar_silver: ok en 50.2 s
2026-12-03 03:34:59 INFO Tarea construir_gold: intento 1
2026-12-03 03:34:59 ERROR Tarea construir_gold: intento 1 fallido: FalloForzado: fallo forzado en construir_gold (intento 1)
2026-12-03 03:35:01 INFO Tarea construir_gold: fallida en 0.0 s
2026-12-03 03:35:03 INFO Tarea publicar_marts omitida por el error anterior
2026-12-03 03:35:09 INFO Tarea verificar omitida por el error anterior
2026-12-03 03:35:12 INFO Fin de la ejecución 20261203T033328-42451e: estado=fallida, código de salida=1
codigo de salida: 1
```
