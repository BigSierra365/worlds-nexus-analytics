# F03 — Validación: bronze, carga inicial 2020–2025

Estado: Acreditado — 12 ficheros reales cargados en bronze, filas y SHA-256 iguales a la referencia, carga idempotente

## Alcance

Fuente identificable y carga con notebook PySpark (**C.1**); escritura Delta (**C.4**, parcial: solo
bronze); base de la carga incremental y de la idempotencia (**D.1**, parcial).

## Entorno

2026-12-03; clúster `worlds-nexus`; Spark 4.1.4, Delta 4.3.0; dataset `real`, años 2020–2025;
pre-flight: 0 aplicaciones activas. Ejecución `20261203T025900-75a571`.

## Comandos ejecutados

```bash
docker exec -w /opt/proyecto/notebooks nexus-jupyter jupyter nbconvert --to notebook --execute --inplace 01_ingesta_bronze.ipynb
docker exec -w /opt/proyecto -e PYTHONPATH=/opt/proyecto/src nexus-jupyter python3 -m pytest -v
uvx ruff check src scripts tests
```

## Resultados observados

```text
Ficheros cargados: 12 | omitidos (ya cargados): 0
Filas escritas: 696
RESULTADO GLOBAL: OK
Antes: {'teams_raw': 96, 'champions_raw': 600}
Después: {'teams_raw': 96, 'champions_raw': 600}
Filas escritas en la repetición: 0 | omitidos: 12
```

| Tabla | Filas | Versión Delta |
|---|---|---|
| `wn_bronze.teams_raw` | 96 (6 × 16) | 1 (`WRITE`, 96 filas) |
| `wn_bronze.champions_raw` | 600 (92+94+103+98+104+109) | 1 (`WRITE`, 600 filas) |

## Comprobaciones

| Comprobación | Esperado | Obtenido | Resultado |
|---|---|---|---|
| Filas por fichero = `expected_counts.json` | 12 coincidencias | 12 OK | OK |
| `_hash_fichero` = SHA-256 de referencia | iguales | iguales | OK |
| Texto literal | `"70%"`, `"-1175"`, `"-"` sin convertir | `70%`, `-1175`, `-` | OK |
| Filas solo baneadas conservadas | presentes | `pos = '-'` presentes (p. ej. Lee Sin 2025) | OK |
| Idempotencia | 0 filas al repetir | 0 filas, 12 omitidos | OK |
| R8 (tests) | parada ante duplicado y deriva | 4 tests pasan | OK |
| Tests | todos pasan | 17 pasados (16 sin Spark + 1 con Spark) | OK |

## Incidencias

Ninguna observada.

## Límites

- Bronze demuestra una **carga fiel**, no la calidad: los porcentajes siguen siendo texto.
- Las celdas vacías del CSV (p. ej. `ELD%`) quedan como `NULL` en bronze: es el comportamiento del
  lector CSV de Spark para un campo vacío sin comillas; no se pierde información.
- R8 se ha probado con tests (ficheros de muestra), no todavía con una carga real duplicada (F06).

## Evidencias

`notebooks/01_ingesta_bronze.ipynb`, `docs/evidencias/F03/ingesta_bronze.md`,
`docs/evidencias/F03/pytest.md`, `src/worlds_nexus/bronze.py`, `tests/test_calidad.py`.
