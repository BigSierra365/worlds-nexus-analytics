# F07 — Validación: orquestación

Estado: Acreditado — pipeline de 5 tareas ejecutado en el clúster con éxito, con fallo forzado, con reintento y con entrada incorrecta; todo registrado

## Alcance

Tareas y orden (**F.1**), ejecución completa (**F.2**), error o entrada incorrecta (**F.3**), observar
el estado (**F.4**), reintentos y programación (**F.5**); parámetros y configuración (**H.2**).

## Entorno

2026-12-03; clúster `worlds-nexus`; Spark 4.1.4, Delta 4.3.0; dataset `sample` (`wn_muestra_*`);
pre-flight: 0 aplicaciones activas antes de cada ejecución; ejecuciones una a una.

## Comandos ejecutados

```bash
python3 -m worlds_nexus.run_pipeline --dataset sample --pausa-ui 75                                   # run_ok.md
python3 -m worlds_nexus.run_pipeline --dataset sample --fallo-forzado construir_gold --reintentos 0  # run_fallo.md
python3 -m worlds_nexus.run_pipeline --dataset sample --fallo-forzado construir_gold --reintentos 1 --pausa-ui 60   # run_reintento.md
python3 -m worlds_nexus.run_pipeline --dataset sample                                                 # run_tras_inc04.md
python3 -m worlds_nexus.run_pipeline --dataset sample --entrada data/lake/entrada/prueba_r8          # run_entrada_incorrecta.md
```

(todos con `docker exec -w /opt/proyecto -e PYTHONPATH=/opt/proyecto/src nexus-jupyter`)

## Resultados observados

| Ejecución | Estado | Código | Duración (s, observación) |
|---|---|---|---|
| 20261203T032913-57f004 (completa) | ok | 0 | 148,0 |
| 20261203T033328-42451e (fallo, 0 reintentos) | fallida | 1 | 87,2 |
| 20261203T033521-4b7276 (fallo, 1 reintento) | ok | 0 | 176,1 |
| 20261203T033957-9caa7d (completa tras INC-04) | ok | 0 | 188,0 |
| 20261203T034338-04efad (duplicado R8) | parada | 2 | 67,5 |

```text
construir_gold	1	fallida	... FalloForzado: fallo forzado en construir_gold (intento 1)
construir_gold	2	ok	36.7
ERROR PARADA R8: R8 fichero duplicado: ['teams_2024_main_event.csv', 'teams_2027_main_event.csv'] tienen el mismo SHA-256 247553e7ae15…
Verificación: 26 OK, 0 KO
```

## Comprobaciones

| Comprobación | Esperado | Obtenido | Resultado |
|---|---|---|---|
| 5 tareas en orden | ok, código 0 | ok, código 0, 26/26 verificaciones | OK |
| Fallo sin reintentos | código 1, tareas siguientes omitidas | código 1, `publicar_marts` y `verificar` omitidas | OK |
| Fallo con 1 reintento | intento 1 fallido, intento 2 ok, código 0 | igual | OK |
| Entrada incorrecta (duplicado) | código 2, nada escrito, métrica `parada` | código 2, 4 tareas omitidas, fila R8 `parada` | OK |
| Estado observable | tablas de ops, log, Spark UI | consultas en `tablas_ops.md`, log, 2 capturas | OK |
| Tests (CLI y e2e) | pasan | 7 pasados en `test_pipeline.py` | OK |

## Incidencias

INC-04 (errores `HiveAlterHandler` al reescribir tablas gold), resuelta en esta fase.

## Límites

- **No es Lakeflow Jobs:** no hay UI de jobs, alertas ni programador gestionado; la programación
  está documentada, no se ha ejecutado de forma desatendida.
- El fallo es provocado (`--fallo-forzado`); la entrada incorrecta probada por el orquestador es el
  duplicado R8 (las filas sucias por el pipeline se prueban con datos reales en F06).
- Las duraciones son observaciones con volúmenes pequeños, no benchmarks.

## Evidencias

`docs/evidencias/F07/` (`run_ok.md`, `run_fallo.md`, `run_reintento.md`, `run_tras_inc04.md`,
`run_entrada_incorrecta.md`, `tablas_ops.md`, `log_reintento.md`, `pytest.md`),
`docs/assets/screenshots/f07-01-spark-ui-jobs.png`, `f07-02-spark-ui-executors.png`,
`jobs/configuracion.md`, `src/worlds_nexus/run_pipeline.py`, `tests/test_pipeline.py`.
