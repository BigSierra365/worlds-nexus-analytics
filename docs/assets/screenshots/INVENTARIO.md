Estado: Acreditado — 7 capturas inventariadas; hashes en manifest-sha256.json

# Inventario de capturas

| Fichero | Fecha | URL | Qué muestra | Qué NO acredita | Fase |
|---|---|---|---|---|---|
| `f01-01-master-ui.png` | 2026-12-03 | http://localhost:8080 | UI del master Spark 4.1.4: 3 workers vivos (2 núcleos, 2 GB), 0 aplicaciones en marcha y las aplicaciones terminadas (`smoke-delta`, `00_entorno`) con 3 núcleos y 1024 MiB por executor | Que los workers sean máquinas físicas distintas (son contenedores en el mismo equipo) | F01 |
| `f07-01-spark-ui-jobs.png` | 2026-12-03 | http://localhost:4040/jobs/ | Spark UI de la ejecución `20261203T033521-4b7276` del pipeline (muestra, con reintento) durante `--pausa-ui`: 264 jobs completados, operaciones Delta (UPDATE de `pipeline_ejecuciones`) | Rendimiento ni que la ejecución sea correcta (eso lo acreditan la verificación y las tablas de ops) | F07 |
| `f07-02-spark-ui-executors.png` | 2026-12-03 | http://localhost:4040/executors/ | Driver `jupyter` y 3 executors (172.19.0.3/.4/.5) de 1 núcleo, con tareas repartidas (2686, 2263 y 2141) | Que los executors estén en máquinas físicas distintas | F07 |
| `f11-01-jupyterlab-carga-incremental.png` | 2026-12-03 | http://localhost:8888/lab (notebook 05) | JupyterLab con el notebook `05_carga_incremental.ipynb` ejecutado: tabla antes/después y historial del MERGE (16 insertadas, 1 actualizada) | Que la segunda carga sea una descarga real (está preparada a partir de los ficheros reales) | F11 |
| `f11-02-github-prs.png` | 2026-12-03 | GitHub, PR cerrados | 11 PR fusionados (uno por fase), con la comprobación del CI en verde | Calidad del código (solo que existió el flujo rama → PR → CI) | F11 |
| `f11-03-github-actions.png` | 2026-12-03 | GitHub, Actions | Ejecuciones del workflow CI (ruff + pytest sin Spark) | Que los tests con Spark se ejecuten en el CI (no lo hacen: F10 pendiente) | F11 |

La interfaz de GitHub, de la Spark UI y de JupyterLab aparece en inglés porque es la de las
herramientas; los pies de captura están en español.
