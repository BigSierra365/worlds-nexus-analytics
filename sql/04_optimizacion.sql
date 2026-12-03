-- =============================================================================
-- 04_optimizacion.sql — Optimización (bloque G). Variable: ${prefijo} (wn_)
-- =============================================================================

-- [Q] Consulta representativa: partidas, campeones y KDA ponderado por año y rol
SELECT f.anio, r.nombre_rol, count(DISTINCT c.campeon) AS campeones, sum(f.partidas) AS partidas,
       round(sum(f.kda * f.partidas) / sum(f.partidas), 2) AS kda_ponderado
FROM ${prefijo}gold.fact_campeon_anio f
JOIN ${prefijo}gold.dim_campeon c ON c.sk_campeon = f.sk_campeon
JOIN ${prefijo}gold.dim_rol r ON r.rol = f.rol
WHERE f.rol <> 'ninguna'
GROUP BY f.anio, r.nombre_rol;

-- [D] Tamaño y número de ficheros
DESCRIBE DETAIL ${prefijo}gold.fact_campeon_anio;

-- [O] Compactación y ordenación por año (Z-ORDER)
OPTIMIZE ${prefijo}gold.fact_campeon_anio ZORDER BY (anio);

-- [V] VACUUM solo en modo DRY RUN y con la retención mínima segura (168 h): lista, no borra
VACUUM ${prefijo}gold.fact_campeon_anio RETAIN 168 HOURS DRY RUN;
