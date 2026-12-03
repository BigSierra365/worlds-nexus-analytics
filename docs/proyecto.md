Estado: Acreditado — informe final; cada cifra procede de docs/evidencias/ y los límites se indican en cada apartado

# 1. Portada

**Worlds Nexus Analytics**
Ingeniería de datos sobre los Worlds de League of Legends (2020–2026) con PySpark y Delta Lake

Proyecto final — Práctica 17 (DP-750: Azure Databricks Data Engineer Associate)
Autor: Emmanuel Grande Sierra (GitHub BigSierra365) · 3 de diciembre de 2026
Repositorio: https://github.com/BigSierra365/worlds-nexus-analytics

# 2. Objetivo

Diseñar, implementar, documentar y demostrar una plataforma de datos de nivel 3 que cubra los ocho
bloques del enunciado (A–H): entorno y catálogo, seguridad y gobierno, ingesta y transformación,
Delta Lake con carga incremental, calidad, orquestación, optimización y despliegue reproducible.
El producto final son cuatro *data marts* que permiten a analistas y comentaristas comparar equipos,
campeones, roles y regiones entre ediciones, consultables en SQL y en dos cuadros de mando
(Streamlit y Power BI). Ninguna cifra de este informe se afirma sin una ejecución registrada en el
repositorio.

# 3. Caso de uso y fuentes de datos

- **Problema.** El Main Event del Worlds cambia de formato cada año y los equipos juegan entre 4 y
  21 partidas. Comparar winrates brutos engaña: un 100 % con una partida no equivale a un 75 % con
  dieciséis.
- **Solución.** Marts por equipo, campeón, rol y región en los que el winrate va siempre
  acompañado de su intervalo de Wilson al 95 % y del número de partidas.
- **Fuente.** 14 CSV agregados de Oracle's Elixir (Team Stats y Champion Stats, 2020–2026): 16
  equipos por año y entre 92 y 109 filas de campeones. Se publican sin modificar, con atribución y
  SHA-256 (`DATA_NOTICE.md`); no se han encontrado términos de redistribución (LIM-05).
- **Problemas del origen.** Campos entrecomillados, porcentajes como texto (`"45%"`), vacíos,
  signos negativos y ninguna columna de año ni de región. La primera descarga contenía ficheros de
  equipos duplicados entre años (INC-01), lo que motivó las reglas R4 y R8.
- **Muestra.** `data/sample/`: 14 CSV ficticios con el mismo formato (semilla 750) para tests y CI.

# 4. Arquitectura

![Arquitectura](arquitectura.png)

- Clúster Spark Standalone 4.1.4 en Docker: 1 master y 3 workers de 2 núcleos y 2 GB; cada
  aplicación usa 3 executors de 1 núcleo y 1 GB. Delta Lake 4.3.0 y metastore Hive sobre Derby.
- Catálogo lógico `worlds_nexus` = bases de datos `wn_bronze`, `wn_silver`, `wn_gold` y `wn_ops`
  (la muestra usa `wn_muestra_*`). Bronze externa; el resto, gestionado.
- Orquestador `run_pipeline.py`: `ingesta_bronze → validar_silver → construir_gold →
  publicar_marts → verificar`, con reintentos, códigos de salida y registro en `wn_ops`.
- Consumo: exportación de Gold a CSV y dos cuadros de mando, Streamlit + Plotly y Power BI.
- Por qué local y no Azure Databricks (`docs/DECISIONES_ENTORNO.md`, `docs/COMPARATIVA.md`,
  LIM-04): mismas APIs de Spark y Delta y coste cero; sin Unity Catalog, Lakeflow Jobs ni
  autoescalado, que se sustituyen por equivalentes documentados.

# 5. Modelo y estructura de los datos

