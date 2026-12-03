-- =============================================================================
-- 02_consultas.sql — Conciliación origen-resultado y consultas de análisis
-- Variables: ${prefijo} (wn_ o wn_muestra_), ${dataset} (real o sample), ${umbral} (partidas
-- mínimas para rankings). Cada consulta empieza con un comentario de título "-- [C..]" o "-- [A..]".
-- =============================================================================

-- [C1] Bronze vigente frente a silver + cuarentena, por entidad y año (última validación)
WITH ultima AS (
  SELECT max(id_ejecucion) AS id FROM ${prefijo}silver.calidad_metricas WHERE regla = 'R1'
),
bt AS (
  SELECT 'equipo_anio' AS entidad, regexp_extract(_fichero_origen, '_(\\d{4})_', 1) AS anio,
         _fecha_ingesta, max(_fecha_ingesta) OVER (PARTITION BY _fichero_origen) AS ultima_fecha
  FROM ${prefijo}bronze.teams_raw WHERE _dataset = '${dataset}'
  UNION ALL
  SELECT 'campeon_anio', regexp_extract(_fichero_origen, '_(\\d{4})_', 1),
         _fecha_ingesta, max(_fecha_ingesta) OVER (PARTITION BY _fichero_origen)
  FROM ${prefijo}bronze.champions_raw WHERE _dataset = '${dataset}'
),
b AS (SELECT entidad, CAST(anio AS INT) AS anio, count(*) AS bronze
      FROM bt WHERE _fecha_ingesta = ultima_fecha GROUP BY entidad, anio),
s AS (SELECT 'equipo_anio' AS entidad, anio, count(*) AS silver
      FROM ${prefijo}silver.equipo_anio GROUP BY anio
      UNION ALL
      SELECT 'campeon_anio', anio, count(*) FROM ${prefijo}silver.campeon_anio GROUP BY anio),
q AS (SELECT entidad, CAST(split(clave, '\\|')[0] AS INT) AS anio,
             count(DISTINCT clave) AS cuarentena
      FROM ${prefijo}silver.cuarentena, ultima WHERE id_ejecucion = ultima.id
      GROUP BY entidad, split(clave, '\\|')[0])
SELECT b.entidad, b.anio, b.bronze, coalesce(s.silver, 0) AS silver,
       coalesce(q.cuarentena, 0) AS cuarentena,
       CASE WHEN b.bronze = coalesce(s.silver, 0) + coalesce(q.cuarentena, 0)
            THEN 'OK' ELSE 'KO' END AS resultado
FROM b LEFT JOIN s ON s.entidad = b.entidad AND s.anio = b.anio
       LEFT JOIN q ON q.entidad = b.entidad AND q.anio = b.anio
ORDER BY b.entidad, b.anio;

-- [C2] Partidas por año: dim_anio frente a hechos de equipos (GP/2) y de campeones (GP/10)
SELECT a.anio, a.num_partidas,
       e.gp / 2 AS partidas_desde_equipos, c.gp / 10 AS partidas_desde_campeones,
       CASE WHEN a.num_partidas = e.gp / 2 AND a.num_partidas = c.gp / 10
            THEN 'OK' ELSE 'KO' END AS resultado
FROM ${prefijo}gold.dim_anio a
JOIN (SELECT anio, sum(partidas) AS gp FROM ${prefijo}gold.fact_equipo_anio GROUP BY anio) e
  ON e.anio = a.anio
JOIN (SELECT anio, sum(partidas) AS gp FROM ${prefijo}gold.fact_campeon_anio GROUP BY anio) c
  ON c.anio = a.anio
ORDER BY a.anio;

-- [C3] Filas y sumas: silver frente a hechos y marts
SELECT 'equipos: filas silver = hechos = mart' AS comprobacion,
       (SELECT count(*) FROM ${prefijo}silver.equipo_anio) AS silver,
       (SELECT count(*) FROM ${prefijo}gold.fact_equipo_anio) AS gold,
       (SELECT count(*) FROM ${prefijo}gold.mart_equipo_anio) AS mart
UNION ALL
SELECT 'campeones: filas silver = hechos = mart',
       (SELECT count(*) FROM ${prefijo}silver.campeon_anio),
       (SELECT count(*) FROM ${prefijo}gold.fact_campeon_anio),
       (SELECT count(*) FROM ${prefijo}gold.mart_campeon_anio)
UNION ALL
SELECT 'equipos: suma de kills silver = hechos = mart (kills/partida × partidas, redondeado)',
       (SELECT sum(kills) FROM ${prefijo}silver.equipo_anio),
       (SELECT sum(kills) FROM ${prefijo}gold.fact_equipo_anio),
       (SELECT CAST(round(sum(kills_por_partida * partidas)) AS BIGINT)
        FROM ${prefijo}gold.mart_equipo_anio)
UNION ALL
SELECT 'campeones: suma de partidas silver = hechos = mart',
       (SELECT sum(partidas) FROM ${prefijo}silver.campeon_anio),
       (SELECT sum(partidas) FROM ${prefijo}gold.fact_campeon_anio),
       (SELECT sum(partidas) FROM ${prefijo}gold.mart_campeon_anio);

-- [A1] Mejores equipos por año según el límite inferior de Wilson (con partidas suficientes)
SELECT anio, equipo, region, partidas, victorias, winrate, wilson_inf, wilson_sup
FROM (SELECT *, row_number() OVER (PARTITION BY anio ORDER BY wilson_inf DESC, equipo) AS p
      FROM ${prefijo}gold.mart_equipo_anio WHERE partidas >= ${umbral})
WHERE p <= 3
ORDER BY anio, p;

-- [A2] Campeones con mayor presencia en el último año disponible (winrate con GP visible)
SELECT anio, campeon, rol, partidas, pct_presencia, pct_ban, winrate, wilson_inf, wilson_sup
FROM ${prefijo}gold.mart_campeon_anio
WHERE anio = (SELECT max(anio) FROM ${prefijo}gold.mart_campeon_anio)
ORDER BY pct_presencia DESC, partidas DESC
LIMIT 10;

-- [A3] Diversidad y concentración por rol en el último año disponible
SELECT anio, rol, partidas_rol, campeones_distintos, concentracion_top3, kda_ponderado,
       campeon_mas_jugado, partidas_campeon_mas_jugado, winrate_campeon_mas_jugado,
       wilson_inf, wilson_sup
FROM ${prefijo}gold.mart_rol_anio
WHERE anio = (SELECT max(anio) FROM ${prefijo}gold.mart_rol_anio)
ORDER BY rol;

-- [A4] Rendimiento por región y año (winrate con intervalo y partidas)
SELECT anio, region, equipos, partidas, victorias, winrate, wilson_inf, wilson_sup, mejor_equipo
FROM ${prefijo}gold.mart_region_anio
WHERE region IN ('LCK', 'LPL', 'LEC', 'LCS')
ORDER BY region, anio;
