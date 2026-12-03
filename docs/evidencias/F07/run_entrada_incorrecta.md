Estado: Acreditado — salida literal de un comando ejecutado por el agente (Observado)

# F07 — Entrada incorrecta: fichero duplicado (R8)

--entrada data/lake/entrada/prueba_r8 contiene teams_2027_main_event.csv, copia exacta de teams_2024 (preparada en F04 con --prueba-fallo --con-duplicado). La ingesta se detiene antes de escribir, las tareas siguientes se omiten y el código de salida es 2. Esto demuestra la reacción del orquestador a una entrada incorrecta; no demuestra todos los tipos de error posibles.

Fecha: 2026-12-03 04:45:12 +0100 · Código de salida: 0

```bash
docker exec -w /opt/proyecto -e PYTHONPATH=/opt/proyecto/src nexus-jupyter python3 -m worlds_nexus.run_pipeline --config config/pipeline.yaml --dataset sample --entrada data/lake/entrada/prueba_r8 2>&1 | grep -v -E 'NOTE: Picked up|WARN|incubator|chgrp'; echo "codigo de salida: ${PIPESTATUS[0]}"
```

```text
2026-12-03 03:43:59 INFO Inicio de la ejecución 20261203T034338-04efad (dataset=sample, años=todos, parámetros={'config': 'config/pipeline.yaml', 'dataset': 'sample', 'anios': None, 'entrada': 'data/lake/entrada/prueba_r8', 'full_refresh': False, 'fallo_forzado': None, 'reintentos': 0, 'pausa_ui': 0, 'solo': None})
2026-12-03 03:43:59 INFO Tarea ingesta_bronze: intento 1
2026-12-03 03:44:27 ERROR PARADA R8: R8 fichero duplicado: ['teams_2024_main_event.csv', 'teams_2027_main_event.csv'] tienen el mismo SHA-256 247553e7ae15…
2026-12-03 03:44:34 INFO Tarea ingesta_bronze: fallida en 28.6 s
2026-12-03 03:44:40 INFO Tarea validar_silver omitida por el error anterior
2026-12-03 03:44:47 INFO Tarea construir_gold omitida por el error anterior
2026-12-03 03:44:53 INFO Tarea publicar_marts omitida por el error anterior
2026-12-03 03:45:00 INFO Tarea verificar omitida por el error anterior
2026-12-03 03:45:11 INFO Fin de la ejecución 20261203T034338-04efad: estado=parada, código de salida=2
codigo de salida: 2
```