| Capa | Tablas | Clave | Filas (reales 2020–2026) |
|---|---|---|---|
| Bronze | `teams_raw`, `champions_raw` | fichero + hash | todo texto + metadatos |
| Silver | `equipo_anio` / `campeon_anio` | (`anio`, `equipo`) / (`anio`, `campeon`, `posicion`) | 112 / 708 |
| Silver | `cuarentena`, `calidad_metricas` | ejecución, entidad, regla | 3 filas sucias de prueba |
| Gold | `dim_anio`, `dim_equipo`, `dim_campeon`, `dim_rol` | `anio`, `xxhash64(nombre)`, `rol` | 7, 43, 156, 6 |
| Gold | `fact_equipo_anio`, `fact_campeon_anio` | (`anio`, `sk_*`[, `rol`]) | 112, 708 |
| Marts | `mart_equipo_anio`, `mart_campeon_anio`, `mart_rol_anio`, `mart_region_anio` | por año | 112, 708, 35, 43 |
| Ops | `pipeline_ejecuciones`, `pipeline_tareas`, `linaje` | ejecución, tarea, intento | — |

Diccionario completo en `docs/DICCIONARIO_DATOS.md`. Fuente de las cifras:
`docs/evidencias/F06/carga_incremental.md`, confirmadas de nuevo en la reproducción limpia
(`docs/evidencias/F10/`).

# 6. Bloques DP-750 implementados

| Bloque | Qué se hizo | Estado | Evidencia |
|---|---|---|---|
| A | Cómputo justificado; catálogo por capas; bronze externa frente a gestionadas; vistas | Acreditado | `docs/fases/F01`, `F02` |
| B | Comentarios, propiedades de gobierno, vistas por rol, linaje, intento real de GRANT | Parcial (LIM-03) | `docs/fases/F08` |
| C | Ingesta con SHA-256, tipado, año y región, joins, agregados, Wilson, conciliación | Acreditado | `docs/fases/F03`–`F05` |
| D | MERGE por clave, segunda carga, historial y time travel, modelo dimensional | Acreditado | `docs/fases/F05`, `F06` |
| E | Reglas R1–R8, cuarentena con motivo, métricas, pruebas de fallo | Acreditado | `docs/fases/F04`, `F06` |
| F | Orquestador de 5 tareas, reintentos, códigos de salida, registro y logs | Acreditado (programación documentada) | `docs/fases/F07` |
| G | Plan inicial, 4 escenarios medidos, OPTIMIZE, VACUUM seguro | Acreditado (mejora pequeña) | `docs/fases/F09` |
| H | Rama y PR por fase, configuración separada, 39 tests, CI, reproducción desde clon limpio | Acreditado | `docs/fases/F10`, `tests/`, `.github/workflows/ci.yml` |

Correspondencia con las áreas de la certificación: A → entorno (15–20 %); B → gobierno
(15–20 %); C, D y E → procesamiento (30–35 %); F, G y H → pipelines y cargas de trabajo (30–35 %).

# 7. Fragmentos de código relevantes

Porcentaje a decimal sin UDF (`src/worlds_nexus/silver.py`):

```python
def pct_a_decimal(c):
    numero = F.regexp_replace(F.trim(c), "%$", "").try_cast("decimal(9,4)")
    return F.when(es_vacio(c), F.lit(None)).otherwise(numero / F.lit(100)).cast("decimal(9,4)")
```

MERGE que solo actualiza filas cambiadas (`silver.py`):

```python
(DeltaTable.forName(spark, tabla).alias("t").merge(df.alias("s"), cond)
 .whenMatchedUpdateAll(condition="t._hash_registro <> s._hash_registro")
 .whenNotMatchedInsertAll().execute())
```

Intervalo de Wilson como columna nativa (`gold.py`):

```python
centro = (p + z2 / (2 * n)) / (1 + z2 / n)
margen = z * F.sqrt(p * (1 - p) / n + z2 / (4 * n * n)) / (1 + z2 / n)
```

Regla R3 por fila (`calidad.py`):

