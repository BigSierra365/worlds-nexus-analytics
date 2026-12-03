Estado: Acreditado — comparativa documental; los datos de esta edición están observados en F01

# Comparativa: Azure Databricks frente a esta edición en Docker

## Opciones de cómputo

| Opción | Para qué sirve | Coste | Arranque | En este proyecto |
|---|---|---|---|---|
| All-purpose compute (clúster interactivo) | Notebooks y exploración | DBU por hora mientras está encendido | minutos | Equivale a `nexus-jupyter` + clúster Standalone |
| Job compute | Ejecuciones programadas de jobs | DBU de job (más baratas); se crea y destruye por ejecución | minutos | Equivale a `run_pipeline` lanzado por `docker exec` |
| SQL warehouse (clásico o pro) | Consultas SQL y BI | DBU de SQL por hora | minutos | Equivale a `spark-sql` sobre el mismo metastore |
| Serverless (jobs, notebooks, SQL) | Lo mismo sin gestionar clúster | DBU serverless; sin tiempo de arranque | segundos | Sin equivalente local |

## Esta edición

| Aspecto | Valor observado (F01) |
|---|---|
| Topología | 1 master + 3 workers (contenedores en un mismo equipo) |
| Capacidad | 6 núcleos y 6 GB de executors |
| Recursos por aplicación | 3 executors × 1 núcleo × 1 GB |
| Versiones | Spark 4.1.4, Delta Lake 4.3.0, Python 3.10.12 |

## Adaptación

- El volumen de datos (14 CSV, unos 800 registros) cabe sobradamente en un solo nodo; el clúster
  de 3 workers se mantiene para demostrar ejecución distribuida (tareas repartidas entre executors).
- En Databricks se elegiría **job compute** (o serverless jobs) para el pipeline programado y un
  **SQL warehouse pequeño** para los marts; el notebook interactivo solo para desarrollo.

## Interpretación

Esta edición demuestra los mismos conceptos (separación de cómputo y almacenamiento, recursos por
aplicación, tablas Delta, catálogo), pero **no demuestra** autoescalado, aislamiento entre usuarios
ni costes reales en la nube.
