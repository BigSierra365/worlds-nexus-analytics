Estado: Acreditado — 11 capturas inventariadas; hashes en manifest-sha256.json

# Inventario de capturas

| Fichero | Fecha | URL | Qué muestra | Qué NO acredita | Fase |
|---|---|---|---|---|---|
| `f01-01-master-ui.png` | 2026-12-03 | http://localhost:8080 | UI del master Spark 4.1.4: 3 workers vivos (2 núcleos, 2 GB), 0 aplicaciones en marcha y las aplicaciones terminadas (`smoke-delta`, `00_entorno`) con 3 núcleos y 1024 MiB por executor | Que los workers sean máquinas físicas distintas (son contenedores en el mismo equipo) | F01 |
| `f07-01-spark-ui-jobs.png` | 2026-12-03 | http://localhost:4040/jobs/ | Spark UI de la ejecución `20261203T033521-4b7276` del pipeline (muestra, con reintento) durante `--pausa-ui`: 264 jobs completados, operaciones Delta (UPDATE de `pipeline_ejecuciones`) | Rendimiento ni que la ejecución sea correcta (eso lo acreditan la verificación y las tablas de ops) | F07 |
| `f07-02-spark-ui-executors.png` | 2026-12-03 | http://localhost:4040/executors/ | Driver `jupyter` y 3 executors (172.19.0.3/.4/.5) de 1 núcleo, con tareas repartidas (2686, 2263 y 2141) | Que los executors estén en máquinas físicas distintas | F07 |
| `f11-01-jupyterlab-carga-incremental.png` | 2026-12-03 | http://localhost:8888/lab (notebook 05) | JupyterLab con el notebook `05_carga_incremental.ipynb` ejecutado: tabla antes/después y historial del MERGE (16 insertadas, 1 actualizada) | Que la segunda carga sea una descarga real (está preparada a partir de los ficheros reales) | F11 |
| `f11-02-github-prs.png` | 2026-12-03 | GitHub, PR cerrados | 11 PR fusionados (uno por fase), con la comprobación del CI en verde | Calidad del código (solo que existió el flujo rama → PR → CI) | F11 |
| `f11-03-github-actions.png` | 2026-12-03 | GitHub, Actions | Ejecuciones del workflow CI (ruff + pytest sin Spark) | Que los tests con Spark se ejecuten en el CI (no lo hacen: F10 pendiente) | F11 |
| `f12-01-dashboard-resumen.png` | 2026-12-03 | http://localhost:8501 | Pestaña Resumen del dashboard: indicadores (7 ediciones, 556 partidas, 43 equipos, 156 campeones), partidas por edición y campeones distintos por edición | Que el panel lea Delta en vivo (lee la exportación CSV de las 08:08) ni que funcionen todas las combinaciones de filtros (solo los valores por defecto) | F12 |
| `f12-02-dashboard-equipos.png` | 2026-12-03 | http://localhost:8501 | Pestaña Equipos (2026, todas las regiones): winrate por equipo con intervalo de Wilson al 95 %, ordenado por el límite inferior; dispersión de diferencia de oro a los 15 min frente a winrate | Que el panel lea Delta en vivo (lee la exportación CSV de las 08:08) ni que funcionen todas las combinaciones de filtros (solo los valores por defecto) | F12 |
| `f12-03-dashboard-campeones.png` | 2026-12-03 | http://localhost:8501 | Pestaña Campeones (2026, todos los roles, ≥ 5 partidas): top 15 por presencia (agrupado por campeón) y winrate por campeón y rol con Wilson | Que el panel lea Delta en vivo (lee la exportación CSV de las 08:08) ni que funcionen todas las combinaciones de filtros (solo los valores por defecto) | F12 |
| `f12-04-dashboard-roles.png` | 2026-12-03 | http://localhost:8501 | Pestaña Roles: concentración del top 3 y KDA ponderado por rol y año (2020–2026); campeón más jugado por rol en 2026 | Que el panel lea Delta en vivo (lee la exportación CSV de las 08:08) ni que funcionen todas las combinaciones de filtros (solo los valores por defecto) | F12 |
| `f12-05-dashboard-regiones.png` | 2026-12-03 | http://localhost:8501 | Pestaña Regiones: mapa de calor del winrate por región y año; winrate por región en 2026 con Wilson | Que el panel lea Delta en vivo (lee la exportación CSV de las 08:08) ni que funcionen todas las combinaciones de filtros (solo los valores por defecto) | F12 |

La interfaz de GitHub, de la Spark UI y de JupyterLab aparece en inglés porque es la de las
herramientas; los pies de captura están en español.

Corrección (F12): la cabecera de este inventario decía «7 capturas» cuando había 6; con las 5 del dashboard son 11.
Las capturas `f12-*` se tomaron con una ventana de 1440 × 2600 px y después se recortó solo el margen blanco inferior (con Pillow), sin modificar el contenido. Los hashes corresponden a la versión recortada.