```python
_fallo("R3", (F.col("victorias") + F.col("derrotas")) != F.col("partidas"),
       F.format_string("W+L (%s) distinto de GP (%s)", F.col("victorias") + F.col("derrotas"),
                       F.col("partidas")))
```

La misma fórmula de Wilson, en DAX, para el informe de Power BI (`powerbi/medidas.dax`):

```text
IC Wilson inf. =
VAR n = [Total partidas]
VAR p = [Winrate (%)]
VAR z = 1.96
RETURN IF ( n > 0,
    ( p + z * z / ( 2 * n ) - z * SQRT ( p * ( 1 - p ) / n + z * z / ( 4 * n * n ) ) )
        / ( 1 + z * z / n ) )
```

# 8. Calidad, seguridad, automatización, optimización y consumo

**Calidad.** R1 clave única · R2 tipos · R3 consistencia (W+L = GP, GP > 0, porcentajes 0–100) · R4
partidas equipos/2 = campeones/10 por año · R5 campeón en lista (opcional) · R6 rangos por año · R7
región · R8 duplicado o deriva de esquema (detiene la carga). Los datos reales no tienen rechazos;
con filas sucias construidas, R2, R3 y R7 las envían a cuarentena con su motivo, y un duplicado
detiene la carga con código 2 (F04, F06). Conciliación CSV ↔ bronze ↔ silver ↔ gold sin
diferencias (F05).

**Seguridad y gobierno.** Comentarios de tabla y columna; propiedades `gobierno.*` (propietario,
clasificación, etiquetas); vista de caster con 8 de 13 columnas y 32 de 112 filas; vista de analista
con 338 de 708 filas; linaje por tarea en `wn_ops.linaje`; `GRANT` rechazado por Spark OSS con el
error real `[INVALID_STATEMENT_OR_CLAUSE] The statement or clause: GRANT is not valid`. Sin secretos
en el repositorio; comprobación de privacidad en cada fase. Límite: una sola identidad y sin
permisos efectivos (LIM-03); en Unity Catalog el mismo diseño se aplicaría con `GRANT` sobre
grupos.

**Automatización.** Ejecuciones observadas: completa (código 0, todas las comprobaciones OK), fallo
forzado (código 1, tareas siguientes omitidas), reintento (intento 1 fallido, intento 2 correcto) y
duplicado (código 2). Todo queda en `wn_ops` y en un log por ejecución (F07). La programación
periódica se documenta en `jobs/configuracion.md`, pero no se ejecutó de forma desatendida.

**Optimización** (observación con ~700 filas, no benchmark; F09):

| Escenario | Mediana (s) | Tareas |
|---|---|---|
| Por defecto (AQE y broadcast automáticos) | 3,425 | 157 |
| Sin AQE ni broadcast (contraste) | 6,268 | 955 |
| `shuffle.partitions = 6` | 2,816 | 157 |
| + `OPTIMIZE ZORDER BY (anio)` | 3,146 | 157 |

`VACUUM` solo en `DRY RUN` con 168 h de retención, para no perder historial recuperable.

**Reproducibilidad** (F10). Desde una copia limpia de lo que se entrega, con un proyecto Compose
aparte, lago vacío y metastore nuevo: smoke test de Delta correcto, recuentos de referencia
idénticos, 39 tests en verde, pipeline con la muestra (25/25 comprobaciones) y con los datos reales
desde cero (37/37), y los 8 notebooks ejecutados en orden sin errores.

**Consumo: dos cuadros de mando** (F12). `scripts/exportar_gold.py` exporta las 10 tablas de
`wn_gold` a CSV en una única sesión Spark; las filas coinciden con Spark en las 10 y un manifiesto
guarda el SHA-256 de cada fichero.

- *Streamlit + Plotly*: cinco pestañas (Resumen, Equipos, Campeones, Roles, Regiones) con filtros
  globales y una vista en tabla en cada una; verificado con Playwright sin excepciones ni errores
  de consola.
