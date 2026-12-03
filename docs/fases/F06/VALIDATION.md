# F06 — Validación: segunda carga incremental

Estado: Acreditado — MERGE con inserciones y actualización, duplicado rechazado, filas sucias en cuarentena, historial, time travel e idempotencia con datos reales

## Alcance

Delta + MERGE + segunda carga + deduplicación + claves (**D.1**); historial (**D.2**); demostrar la
segunda carga y cómo evita duplicados y pérdidas (**D.3**); reglas al incumplirse con datos reales
(**E.1**).

## Entorno

2026-12-03; clúster `worlds-nexus`; Spark 4.1.4, Delta 4.3.0; dataset `real`; pre-flight: 0
aplicaciones activas. Ejecuciones `20261203T040248-2e8ca3` (2a), `20261203T040330-ee85f2` (2b),
`20261203T040655-80377b` (repetición).

## Comandos ejecutados

```bash
docker exec nexus-jupyter /opt/spark/bin/spark-sql -e "RESTORE TABLE ... TO VERSION AS OF ..."   # INC-05
docker exec -w /opt/proyecto/notebooks nexus-jupyter jupyter nbconvert --to notebook --execute --inplace 05_carga_incremental.ipynb
```

El notebook llama a `scripts/preparar_carga_incremental.py` y a `run_pipeline --dataset real
--entrada data/lake/entrada/carga2` reutilizando su sesión Spark.

## Resultados observados

| Tabla / año | Antes | Después | Diferencia |
|---|---|---|---|
| `equipo_anio` 2020–2025 | 96 | 96 | 0 |
| `equipo_anio` 2026 | 0 | 16 | +16 |
| `campeon_anio` 2020–2025 | 600 | 600 | 0 |
| `campeon_anio` 2026 | 0 | 108 | +108 |

```text
Código de salida carga 2a: 2      (R8: teams_2025 y teams_2027 tienen el mismo SHA-256)
¿Silver sin cambios?: True
wn_silver.equipo_anio  v3 MERGE  insertadas 16  actualizadas 1  copiadas 95
wn_silver.campeon_anio v3 MERGE  insertadas 108 actualizadas 0  copiadas 600
|R2|2026|Equipo Prueba R2|valor no convertible en: partidas|
|R3|2026|Equipo Prueba R3|W+L (5) distinto de GP (4)|
|R7|2026|Equipo Prueba R7|equipo sin mapeo de región: Equipo Prueba R7|
antes (versión 2) 100 Thieves 30.80  |  después (actual) 100 Thieves 30.90
Repetición: v4 MERGE insertadas 0 actualizadas 0; ¿Mismos recuentos?: True
Verificación: 26 OK, 0 KO
```

## Comprobaciones

| Comprobación | Esperado | Obtenido | Resultado |
|---|---|---|---|
| Duplicado rechazado | código 2, sin cambios | código 2, silver igual | OK |
| Año nuevo insertado | 16 + 108 filas | 16 + 108 | OK |
| Fichero corregido | 1 actualización, 0 inserciones en 2025 | 1 actualizada | OK |
| Filas sucias | 3 en cuarentena, 2026 válido | R2, R3, R7; 16 equipos válidos | OK |
| Bronze vigente = silver + cuarentena | 115 = 112 + 3 | igual | OK |
| Time travel | valor anterior visible | 30,80 → 30,90; 0 filas de 2026 en v2 | OK |
| Idempotencia | 0 cambios al repetir | 0 insertadas, 0 actualizadas | OK |
| Tests | pasan | 39 pasados | OK |

## Incidencias

INC-05 (fallo del notebook a mitad de ejecución, recuperado con `RESTORE`), resuelta.

## Límites

- La segunda carga está **preparada** a partir de los ficheros reales (año 2026 real; corrección,
  duplicado y filas sucias construidos), no procede de una nueva descarga.
- El historial Delta muestra también la primera ejecución fallida (v1) y el `RESTORE` (v2): se
  conservan como evidencia de INC-05.
- MERGE no borra claves que desaparezcan de un fichero corregido (no hay borrados en el origen).

## Evidencias

`notebooks/05_carga_incremental.ipynb`, `docs/evidencias/F06/` (`carga_incremental.md`,
`manifiesto_carga2.md`, `restore_inc05.md`, `pytest.md`), `scripts/preparar_carga_incremental.py`,
`docs/expected_counts.json` (`esperado_pipeline.real`, 2020–2026).
