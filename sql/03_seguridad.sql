-- =============================================================================
-- 03_seguridad.sql — Gobierno y seguridad (bloque B)
-- Variable: ${prefijo} (wn_). Spark OSS sin Unity Catalog no aplica permisos (LIM-03): se
-- demuestran metadatos (comentarios, propiedades), vistas restringidas por rol y linaje.
-- =============================================================================

-- (1) Comentarios de tabla y de columna
COMMENT ON TABLE ${prefijo}gold.mart_equipo_anio IS 'Mart de equipos por año: winrate con intervalo de Wilson al 95 % y partidas jugadas';
COMMENT ON TABLE ${prefijo}gold.mart_campeon_anio IS 'Mart de campeones por rol y año: winrate estimado (W% redondeado en origen) con Wilson';
COMMENT ON TABLE ${prefijo}gold.mart_rol_anio IS 'Mart por rol y año: diversidad, concentración y campeón más jugado con Wilson';
COMMENT ON TABLE ${prefijo}gold.mart_region_anio IS 'Mart por región (liga de origen) y año: winrate con Wilson y mejor equipo';
COMMENT ON TABLE ${prefijo}silver.equipo_anio IS 'Estadísticas de equipo por año, tipadas y validadas (R1-R7); incluye columnas técnicas';
ALTER TABLE ${prefijo}gold.mart_equipo_anio ALTER COLUMN winrate COMMENT 'victorias / partidas';
ALTER TABLE ${prefijo}gold.mart_equipo_anio ALTER COLUMN wilson_inf COMMENT 'Límite inferior del intervalo de Wilson al 95 %';
ALTER TABLE ${prefijo}gold.mart_equipo_anio ALTER COLUMN wilson_sup COMMENT 'Límite superior del intervalo de Wilson al 95 %';
ALTER TABLE ${prefijo}gold.mart_equipo_anio ALTER COLUMN region COMMENT 'Liga de origen del equipo (config/equipos_region.csv)';
ALTER TABLE ${prefijo}silver.equipo_anio ALTER COLUMN _hash_fichero COMMENT 'SHA-256 del CSV de origen (dato técnico, no para analistas)';

-- (2) Propiedades de gobierno: propietario, clasificación y capa
ALTER TABLE ${prefijo}gold.mart_equipo_anio SET TBLPROPERTIES ('gobierno.propietario' = 'equipo_analitica_worlds_nexus', 'gobierno.clasificacion' = 'publica', 'gobierno.capa' = 'gold', 'gobierno.datos_personales' = 'no');
ALTER TABLE ${prefijo}gold.mart_campeon_anio SET TBLPROPERTIES ('gobierno.propietario' = 'equipo_analitica_worlds_nexus', 'gobierno.clasificacion' = 'publica', 'gobierno.capa' = 'gold', 'gobierno.datos_personales' = 'no');
ALTER TABLE ${prefijo}silver.equipo_anio SET TBLPROPERTIES ('gobierno.propietario' = 'equipo_ingenieria_datos', 'gobierno.clasificacion' = 'interna', 'gobierno.capa' = 'silver', 'gobierno.datos_personales' = 'no');
ALTER TABLE ${prefijo}silver.cuarentena SET TBLPROPERTIES ('gobierno.propietario' = 'equipo_ingenieria_datos', 'gobierno.clasificacion' = 'restringida', 'gobierno.capa' = 'silver', 'gobierno.datos_personales' = 'no');

-- (3) Vistas restringidas por rol
-- Caster: solo columnas de lectura en antena (sin columnas técnicas ni métricas internas) y solo
-- los dos últimos años disponibles (restricción de filas).
CREATE OR REPLACE VIEW ${prefijo}gold.vw_caster_equipo_anio
COMMENT 'Rol caster: columnas de presentación y últimos 2 años'
AS SELECT anio, equipo, region, partidas, victorias, winrate, wilson_inf, wilson_sup
   FROM ${prefijo}gold.mart_equipo_anio
   WHERE anio >= (SELECT max(anio) - 1 FROM ${prefijo}gold.mart_equipo_anio);

-- Analista: campeones con muestra suficiente (>= 5 partidas), sin filas solo baneadas.
CREATE OR REPLACE VIEW ${prefijo}gold.vw_analista_campeon_anio
COMMENT 'Rol analista: campeones con al menos 5 partidas'
AS SELECT anio, campeon, rol, partidas, winrate, wilson_inf, wilson_sup, pct_presencia, kda
   FROM ${prefijo}gold.mart_campeon_anio
   WHERE partidas >= 5 AND rol <> 'ninguna';

-- Ingeniería: acceso a silver, pero ocultando la ruta y el hash del fichero de origen.
CREATE OR REPLACE VIEW ${prefijo}silver.vw_ingenieria_equipo_anio
COMMENT 'Rol ingeniería: silver sin columnas de procedencia de fichero'
AS SELECT * EXCEPT (_fichero_origen, _hash_fichero) FROM ${prefijo}silver.equipo_anio;
