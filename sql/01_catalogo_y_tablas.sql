-- =============================================================================
-- 01_catalogo_y_tablas.sql — Catálogo lógico worlds_nexus (bases de datos con prefijo)
-- Variables: ${prefijo} (wn_ para datos reales, wn_muestra_ para la muestra) y
--            ${ruta_bronze} (/opt/datos/bronze). Idempotente (IF NOT EXISTS).
-- Ejecución: spark-sql --hivevar prefijo=wn_ --hivevar ruta_bronze=/opt/datos/bronze -f ...
--            o worlds_nexus.ops.asegurar_catalogo() desde el pipeline.
-- =============================================================================

-- Bases de datos: una por capa (equivalen a los esquemas de Unity Catalog)
CREATE DATABASE IF NOT EXISTS ${prefijo}bronze COMMENT 'Capa bronze: copia fiel de los CSV de Oracle''s Elixir (texto + metadatos)';
CREATE DATABASE IF NOT EXISTS ${prefijo}silver COMMENT 'Capa silver: datos tipados y validados, cuarentena y métricas de calidad';
CREATE DATABASE IF NOT EXISTS ${prefijo}gold COMMENT 'Capa gold: modelo dimensional y marts analíticos';
CREATE DATABASE IF NOT EXISTS ${prefijo}ops COMMENT 'Operación: ejecuciones, tareas y linaje del pipeline';

-- Bronze: tablas EXTERNAS (LOCATION explícita). Sobreviven a DROP TABLE y a la pérdida del
-- metastore Derby: se pueden volver a registrar desde su ruta (decisión D-06).
CREATE TABLE IF NOT EXISTS ${prefijo}bronze.teams_raw (
  team STRING,
  gp STRING,
  w STRING,
  l STRING,
  agt STRING,
  k STRING,
  d STRING,
  kd STRING,
  ckpm STRING,
  gpr STRING,
  gspd STRING,
  egr STRING,
  mlr STRING,
  gd15 STRING,
  fb_pct STRING,
  ft_pct STRING,
  f3t_pct STRING,
  ppg STRING,
  hld_pct STRING,
  grb_pct STRING,
  fd_pct STRING,
  drg_pct STRING,
  eld_pct STRING,
  fbn_pct STRING,
  bn_pct STRING,
  lne_pct STRING,
  jng_pct STRING,
  wpm STRING,
  cwpm STRING,
  wcpm STRING,
  _dataset STRING COMMENT 'real o sample',
  _fichero_origen STRING COMMENT 'Nombre del CSV de origen',
  _hash_fichero STRING COMMENT 'SHA-256 del fichero de origen',
  _fecha_ingesta TIMESTAMP COMMENT 'Momento de la ingesta',
  _id_ejecucion STRING COMMENT 'Identificador de la ejecución del pipeline'
) USING DELTA
COMMENT 'Team Stats de Oracle''s Elixir tal cual (todo texto) con columnas técnicas'
LOCATION '${ruta_bronze}/${prefijo}bronze/teams_raw';

CREATE TABLE IF NOT EXISTS ${prefijo}bronze.champions_raw (
  champion STRING,
  pos STRING,
  gp STRING,
  p_pct STRING,
  b_pct STRING,
  pb_pct STRING,
  w_pct STRING,
  ctr_pct STRING,
  k STRING,
  d STRING,
  a STRING,
  kda STRING,
  kp STRING,
  dth_pct STRING,
  fb_pct STRING,
  gd10 STRING,
  xpd10 STRING,
  csd10 STRING,
  cspm STRING,
  cs_pct_p15 STRING,
  dpm STRING,
  dmg_pct STRING,
  gold_pct STRING,
  wpm STRING,
  wcpm STRING,
  _dataset STRING COMMENT 'real o sample',
  _fichero_origen STRING COMMENT 'Nombre del CSV de origen',
  _hash_fichero STRING COMMENT 'SHA-256 del fichero de origen',
  _fecha_ingesta TIMESTAMP COMMENT 'Momento de la ingesta',
  _id_ejecucion STRING COMMENT 'Identificador de la ejecución del pipeline'
) USING DELTA
COMMENT 'Champion Stats de Oracle''s Elixir tal cual (todo texto) con columnas técnicas'
LOCATION '${ruta_bronze}/${prefijo}bronze/champions_raw';

-- Silver: cuarentena y métricas de calidad (GESTIONADAS)
CREATE TABLE IF NOT EXISTS ${prefijo}silver.cuarentena (
  id_ejecucion STRING COMMENT 'Ejecución que rechazó el registro',
  entidad STRING COMMENT 'equipo_anio o campeon_anio',
  regla STRING COMMENT 'R1..R7',
  motivo STRING COMMENT 'Motivo del rechazo en español',
  clave STRING COMMENT 'Clave de negocio como texto (anio|equipo o anio|campeon|posicion)',
  registro STRING COMMENT 'Fila original de bronze en JSON',
  _fichero_origen STRING,
  _hash_fichero STRING,
  fecha TIMESTAMP
) USING DELTA
COMMENT 'Registros rechazados por las reglas de calidad R1-R7';

CREATE TABLE IF NOT EXISTS ${prefijo}silver.calidad_metricas (
  id_ejecucion STRING,
  entidad STRING,
  regla STRING,
  revisados BIGINT,
  validos BIGINT,
  rechazados BIGINT,
  umbral STRING,
  resultado STRING COMMENT 'ok, con_rechazos o parada',
  fecha TIMESTAMP
) USING DELTA
COMMENT 'Métricas de calidad por ejecución, entidad y regla';

-- Ops: registro de ejecuciones, tareas y linaje (GESTIONADAS)
CREATE TABLE IF NOT EXISTS ${prefijo}ops.pipeline_ejecuciones (
  id_ejecucion STRING,
  inicio TIMESTAMP,
  fin TIMESTAMP,
  duracion_s DOUBLE,
  estado STRING COMMENT 'en_curso, ok, fallida o parada',
  dataset STRING,
  anios STRING,
  parametros STRING COMMENT 'Parámetros de la ejecución en JSON',
  codigo_salida INT,
  mensaje_error STRING
) USING DELTA
COMMENT 'Una fila por ejecución del pipeline';

CREATE TABLE IF NOT EXISTS ${prefijo}ops.pipeline_tareas (
  id_ejecucion STRING,
  tarea STRING,
  orden INT,
  intento INT,
  inicio TIMESTAMP,
  fin TIMESTAMP,
  duracion_s DOUBLE,
  estado STRING COMMENT 'ok, fallida u omitida',
  filas_leidas BIGINT,
  filas_escritas BIGINT,
  mensaje_error STRING
) USING DELTA
COMMENT 'Una fila por intento de cada tarea';

CREATE TABLE IF NOT EXISTS ${prefijo}ops.linaje (
  id_ejecucion STRING,
  tarea STRING,
  origen STRING,
  destino STRING,
  operacion STRING COMMENT 'append, merge u overwrite',
  filas BIGINT,
  fecha TIMESTAMP
) USING DELTA
COMMENT 'Linaje origen -> destino por tarea y ejecución';

-- Vista de operación: última ejecución registrada
CREATE OR REPLACE VIEW ${prefijo}ops.vw_ultima_ejecucion
COMMENT 'Última ejecución del pipeline'
AS SELECT * FROM ${prefijo}ops.pipeline_ejecuciones ORDER BY inicio DESC LIMIT 1;
