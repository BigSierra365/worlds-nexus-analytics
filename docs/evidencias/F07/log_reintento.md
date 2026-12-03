Estado: Acreditado — copia literal del log de una ejecución (Observado)

# F07 — Log de la ejecución 20261203T033521-4b7276 (reintento)

Fichero `data/lake/logs/20261203T033521-4b7276.log` (data/lake no se versiona). Se omiten las líneas de conciliación por fichero y por año con [...].

```text
2026-12-03 03:35:39 INFO Inicio de la ejecución 20261203T033521-4b7276 (dataset=sample, años=todos, parámetros={'config': 'config/pipeline.yaml', 'dataset': 'sample', 'anios': None, 'entrada': None, 'full_refresh': False, 'fallo_forzado': 'construir_gold', 'reintentos': 1, 'pausa_ui': 60, 'solo': None})
2026-12-03 03:35:39 INFO Tarea ingesta_bronze: intento 1
2026-12-03 03:35:57 INFO ingesta_bronze: 0 ficheros cargados, 14 omitidos (ya cargados), 0 filas
2026-12-03 03:36:02 INFO Tarea ingesta_bronze: ok en 17.9 s
2026-12-03 03:36:02 INFO Tarea validar_silver: intento 1
2026-12-03 03:36:54 INFO validar_silver: 210 leídas, válidas {'equipo_anio': 56, 'campeon_anio': 154}, insertadas/actualizadas 0, rechazos por regla {'equipo_anio': {}, 'campeon_anio': {}}
2026-12-03 03:36:59 INFO Tarea validar_silver: ok en 53.8 s
2026-12-03 03:36:59 INFO Tarea construir_gold: intento 1
2026-12-03 03:36:59 ERROR Tarea construir_gold: intento 1 fallido: FalloForzado: fallo forzado en construir_gold (intento 1)
2026-12-03 03:37:01 INFO Tarea construir_gold: intento 2
2026-12-03 03:37:36 INFO construir_gold: {'dim_anio': 7, 'dim_equipo': 8, 'dim_campeon': 23, 'dim_rol': 6, 'fact_equipo_anio': {'operacion': 'merge', 'insertadas': 0, 'actualizadas': 0}, 'fact_campeon_anio': {'operacion': 'merge', 'insertadas': 0, 'actualizadas': 0}}
2026-12-03 03:37:41 INFO Tarea construir_gold: ok en 36.7 s
2026-12-03 03:37:41 INFO Tarea publicar_marts: intento 1
2026-12-03 03:38:05 INFO publicar_marts: {'mart_equipo_anio': 56, 'mart_campeon_anio': 154, 'mart_rol_anio': 35, 'mart_region_anio': 35}
2026-12-03 03:38:10 INFO Tarea publicar_marts: ok en 26.2 s
2026-12-03 03:38:10 INFO Tarea verificar: intento 1
2026-12-03 03:38:27 INFO comprobación                                                 |   esperado |       obtenido | resultado
2026-12-03 03:38:27 INFO bronze vigente = silver + cuarentena: equipo_anio            |         56 |         56 + 0 | OK
2026-12-03 03:38:27 INFO bronze vigente = silver + cuarentena: campeon_anio           |        154 |        154 + 0 | OK
2026-12-03 03:38:27 INFO filas silver = hecho = mart: equipo_anio                     |         56 |        56 / 56 | OK
2026-12-03 03:38:27 INFO filas silver = hecho = mart: campeon_anio                    |        154 |      154 / 154 | OK
2026-12-03 03:38:27 INFO Verificación: 26 OK, 0 KO
2026-12-03 03:38:30 INFO Tarea verificar: ok en 17.6 s
2026-12-03 03:38:33 INFO Fin de la ejecución 20261203T033521-4b7276: estado=ok, código de salida=0
2026-12-03 03:38:33 INFO Pausa de 60 s para consultar la Spark UI
```
