Estado: Acreditado — salidas del notebook ejecutado por el agente con nbconvert (Observado)

# F08 — Seguridad y gobierno (salidas del notebook)

Comentarios de tabla y columna, propiedades de gobierno, vistas restringidas frente a la tabla base, linaje y el error literal del GRANT. Esto demuestra metadatos de gobierno y restricción de columnas y filas mediante vistas; no demuestra control de acceso efectivo (LIM-03).

Notebook: `notebooks/06_seguridad_gobierno.ipynb` (ejecutado con `jupyter nbconvert --to notebook --execute --inplace` dentro de `nexus-jupyter`). Se omiten los avisos de stderr de la JVM.

```text
Sentencias ejecutadas: 17
Usuario actual de Spark: spark

+----------+-----------------------------------------------------------------------------------+-----------------------------------------------------+
|col_name  |data_type                                                                          |comment                                              |
+----------+-----------------------------------------------------------------------------------+-----------------------------------------------------+
|region    |string                                                                             |Liga de origen del equipo (config/equipos_region.csv)|
|winrate   |double                                                                             |victorias / partidas                                 |
|wilson_inf|double                                                                             |Límite inferior del intervalo de Wilson al 95 %      |
|wilson_sup|double                                                                             |Límite superior del intervalo de Wilson al 95 %      |
|Type      |MANAGED                                                                            |                                                     |
|Comment   |Mart de equipos por año: winrate con intervalo de Wilson al 95 % y partidas jugadas|                                                     |
+----------+-----------------------------------------------------------------------------------+-----------------------------------------------------+


wn_gold.mart_equipo_anio

+-------------------------+-----------------------------+
|key                      |value                        |
+-------------------------+-----------------------------+
|gobierno.capa            |gold                         |
|gobierno.clasificacion   |publica                      |
|gobierno.datos_personales|no                           |
|gobierno.propietario     |equipo_analitica_worlds_nexus|
+-------------------------+-----------------------------+

wn_silver.equipo_anio

+-------------------------+-----------------------+
|key                      |value                  |
+-------------------------+-----------------------+
|gobierno.capa            |silver                 |
|gobierno.clasificacion   |interna                |
|gobierno.datos_personales|no                     |
|gobierno.propietario     |equipo_ingenieria_datos|
+-------------------------+-----------------------+

wn_silver.cuarentena

+-------------------------+-----------------------+
|key                      |value                  |
+-------------------------+-----------------------+
|gobierno.capa            |silver                 |
|gobierno.clasificacion   |restringida            |
|gobierno.datos_personales|no                     |
|gobierno.propietario     |equipo_ingenieria_datos|
+-------------------------+-----------------------+


Columnas de la tabla base: ['anio', 'equipo', 'region', 'partidas', 'victorias', 'winrate', 'wilson_inf', 'wilson_sup', 'kills_por_partida', 'muertes_por_partida', 'dif_oro_15', 'duracion_media_min', 'ranking_winrate_anio']
Columnas de la vista caster: ['anio', 'equipo', 'region', 'partidas', 'victorias', 'winrate', 'wilson_inf', 'wilson_sup']
Ocultas al caster: ['dif_oro_15', 'duracion_media_min', 'kills_por_partida', 'muertes_por_partida', 'ranking_winrate_anio']

Filas base: 112 | filas vista caster: 32

+----+-----+
|anio|count|
+----+-----+
|2025|   16|
|2026|   16|
+----+-----+


Campeones base: 708 | vista analista (>= 5 partidas, sin solo baneados): 338 | mínimo de partidas en la vista: 5

Columnas técnicas visibles para ingeniería: ['_dataset', '_fecha_ingesta', '_id_ejecucion', '_hash_registro']

+--------------+-------------------------+-------------------------+---------+-----+
|tarea         |origen                   |destino                  |operacion|filas|
+--------------+-------------------------+-------------------------+---------+-----+
|construir_gold|wn_silver.equipo_anio    |wn_gold.dim_anio         |overwrite|NULL |
|construir_gold|wn_silver.campeon_anio   |wn_gold.dim_campeon      |overwrite|NULL |
|construir_gold|wn_silver.equipo_anio    |wn_gold.dim_equipo       |overwrite|NULL |
|construir_gold|wn_silver.campeon_anio   |wn_gold.fact_campeon_anio|merge    |NULL |
|construir_gold|wn_silver.equipo_anio    |wn_gold.fact_equipo_anio |merge    |NULL |
|publicar_marts|wn_gold.fact_campeon_anio|wn_gold.mart_campeon_anio|overwrite|708  |
|publicar_marts|wn_gold.fact_equipo_anio |wn_gold.mart_equipo_anio |overwrite|112  |
|publicar_marts|wn_gold.fact_equipo_anio |wn_gold.mart_region_anio |overwrite|43   |
|publicar_marts|wn_gold.fact_campeon_anio|wn_gold.mart_rol_anio    |overwrite|35   |
|validar_silver|wn_bronze.champions_raw  |wn_silver.campeon_anio   |merge    |708  |
|validar_silver|wn_bronze.*_raw          |wn_silver.cuarentena     |merge    |3    |
|validar_silver|wn_bronze.teams_raw      |wn_silver.equipo_anio    |merge    |112  |
+--------------+-------------------------+-------------------------+---------+-----+


GRANT rechazado: ParseException

[INVALID_STATEMENT_OR_CLAUSE] The statement or clause: GRANT is not valid. SQLSTATE: 42601
== SQL (line 1, position 1) ==
GRANT SELECT ON TABLE wn_gold.vw_caster_equipo_anio TO `caster`
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^


Sesión cerrada

```
