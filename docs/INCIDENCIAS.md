Estado: Acreditado — INC-01 a INC-06 resueltas (INC-01 a INC-03 sin salida literal guardada); LIM-01 a LIM-05 vigentes

# Incidencias y limitaciones

Formato según la guía de estilo: síntoma literal, causa (confirmada o hipótesis), solución,
verificación y estado. **Comunicado** = ocurrió antes de que se
guardaran salidas literales y se describe a partir del registro del autor; **Observado** = hay
salida literal guardada en el repositorio.

## INC-01 — Ficheros Team Stats duplicados en la primera descarga

- Fase / fecha: preparación de datos, antes de F00 (Comunicado).
- Síntoma: el cruce de partidas por año (equipos frente a campeones) no cuadraba; por md5,
  `teams_2022` = `teams_2023` y `teams_2024` = `teams_2025`.
- Causa: confirmada (Comunicado) — se descargó dos veces la misma tabla con nombres distintos.
- Solución aplicada: nueva descarga de los ficheros afectados.
- Verificación (Observado, F00): los 14 SHA-256 son distintos y la identidad
  partidas(equipos) = partidas(campeones) cuadra en los 7 años
  (`docs/evidencias/F00/conteos_referencia.md`).
- Estado: Resuelta. Es el origen de las reglas R4 (cruce de partidas) y R8 (hash duplicado).
- Evidencia: `docs/evidencias/F00/conteos_referencia.md`, `docs/expected_counts.json`.

## INC-02 — `docker compose up` falló por el puerto 8080 ocupado

- Fase / fecha: preparación del clúster, antes de F00 (Comunicado).
- Síntoma: el puerto 8080 estaba ocupado por el clúster de la Clase 25.
- Causa: confirmada (Comunicado) — otro clúster Spark en marcha.
- Solución aplicada: se paró ese clúster con `docker compose stop` (sin `-v`).
- Verificación (Observado, F00): `docker compose ps` muestra los 5 contenedores `nexus-*` en
  marcha (`docs/evidencias/F00/compose_ps.md`).
- Estado: Resuelta.

## INC-03 — Delta 4.2.0 incompatible con Spark 4.1.4

- Fase / fecha: preparación de la imagen, antes de F00 (Comunicado).
- Síntoma (literal, Comunicado):
  `NoClassDefFoundError: org/apache/spark/sql/catalyst/plans/logical/IgnoreCachedData`.
- Causa: confirmada (Comunicado) — Delta 4.2.0 compilado contra otra versión de Spark.
- Solución aplicada: Delta Lake 4.3.0 en la imagen.
- Verificación: smoke test `SMOKE TEST DELTA: OK` (Comunicado; se repite y registra en F01).
- Estado: Resuelta.

## LIM-01 — Datos agregados

- Descripción: las tablas de Oracle's Elixir son agregados por equipo-año y campeón-posición-año.
- Impacto: no hay cruce equipo × campeón ni bans por equipo.
- Mitigación: los marts se limitan a los análisis que permiten los agregados.
- Mejora futura: usar los datos partida a partida de Oracle's Elixir.

## LIM-02 — Sin datos por jugador

- Descripción: decisión de alcance.
- Impacto: no hay análisis de jugadores.
- Mitigación: ninguna necesaria para los requisitos.
- Mejora futura: tabla de jugadores desde los datos partida a partida.

## LIM-03 — Sin GRANT/REVOKE en Spark OSS

- Descripción: sin Unity Catalog, Spark OSS con metastore Hive no aplica permisos.
- Impacto: la seguridad se demuestra con vistas restringidas y metadatos, con una sola identidad.
- Mitigación: vistas por rol, comentarios, propiedades de tabla y linaje (F08). Intento real de
  `GRANT SELECT ON TABLE wn_gold.vw_caster_equipo_anio TO caster` (Observado, F08):
  `ParseException: [INVALID_STATEMENT_OR_CLAUSE] The statement or clause: GRANT is not valid.
  SQLSTATE: 42601` (`docs/evidencias/F08/seguridad_gobierno.md`).
- Mejora futura: Unity Catalog OSS o Databricks.

## LIM-04 — Spark local en Docker en lugar de Azure Databricks

- Descripción: el enunciado prevé Azure Databricks; se usa un clúster Spark Standalone local.
- Impacto: equivalencias en lugar de servicios gestionados (Unity Catalog, Lakeflow Jobs, SQL
  warehouse).
