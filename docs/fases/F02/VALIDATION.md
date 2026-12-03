# F02 — Validación: catálogo, tablas y vistas

Estado: Acreditado — catálogo creado con spark-sql y con el pipeline; tipos externo/gestionado comprobados

## Alcance

Bloque A: catálogo, esquemas, tablas y vistas con convenciones; gestionadas frente a externas (**A.2**);
qué se creó, cómo se accede y por qué (**A.3**).

## Entorno

2026-12-03; clúster `worlds-nexus` (5 contenedores); Spark 4.1.4, Delta 4.3.0; metastore Hive
sobre Derby. Pre-flight: 0 aplicaciones activas en :8080.

## Comandos ejecutados

```bash
docker exec -w /opt/proyecto nexus-jupyter /opt/spark/bin/spark-sql --hivevar prefijo=wn_ --hivevar ruta_bronze=/opt/datos/bronze -f sql/01_catalogo_y_tablas.sql
docker exec nexus-jupyter /opt/spark/bin/spark-sql -e "SHOW DATABASES LIKE 'wn_*'; SHOW TABLES IN wn_bronze; ..."
docker exec nexus-jupyter /opt/spark/bin/spark-sql -e "DESCRIBE TABLE EXTENDED wn_bronze.teams_raw"
docker exec nexus-jupyter /opt/spark/bin/spark-sql -e "DESCRIBE TABLE EXTENDED wn_ops.pipeline_ejecuciones; DESCRIBE TABLE EXTENDED wn_ops.vw_ultima_ejecucion"
docker exec ... python3 -c "ops.asegurar_catalogo(spark, cfg, 'sample'); ops.asegurar_catalogo(spark, cfg, 'real')"
```

## Resultados observados

```text
Type                	EXTERNAL
Location            	file:/opt/datos/bronze/wn_bronze/teams_raw
Provider            	delta
Type                	MANAGED
Location            	file:/opt/datos/warehouse/wn_ops.db/pipeline_ejecuciones
Type                	VIEW
View Text           	SELECT * FROM wn_ops.pipeline_ejecuciones ORDER BY inicio DESC LIMIT 1
```

4 bases de datos `wn_*` (y 4 `wn_muestra_*`), 7 tablas Delta y 1 vista por prefijo.

## Comprobaciones

| Comprobación | Esperado | Obtenido | Resultado |
|---|---|---|---|
| Bases de datos | 4 con prefijo `wn_` | `wn_bronze`, `wn_gold`, `wn_ops`, `wn_silver` | OK |
| Bronze externa | `EXTERNAL` con `LOCATION` | `EXTERNAL`, `/opt/datos/bronze/wn_bronze/teams_raw` | OK |
| Ops gestionada | `MANAGED` en el warehouse | `MANAGED`, `/opt/datos/warehouse/wn_ops.db/...` | OK |
| Vista | existe | `VIEW` | OK |
| Idempotencia del DDL | repetir no falla | 12 sentencias ejecutadas dos veces sin error | OK |
| Test del parser de SQL | 12 sentencias, sin `${}` | test pasa (12 tests sin Spark) | OK |

## Incidencias

Ninguna que afecte al resultado. `spark-sql` muestra `chgrp: ... Operation not permitted` al crear
las bases de datos en `/opt/datos/warehouse`: el bind mount de Windows no permite cambiar el grupo.
Las bases de datos se crean igualmente (ver `show_catalogo.md`). Se considera un aviso, no una
incidencia.

## Límites

- Bases de datos Hive **no son Unity Catalog**: dos niveles, sin permisos (LIM-03).
- Las tablas están vacías; los datos llegan en F03.

## Evidencias

`docs/evidencias/F02/` (`crear_catalogo.md`, `show_catalogo.md`, `describe_extended_teams_raw.md`,
`describe_extended_pipeline_ejecuciones.md`, `asegurar_catalogo_python.md`), `sql/01_catalogo_y_tablas.sql`,
`src/worlds_nexus/ops.py`, `docs/ARQUITECTURA.md`.
