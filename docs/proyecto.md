Estado: Acreditado — informe final; cada cifra procede de docs/evidencias/ (los límites se indican en cada apartado)

# 1. Portada

**Worlds Nexus Analytics**
Plataforma analítica de los Worlds de League of Legends (2020–2026) con PySpark y Delta Lake

Proyecto final — Práctica 17 (DP-750) · Autor: Emmanuel Grande Sierra (GitHub BigSierra365) ·
3 de diciembre de 2026 · Repositorio: https://github.com/BigSierra365/worlds-nexus-analytics

# 2. Objetivo

Construir una plataforma de datos de nivel 3 (bloques A–H del enunciado) que permita a analistas y
comentaristas comparar equipos, campeones, roles y regiones entre años, con cada afirmación del
proyecto respaldada por una evidencia ejecutada y guardada en el repositorio.

# 3. Caso de negocio y fuentes

- **Problema:** el Main Event de los Worlds cambia de formato cada año y los equipos juegan entre 4 y
  21 partidas. Comparar winrates brutos engaña: un 100 % con 1 partida no equivale a un 75 % con 16.
- **Solución:** marts por equipo, campeón, rol y región con winrate, intervalo de Wilson al 95 % y
  partidas siempre visibles.
- **Fuente:** 14 CSV agregados de Oracle's Elixir (Team Stats y Champion Stats, 2020–2026). 16
  equipos por año y entre 92 y 109 filas de campeones. Se publican sin modificar con atribución y
  SHA-256 (`DATA_NOTICE.md`); no se han encontrado términos de redistribución (LIM-05).
- **Muestra:** `data/sample/`, 14 CSV ficticios con el mismo formato (semilla 750) para tests y CI.

# 4. Arquitectura

![Arquitectura](arquitectura.png)

- Clúster Spark Standalone 4.1.4 en Docker: 1 master y 3 workers de 2 núcleos y 2 GB; cada aplicación
  usa 3 executors de 1 núcleo y 1 GB (F01). Delta Lake 4.3.0 y metastore Hive sobre Derby.
- Catálogo lógico `worlds_nexus` = bases de datos `wn_bronze`, `wn_silver`, `wn_gold` y `wn_ops`
  (la muestra usa `wn_muestra_*`). Bronze externa; el resto gestionado (F02).
- Justificación frente a Azure Databricks en `docs/DECISIONES_ENTORNO.md` y `docs/COMPARATIVA.md`
  (LIM-04): mismas APIs y coste 0 €; sin Unity Catalog, Lakeflow Jobs ni autoescalado.

# 5. Modelo de datos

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
`docs/evidencias/F06/carga_incremental.md`.

# 6. Bloques implementados

| Bloque | Qué se hizo | Estado | Evidencia |
|---|---|---|---|
| A | Cómputo justificado; catálogo por capas; bronze externa frente a gestionadas; vistas | Acreditado | `docs/fases/F01`, `F02` |
| B | Comentarios, propiedades de gobierno, vistas por rol, linaje, intento de GRANT | Parcial (LIM-03) | `docs/fases/F08` |
| C | Ingesta con SHA-256, tipado, año y región, joins, agregados, Wilson, conciliación | Acreditado | `docs/fases/F03`–`F05` |
| D | MERGE por clave, segunda carga, historial y time travel, modelo dimensional | Acreditado | `docs/fases/F05`, `F06` |
| E | Reglas R1–R8, cuarentena con motivo, métricas, pruebas de fallo | Acreditado | `docs/fases/F04`, `F06` |
| F | Orquestador de 5 tareas, reintentos, códigos de salida, registro y logs | Acreditado (programación documentada) | `docs/fases/F07` |
| G | Plan inicial, 4 escenarios medidos, OPTIMIZE, VACUUM seguro | Acreditado (mejora pequeña) | `docs/fases/F09` |
| H | Rama y PR por fase, configuración separada, 39 tests, CI | Parcial (F10 pendiente) | `tests/`, `.github/workflows/ci.yml` |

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

# 8. Calidad, seguridad, automatización y optimización

**Calidad.** R1 clave única · R2 tipos · R3 consistencia (W+L = GP, GP > 0, porcentajes 0–100) · R4
partidas equipos/2 = campeones/10 por año · R5 campeón en lista (opcional) · R6 rangos por año · R7
región · R8 duplicado o deriva de esquema (para la carga). Los datos reales no tienen rechazos; con
filas sucias construidas, R2, R3 y R7 van a cuarentena con su motivo, y un duplicado detiene la carga
con código 2 (F04, F06). Conciliación CSV ↔ bronze ↔ silver ↔ gold sin diferencias (F05).

**Seguridad y gobierno.** Comentarios de tabla y columna; propiedades `gobierno.*`; vista de caster
con 8 de 13 columnas y 32 de 112 filas; vista de analista con 338 de 708 filas; linaje por tarea;
`GRANT` rechazado por Spark OSS: `[INVALID_STATEMENT_OR_CLAUSE] The statement or clause: GRANT is
not valid` (es decir, Spark no tiene esa sentencia). Sin secretos; comprobación de privacidad en
cada PR. Límite: una sola identidad, sin permisos efectivos (LIM-03).

