Estado: Acreditado — catálogo (F02), modelo gold (F05), orquestación (F07) y diagrama (F11)

# Arquitectura

## Catálogo lógico `worlds_nexus`

Spark OSS no tiene Unity Catalog. El catálogo lógico `worlds_nexus` se implementa como **bases de
datos Hive con prefijo** en `spark_catalog` (metastore Derby). Nombre completo de una tabla:
`spark_catalog.wn_<capa>.<tabla>` (equivale a `worlds_nexus.<capa>.<tabla>` en Unity Catalog).

| Base de datos (reales) | Base de datos (muestra) | Capa | Tipo de tablas |
|---|---|---|---|
| `wn_bronze` | `wn_muestra_bronze` | Copia fiel de los CSV (texto + metadatos) | **Externas** (`LOCATION /opt/datos/bronze/...`) |
| `wn_silver` | `wn_muestra_silver` | Datos tipados y validados, cuarentena, métricas | Gestionadas |
| `wn_gold` | `wn_muestra_gold` | Dimensiones, hechos y marts | Gestionadas |
| `wn_ops` | `wn_muestra_ops` | Ejecuciones, tareas y linaje | Gestionadas |

La muestra sintética usa su propio prefijo para no mezclarse con los datos reales (D-04).

### Convenciones de nombres

- Tablas y columnas en snake_case, en español, sin tildes ni ñ (`equipo`, `campeon`, `anio`).
- Bronze: `<fuente>_raw` (`teams_raw`, `champions_raw`).
- Silver: `<entidad>` (`equipo_anio`, `campeon_anio`) más `cuarentena` y `calidad_metricas`.
- Gold: `dim_*`, `fact_*`, `mart_*`. Vistas: `vw_*`.
- Columnas técnicas: `_dataset`, `_fichero_origen`, `_hash_fichero`, `_fecha_ingesta`,
  `_id_ejecucion`.

### Objetos creados en F02

`sql/01_catalogo_y_tablas.sql` (idempotente, variables `${prefijo}` y `${ruta_bronze}`):

| Objeto | Tipo | Evidencia |
|---|---|---|
| `wn_bronze.teams_raw`, `wn_bronze.champions_raw` | Tabla Delta externa | `docs/evidencias/F02/describe_extended_teams_raw.md` |
| `wn_silver.cuarentena`, `wn_silver.calidad_metricas` | Tabla Delta gestionada | `docs/evidencias/F02/show_catalogo.md` |
| `wn_ops.pipeline_ejecuciones`, `pipeline_tareas`, `linaje` | Tabla Delta gestionada | `describe_extended_pipeline_ejecuciones.md` |
| `wn_ops.vw_ultima_ejecucion` | Vista | `describe_extended_pipeline_ejecuciones.md` |

Las tablas `equipo_anio`, `campeon_anio` (silver) y las de gold se crean desde el pipeline (F04,
F05).

### Cómo se accede

```bash
# SQL interactivo sobre el mismo metastore (una sola sesión a la vez)
docker exec -it nexus-jupyter /opt/spark/bin/spark-sql
spark-sql> SHOW TABLES IN wn_gold;
```

Desde PySpark: `worlds_nexus.ops.crear_sesion(cfg)` (Hive activado) y
`spark.table("wn_gold.mart_equipo_anio")`.

### Por qué bronze es externa y el resto gestionado

- **Bronze externa:** es la copia de aterrizaje de los datos de origen. Con `LOCATION` explícita,
  sus ficheros Delta sobreviven a un `DROP TABLE` o a la pérdida del metastore Derby y se pueden
  volver a registrar con `CREATE TABLE ... LOCATION`. Equivale a una *external location* de Unity
  Catalog sobre la zona de aterrizaje.
- **Silver, gold y ops gestionadas:** su ciclo de vida lo controla el pipeline; `--full-refresh`
  las reconstruye desde bronze, así que no hace falta conservarlas fuera del catálogo.

## Modelo de datos (gold)

| Tabla | Grano / clave | Contenido | Filas (reales 2020–2025) |
|---|---|---|---|
| `dim_anio` | `anio` | equipos, partidas y campeones distintos por año | 6 |
| `dim_equipo` | `sk_equipo = xxhash64(equipo)` | equipo, región, primer y último año, participaciones | 39 |
| `dim_campeon` | `sk_campeon = xxhash64(campeon)` | campeón, primer y último año | 152 |
| `dim_rol` | `rol` | nombre y orden del rol (`ninguna` = solo baneado) | 6 |
| `fact_equipo_anio` | (`anio`, `sk_equipo`) | medidas del equipo en el año | 96 |
| `fact_campeon_anio` | (`anio`, `sk_campeon`, `rol`) | medidas del campeón por rol y año | 600 |
| `mart_equipo_anio` | (`anio`, `equipo`) | winrate, Wilson, partidas, kills/muertes por partida, ranking | 96 |
| `mart_campeon_anio` | (`anio`, `campeon`, `rol`) | winrate (estimado), Wilson, partidas, presencia, ban, KDA, daño | 600 |
| `mart_rol_anio` | (`anio`, `rol`) | diversidad, concentración top 3, medias ponderadas, campeón más jugado con Wilson | 30 |
| `mart_region_anio` | (`anio`, `region`) | equipos, partidas, winrate, Wilson, mejor equipo | 37 |
| `vw_resumen_anio` | vista | resumen por año con el mejor equipo (Wilson, ≥ 5 partidas) | — |

Evidencia: `docs/evidencias/F05/gold_marts.md` y `docs/evidencias/F05/reconciliacion.md`.

## Orquestación y diagrama

Orquestación: `jobs/configuracion.md` (F07). Diagrama: `docs/arquitectura.png` (fuente `docs/arquitectura.mmd`).
