Estado: Acreditado — job ejecutado en F07 (ejecución completa, fallo forzado, reintento y entrada incorrecta)

# Definición del job `worlds_nexus_pipeline`

Equivalente local a un job de Lakeflow Jobs. Lanzador: `python3 -m worlds_nexus.run_pipeline`
dentro del contenedor `nexus-jupyter` (driver), sobre el clúster Spark Standalone.

## Tareas y orden (DAG lineal)

```mermaid
flowchart LR
  A[ingesta_bronze] --> B[validar_silver] --> C[construir_gold] --> D[publicar_marts] --> E[verificar]
```

| # | Tarea | Hace | Escribe |
|---|---|---|---|
| 1 | `ingesta_bronze` | R8 (duplicado o deriva de esquema) y carga de ficheros nuevos o corregidos | `<p>bronze.teams_raw`, `champions_raw` |
| 2 | `validar_silver` | tipado, R1–R7, MERGE, cuarentena y métricas | `<p>silver.*` |
| 3 | `construir_gold` | dimensiones (overwrite) y hechos (MERGE) | `<p>gold.dim_*`, `fact_*` |
| 4 | `publicar_marts` | 4 marts con Wilson y vista de resumen | `<p>gold.mart_*`, `vw_resumen_anio` |
| 5 | `verificar` | conciliación CSV ↔ bronze ↔ silver ↔ gold y recuentos esperados | — |

`<p>` = `wn_` (datos reales) o `wn_muestra_` (muestra).

## Parámetros

| Parámetro | Valores | Uso |
|---|---|---|
| `--config` | ruta YAML | `config/pipeline.yaml` por defecto |
| `--dataset` | `sample` / `real` | origen y prefijo del catálogo |
| `--anios` | `2020-2025` o `2020,2021` | filtra ficheros y silver |
| `--entrada` | carpeta | ficheros extra (carga 2, pruebas) |
| `--full-refresh` | — | reconstruye silver desde bronze |
| `--fallo-forzado` | nombre de tarea | el primer intento de esa tarea falla |
| `--reintentos` | N ≥ 0 | intentos extra por tarea |
| `--pausa-ui` | segundos | mantiene la sesión para consultar la Spark UI |
| `--solo` | nombre de tarea | ejecuta una única tarea |

## Códigos de salida

`0` ok · `1` tarea fallida tras sus reintentos · `2` parada por R8 · `3` verificación con
diferencias · `4` argumentos o configuración no válidos.

## Observabilidad

- `<p>ops.pipeline_ejecuciones`: una fila por ejecución (estado `en_curso` → `ok` / `fallida` /
  `parada`, duración, parámetros en JSON, código de salida, mensaje de error).
- `<p>ops.pipeline_tareas`: una fila por intento (estado `ok` / `fallida` / `omitida`, duración,
  filas leídas y escritas, error).
- `<p>ops.linaje`: origen → destino, operación y filas por tarea.
- `<p>ops.vw_ultima_ejecucion`: última ejecución.
- Log en `data/lake/logs/<id_ejecucion>.log` (mensajes en español) y Spark UI en
  http://localhost:4040 mientras la aplicación está activa (`--pausa-ui`).

## Programación (documentada, no ejecutada de forma desatendida)

Windows, Programador de tareas, todos los días a las 06:00:

```powershell
schtasks /Create /TN "worlds_nexus_pipeline" /SC DAILY /ST 06:00 /TR "docker exec -w /opt/proyecto -e PYTHONPATH=/opt/proyecto/src nexus-jupyter python3 -m worlds_nexus.run_pipeline --dataset real --reintentos 1"
```

Linux/macOS (cron): `0 6 * * * docker exec ... python3 -m worlds_nexus.run_pipeline --dataset real --reintentos 1`.

## Equivalencia con Lakeflow Jobs

| Lakeflow Jobs | Esta edición |
|---|---|
| Job con tareas y dependencias | `TAREAS` en `run_pipeline.py` (DAG lineal) |
| Parámetros del job | argumentos de la CLI |
| Reintentos por tarea (`max_retries`) | `--reintentos N` |
| Historial de ejecuciones (Runs) | `<p>ops.pipeline_ejecuciones` y `pipeline_tareas` |
| Disparador programado | Programador de tareas / cron (documentado) |
| Alertas y notificaciones | No implementado: código de salida ≠ 0 y log |
| Job compute | aplicación Spark con 3 executors (`spark-defaults.conf`) |
