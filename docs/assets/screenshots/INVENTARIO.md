Estado: Parcialmente acreditado — se añaden capturas en cada fase

# Inventario de capturas

| Fichero | Fecha | URL | Qué muestra | Qué NO acredita | Fase |
|---|---|---|---|---|---|
| `f01-01-master-ui.png` | 2026-12-03 | http://localhost:8080 | UI del master Spark 4.1.4: 3 workers vivos (2 núcleos, 2 GB), 0 aplicaciones en marcha y las aplicaciones terminadas (`smoke-delta`, `00_entorno`) con 3 núcleos y 1024 MiB por executor | Que los workers sean máquinas físicas distintas (son contenedores en el mismo equipo) | F01 |
| `f07-01-spark-ui-jobs.png` | 2026-12-03 | http://localhost:4040/jobs/ | Spark UI de la ejecución `20261203T033521-4b7276` del pipeline (muestra, con reintento) durante `--pausa-ui`: 264 jobs completados, operaciones Delta (UPDATE de `pipeline_ejecuciones`) | Rendimiento ni que la ejecución sea correcta (eso lo acreditan la verificación y las tablas de ops) | F07 |
| `f07-02-spark-ui-executors.png` | 2026-12-03 | http://localhost:4040/executors/ | Driver `jupyter` y 3 executors (172.19.0.3/.4/.5) de 1 núcleo, con tareas repartidas (2686, 2263 y 2141) | Que los executors estén en máquinas físicas distintas | F07 |
