Estado: Acreditado — entorno observado en F01 (smoke test, API del master y notebook 00_entorno)

# Decisiones de entorno

## Por qué Spark local en Docker y no Azure Databricks

El enunciado prevé Azure Databricks (LIM-04). Se usa un clúster **Spark Standalone 4.1.4 con Delta
Lake 4.3.0** en Docker porque:

- **Coste 0 €**: no hay suscripción de Azure ni consumo de DBU. No hay recursos en la nube que
  apagar.
- **Mismas APIs**: PySpark, Spark SQL y Delta Lake (MERGE, historial, time travel, OPTIMIZE) son
  los mismos motores que usa Databricks; el código del proyecto no depende de nada local salvo
  las rutas, que están en `config/pipeline.yaml`.
- **Reproducible**: `docker/docker-compose.yml` y `docker/Dockerfile` definen todo el entorno.

## Recursos (observados en F01)

| Pieza | Valor | Evidencia |
|---|---|---|
| Master | `spark://spark-master:7077`, UI en http://localhost:8080 | `docs/evidencias/F01/master_json.md` |
| Workers | 3 vivos, 2 núcleos y 2 GB cada uno (6 núcleos, 6 GB en total) | `master_json.md`, captura `f01-01-master-ui.png` |
| Recursos por aplicación | 3 executors × 1 núcleo × 1 GB (`spark.cores.max=3`) | `notebooks/00_entorno.ipynb` |
| Driver | contenedor `nexus-jupyter` (JupyterLab y `docker exec`) | `00_entorno.ipynb` |
| Almacenamiento | `data/lake/` del host montado en `/opt/datos` en todos los contenedores | `docker/docker-compose.yml` |
| Metastore | Hive sobre Derby embebido (volumen `metastore`) | `docker/conf/spark-defaults.conf` |

Con `spark.cores.max=3`, una aplicación ocupa 3 de los 6 núcleos: en principio cabrían dos
aplicaciones a la vez, pero el metastore Derby solo admite **una conexión**, así que el proyecto
lanza una sola aplicación cada vez.

## Equivalencias con Azure Databricks

| Databricks | Esta edición | Diferencia |
|---|---|---|
| Unity Catalog (`catalogo.esquema.tabla`) | Bases de datos Hive con prefijo: `spark_catalog.wn_<capa>.<tabla>` | Sin permisos reales (LIM-03); dos niveles en lugar de tres |
| Tablas gestionadas y externas | Igual (`LOCATION` para bronze) | Ruta local en lugar de ADLS |
| Lakeflow Jobs | `python -m worlds_nexus.run_pipeline` con tareas, reintentos y registro en `wn_ops` | Sin programador gestionado ni UI de jobs |
| SQL warehouse | `spark-sql` o sesión PySpark en `nexus-jupyter` | Sin endpoint JDBC/ODBC gestionado |
| Job compute / serverless | Aplicación Spark con 3 executors en el clúster local | Sin autoescalado |
| Secretos (Key Vault, secret scopes) | No hacen falta: no hay credenciales | `.env` ignorado solo para valores locales |

## Secretos

El proyecto no necesita credenciales. El único valor local es el token de JupyterLab
(`JUPYTER_TOKEN`, por defecto `spark`, ligado a `127.0.0.1`), definido en `docker/.env.example`;
el `.env` real está en `.gitignore`.

## Costes y parada de recursos

- Coste económico: 0 € (equipo local).
- Parada: `cd docker && docker compose stop` (conserva datos y metastore). **Nunca**
  `docker compose down -v`, que borraría el volumen del metastore.
- Arranque: `cd docker && docker compose start` (o `up -d` la primera vez).
- En Databricks, el equivalente sería terminar el clúster de cómputo y el SQL warehouse
  (autoparada) para no consumir DBU.
