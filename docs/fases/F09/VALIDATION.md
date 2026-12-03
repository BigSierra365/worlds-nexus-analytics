# F09 — Validación: optimización

Estado: Acreditado — estado inicial, mejora justificada y comparación con el mismo método; mejora pequeña y así se declara

## Alcance

Estado inicial: tiempo, plan, operaciones costosas y tamaño (**G.1**); mejora justificada y
comparación antes/después (**G.2**); no usar VACUUM sin entender la retención (**G.3**).

## Entorno

2026-12-03; clúster `worlds-nexus` (3 executors × 1 núcleo); Spark 4.1.4, Delta 4.3.0; datos reales
(`wn_gold.fact_campeon_anio`, 708 filas, 1 fichero, 93 386 bytes); pre-flight: 0 aplicaciones activas.

## Comandos ejecutados

```bash
docker exec -w /opt/proyecto/notebooks nexus-jupyter jupyter nbconvert --to notebook --execute --inplace 07_optimizacion.ipynb
```

Método: 1 ejecución de calentamiento + 3 medidas con `collect()`; mediana; tareas por ejecución con
la API REST de la Spark UI (`/api/v1/applications/<app>/stages`).

## Resultados observados (observación, no benchmark)

| Escenario | Mediana (s) | Mínimo (s) | Tareas por ejecución | Frente a 1 |
|---|---|---|---|---|
| 1. Por defecto (200 particiones de shuffle, AQE activo) | 3,425 | 3,346 | 157 | 1,00 |
| 2. Contraste: sin AQE ni broadcast automático | 6,268 | 6,112 | 955 | 1,83 |
| 3. `shuffle.partitions = 6` | 2,816 | 2,780 | 157 | 0,82 |
| 4. 3 + `OPTIMIZE ZORDER BY (anio)` | 3,146 | 3,094 | 157 | 0,92 |

Plan inicial: dos `BroadcastHashJoin` (dimensiones de campeones y roles, por debajo de 10 MB) y dos
`Exchange hashpartitioning(..., 200)` para las agregaciones. Sin AQE ni broadcast: tres
`SortMergeJoin` con `Exchange` de 200 particiones cada uno. `OPTIMIZE`: `numFilesAdded 1`,
`numFilesRemoved 1`; `numFiles` sigue en 1.

## Comprobaciones

| Comprobación | Esperado | Obtenido | Resultado |
|---|---|---|---|
| Plan inicial guardado | `explain("formatted")` | guardado | OK |
| Operaciones costosas identificadas | joins y shuffles | 2 broadcast joins y 2 exchanges | OK |
| Mismo método antes y después | 3 medidas + mediana | igual en los 4 escenarios | OK |
| VACUUM seguro | solo DRY RUN, 168 h | DRY RUN con `RETAIN 168 HOURS` | OK |

## Incidencias

Ninguna.

## Límites

- Con ~700 filas el coste lo domina la planificación de tareas, no los datos: las diferencias son de
  décimas de segundo y pueden variar entre ejecuciones.
- El escenario 3 mejora el tiempo pero no el número de tareas: AQE ya agrupaba las particiones
  vacías; la mejora es pequeña.
- `OPTIMIZE ZORDER` no aporta aquí (1 fichero); el escenario 4 tardó algo más que el 3, dentro del
  ruido observado. Se demuestra el comando, no una mejora.
- El escenario 2 es un contraste artificial para mostrar lo que aportan AQE y el broadcast.

## Evidencias

`notebooks/07_optimizacion.ipynb`, `docs/evidencias/F09/optimizacion.md`, `sql/04_optimizacion.sql`,
`docs/DECISIONES.md` (D-18).