- Mitigación: `docs/DECISIONES_ENTORNO.md` y `docs/COMPARATIVA.md`.
- Mejora futura: desplegar el mismo código en Databricks.

## LIM-05 — Datos de origen publicados sin licencia explícita de redistribución

- Descripción: los CSV de `raw/` se publican en el repositorio (D-01) sin que Oracle's Elixir
  haya publicado términos de redistribución que se hayan podido encontrar.
- Impacto: posible retirada si el titular lo pide.
- Mitigación: atribución y SHA-256 en `DATA_NOTICE.md`; ficheros sin modificar; trabajo académico.
- Mejora futura: confirmar los términos con el titular.

## INC-04 — Errores `HiveAlterHandler` al reescribir dimensiones y marts

- Fase / fecha: F07, 2026-12-03 (Observado).
- Síntoma (literal, recortado):
  `ERROR HiveAlterHandler: Failed to alter table wn_muestra_gold.dim_anio` /
  `ERROR RetryingHMSHandler: InvalidOperationException(message:The following columns have types incompatible with the existing columns in their r[...]`
- Causa: hipótesis — `saveAsTable(mode="overwrite", overwriteSchema=true)` sobre una tabla Delta ya
  registrada hace que Spark intente alterar su esquema en el metastore Hive, que lo rechaza. Delta
  escribía bien los datos: la verificación posterior dio 26 OK y 0 KO.
- Solución aplicada: si la tabla ya existe con las mismas columnas, `insertInto(overwrite=True)`
  (sustituye solo los datos); si no, se crea (`src/worlds_nexus/gold.py`, `_escribir`).
- Verificación: ejecución completa posterior sin ninguna línea `ERROR` y con 26 OK
  (`docs/evidencias/F07/run_tras_inc04.md`).
- Estado: Resuelta.
- Evidencia: `docs/evidencias/F07/run_reintento.md` (síntoma) y `run_tras_inc04.md` (verificación).

## INC-05 — El notebook de la carga incremental falló después de aplicar las cargas

- Fase / fecha: F06, 2026-12-03 (Observado).
- Síntoma (literal, recortado): `ParseException` en
  `spark.sql("SELECT version, operation, ... FROM (DESCRIBE HISTORY wn_silver.equipo_anio)")`.
- Causa: confirmada — Spark SQL no admite `DESCRIBE HISTORY` como subconsulta. Para entonces el
  notebook ya había ejecutado las cargas 2a y 2b, así que repetirlo no partiría del estado inicial.
- Solución aplicada: `RESTORE TABLE ... TO VERSION AS OF` de bronze (v1), silver (v0) y hechos de
  gold (v0) a su estado tras la carga inicial; las consultas de historial pasan a
  `spark.sql("DESCRIBE HISTORY t").selectExpr(...)`; nueva ejecución completa del notebook.
- Verificación: tras el RESTORE, 96/600 filas en cada capa (`docs/evidencias/F06/restore_inc05.md`);
  segunda ejecución del notebook sin errores (`docs/evidencias/F06/carga_incremental.md`). El
  historial Delta muestra la versión `RESTORE` entre las dos cargas.
- Estado: Resuelta.

## INC-06 — Power BI: medidas con el mismo nombre que columnas

- Fase / fecha: F12, 2026-12-03 (Observado).
- Síntoma (literal): al abrir el proyecto `.pbip`, Power BI Desktop mostró
  `PFE_XL_MEASURE_COLUMN_ALREADY_EXIST` para la medida `Partidas` de `fact_equipo_anio`.
- Causa: confirmada — Power BI no distingue mayúsculas y minúsculas en los nombres; la medida
  `Partidas` coincidía con la columna `partidas` de la misma tabla.
- Solución aplicada: las 22 medidas pasan a una tabla propia y vacía, `_Medidas`, con nombres
  descriptivos (`Total partidas`, `Winrate (%)`, `IC Wilson inf.`…); se actualizan todas las
  referencias en DAX y en los objetos visuales.
- Verificación: `powerbi/comprobar_colisiones.py` informa de 0 colisiones y 0 referencias rotas
  (`docs/evidencias/FDASH/powerbi_colisiones.md`); el proyecto abre en Power BI Desktop y, tras
  actualizar, las medidas devuelven los valores de control (`docs/evidencias/FDASH/powerbi_refresco.md`).
- Estado: Resuelta.