- *Power BI*: proyecto `.pbip` con el mismo modelo en estrella, 22 medidas DAX en una tabla
  `_Medidas` y seis páginas. Tras actualizar el modelo, las medidas devuelven 7 ediciones, 556
  partidas, 43 equipos y 156 campeones, y LCK 2020 un 65,7 % (49,2–79,2 %), igual que
  `mart_region_anio`.

Límite común: ambos leen una instantánea en CSV, no Delta en vivo.

# 9. Capturas de ejecuciones y resultados

![Master de Spark con 3 workers](assets/screenshots/f01-01-master-ui.png)

*Master de Spark durante el pipeline con datos reales desde el clon limpio: 3 workers vivos y la
aplicación en marcha. No acredita máquinas físicas distintas (son contenedores).*

![Executors en la Spark UI](assets/screenshots/f07-02-spark-ui-executors.png)

*Spark UI de la misma ejecución: 3 executors de 1 núcleo con 5882 tareas repartidas. No acredita
rendimiento.*

![Carga incremental en JupyterLab](assets/screenshots/f11-01-jupyterlab-carga-incremental.png)

*Notebook 05: tabla antes/después de la segunda carga e historial del MERGE. La segunda carga está
preparada a partir de los ficheros reales.*

![Dashboard Streamlit: pestaña Equipos](assets/screenshots/f12-02-dashboard-equipos.png)

*Dashboard Streamlit, pestaña Equipos (2026): winrate con intervalo de Wilson ordenado por el
límite inferior. Lee la exportación CSV de Gold, no Delta en vivo.*

Inventario completo, con lo que no acredita cada captura: `docs/assets/screenshots/INVENTARIO.md`.

# 10. Problemas encontrados y soluciones

| Incidencia | Síntoma | Solución | Estado |
|---|---|---|---|
| INC-01 | Ficheros Team Stats duplicados en la primera descarga | Nueva descarga; reglas R4 y R8 | Resuelta |
| INC-02 | Puerto 8080 ocupado por otro clúster | Parar ese clúster (`stop`, sin `-v`) | Resuelta |
| INC-03 | Delta 4.2.0 incompatible con Spark 4.1.4 (`NoClassDefFoundError`) | Delta 4.3.0 | Resuelta |
| INC-04 | `HiveAlterHandler: Failed to alter table` al reescribir tablas gold | `insertInto(overwrite=True)` si la tabla existe | Resuelta |
| INC-05 | `ParseException` a mitad del notebook de carga incremental | `RESTORE TABLE ... VERSION AS OF` y nueva ejecución | Resuelta |
| INC-06 | Power BI: medida y columna con el mismo nombre (`PFE_XL_MEASURE_COLUMN_ALREADY_EXIST`) | Medidas en la tabla `_Medidas` y renombradas | Resuelta |

Detalle literal en `docs/INCIDENCIAS.md`. Decisiones de diseño (D-01 a D-20) en
`docs/DECISIONES.md`.

# 11. Conclusiones

- La plataforma acredita el nivel 3 en los bloques A, C, D, E, F, G y H con evidencias ejecutadas;
  B queda parcialmente acreditado porque el entorno local no ofrece permisos efectivos.
- El modelo no pierde ni duplica datos entre capas, es idempotente y se reproduce desde cero en un
  entorno limpio; las reglas de calidad reaccionan a las entradas incorrectas tal como se diseñó.
- El intervalo de Wilson cambia la lectura de los rankings: ordenar por su límite inferior evita
  premiar muestras pequeñas, y los dos cuadros de mando lo llevan a quien consume los datos.
- Con este volumen, el optimizador de Spark (AQE y broadcast) aporta la mayor parte del rendimiento;
  los ajustes manuales dan mejoras pequeñas, que se reportan como observaciones.
- Siguiente paso: desplegar el mismo código en Azure Databricks con Unity Catalog, Lakeflow Jobs y
  Power BI conectado al SQL warehouse (`docs/EVIDENCIAS_ROADMAP.md`).