**Automatización.** `run_pipeline.py`: `ingesta_bronze → validar_silver → construir_gold →
publicar_marts → verificar`. Ejecuciones observadas: completa (código 0, 26/26 comprobaciones),
fallo forzado (código 1, tareas siguientes omitidas), reintento (intento 1 fallido, intento 2 ok),
duplicado (código 2). Todo queda en `wn_ops` y en un log por ejecución (F07).

**Optimización** (observación con ~700 filas, no benchmark; F09):

| Escenario | Mediana (s) | Tareas |
|---|---|---|
| Por defecto (AQE y broadcast automáticos) | 3,425 | 157 |
| Sin AQE ni broadcast (contraste) | 6,268 | 955 |
| `shuffle.partitions = 6` | 2,816 | 157 |
| + `OPTIMIZE ZORDER BY (anio)` | 3,146 | 157 |

VACUUM solo en `DRY RUN` con 168 h.

**Consumo: dashboard y Power BI** (F12). `scripts/exportar_gold.py` exporta las 10 tablas de
`wn_gold` a CSV en una sola sesión Spark, cerrada con `spark.stop()`. Las filas coinciden con Spark en
las 10 y hay un manifiesto con el SHA-256 de cada fichero. Sobre esos CSV, un dashboard Streamlit +
Plotly de 5 pestañas (Resumen, Equipos, Campeones, Roles, Regiones) muestra el winrate con su
intervalo de Wilson y una vista en tabla. Las 5 pestañas se verificaron con Playwright sin
excepciones ni errores de consola. La revisión visual detectó un defecto del propio dashboard: la
presencia de un campeón se apilaba por encima del 100 % al repetirse en cada rol. Se corrigió
agrupando por campeón. `powerbi/` contiene los mismos datos, consultas Power Query (cultura `en-US`),
medidas DAX (Wilson con z = 1,96) y un tema. Límite: ambos leen una instantánea en CSV, no Delta en
vivo, y el informe `.pbix` lo construye el autor (D-19).

# 9. Capturas

![Master de Spark con 3 workers](assets/screenshots/f01-01-master-ui.png)

*Master de Spark: 3 workers vivos de 2 núcleos y 2 GB. No acredita máquinas físicas distintas.*

![Executors en la Spark UI](assets/screenshots/f07-02-spark-ui-executors.png)

*Spark UI durante el pipeline: 3 executors con tareas repartidas. No acredita rendimiento.*

![Carga incremental en JupyterLab](assets/screenshots/f11-01-jupyterlab-carga-incremental.png)

*Notebook 05: tabla antes/después de la segunda carga e historial del MERGE. La segunda carga está
preparada a partir de los ficheros reales.*

![Winrate por región con Wilson](assets/figuras/f05_winrate_region.png)

*Winrate por región con intervalo de Wilson (2020–2025). No acredita diferencias significativas
cuando los intervalos se solapan.*

![Dashboard: pestaña Regiones](assets/screenshots/f12-05-dashboard-regiones.png)

*Dashboard Streamlit, pestaña Regiones: winrate por región y año, y de 2026 con Wilson. Lee la
exportación CSV de Gold, no Delta en vivo; solo se verificaron los filtros por defecto.*

Inventario completo con lo que no acredita cada captura: `docs/assets/screenshots/INVENTARIO.md`.

# 10. Problemas encontrados y soluciones

| Incidencia | Síntoma | Solución | Estado |
|---|---|---|---|
| INC-01 | Ficheros Team Stats duplicados en la primera descarga | Nueva descarga; reglas R4 y R8 | Resuelta |
| INC-02 | Puerto 8080 ocupado por otro clúster | Parar ese clúster (`stop`, sin `-v`) | Resuelta |
| INC-03 | Delta 4.2.0 incompatible con Spark 4.1.4 (`NoClassDefFoundError`) | Delta 4.3.0 | Resuelta |
| INC-04 | `HiveAlterHandler: Failed to alter table` al reescribir tablas gold | `insertInto(overwrite=True)` si la tabla existe | Resuelta |
| INC-05 | `ParseException` a mitad del notebook de carga incremental | `RESTORE TABLE ... VERSION AS OF` y nueva ejecución | Resuelta |

Detalle literal en `docs/INCIDENCIAS.md`. Decisiones (D-01 a D-19) en `docs/DECISIONES.md`.

# 11. Conclusiones

- La plataforma cumple el nivel 3 en los bloques A, C, D, E, F y G con evidencias ejecutadas; B y H
  quedan parcialmente acreditados por las limitaciones del entorno local (sin permisos efectivos) y
  porque la reproducción limpia (F10) no se ejecutó antes de la congelación del código.
- El modelo no pierde ni duplica datos entre capas y es idempotente; las reglas de calidad reaccionan
  a entradas incorrectas como se diseñó.
- El intervalo de Wilson cambia la lectura de los rankings: ordenar por su límite inferior evita
  premiar muestras pequeñas.
- Con este volumen, el optimizador de Spark (AQE y broadcast) aporta la mayor parte del rendimiento;
  los ajustes manuales dan mejoras pequeñas, que se reportan como observaciones.
- Siguiente paso natural: desplegar el mismo código en Azure Databricks con Unity Catalog y Lakeflow
  Jobs (`docs/EVIDENCIAS_ROADMAP.md`).
