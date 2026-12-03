# Worlds Nexus Analytics

Plataforma de ingeniería de datos sobre las estadísticas del Main Event de los Worlds de League of
Legends 2020–2026. Convierte 14 ficheros CSV públicos en un modelo dimensional gobernado, con
reglas de calidad, carga incremental, orquestación y cuatro *data marts*, y los presenta en dos
cuadros de mando: una aplicación Streamlit y un informe de Power BI. Está construida con PySpark,
Spark SQL y Delta Lake sobre un clúster Spark en Docker, como proyecto final de la Práctica 17
(DP-750: Azure Databricks Data Engineer Associate).

## Descripción

El Worlds es el torneo más exigente del calendario competitivo, y también uno de los más difíciles
de leer con números: el formato cambia cada año y cada equipo juega entre 4 y 21 partidas en el Main
Event. Un 100 % de victorias en una partida no vale lo mismo que un 75 % en dieciséis. Worlds Nexus
nace para que analistas y comentaristas comparen equipos, campeones, roles y regiones entre
ediciones sin caer en esa trampa: **cada winrate se publica con su intervalo de confianza de Wilson
al 95 % y con el número de partidas que lo respalda**.

- **Fuente:** 14 CSV agregados de Oracle's Elixir (Team Stats y Champion Stats, Main Event
  2020–2026) en `raw/`, publicados sin modificar, con atribución y SHA-256 en
  [`DATA_NOTICE.md`](DATA_NOTICE.md).
- **Procesamiento:** arquitectura medallion bronze → silver → gold con 8 reglas de calidad,
  cuarentena con motivo, modelo en estrella, 4 marts, segunda carga con `MERGE`, orquestación con
  reintentos y registro en tablas de operación, gobierno con comentarios, propiedades y vistas por
  rol, y una optimización medida antes y después.
- **Consumo:** los marts se exportan a CSV y se exploran de dos formas: un dashboard web en
  Streamlit + Plotly y un informe de Power BI con el mismo modelo y las mismas medidas.

### Bloques DP-750 implementados

El enunciado pide al menos un bloque; este proyecto implementa los ocho (A–H). Su correspondencia
con las áreas de la certificación es la siguiente.

| Área DP-750 (peso) | Bloques | Dónde se demuestra |
|---|---|---|
| Configurar el entorno: cómputo y catálogo (15–20 %) | A | [`docs/fases/F01`](docs/fases/F01/VALIDATION.md), [`F02`](docs/fases/F02/VALIDATION.md), `notebooks/00_entorno.ipynb`, `sql/01_catalogo_y_tablas.sql` |
| Proteger y gobernar los datos (15–20 %) | B | [`docs/fases/F08`](docs/fases/F08/VALIDATION.md), `sql/03_seguridad.sql`, `notebooks/06_seguridad_gobierno.ipynb` |
| Preparar y procesar datos: ingesta, Delta y calidad (30–35 %) | C, D, E | [`docs/fases/F03`](docs/fases/F03/VALIDATION.md)–[`F06`](docs/fases/F06/VALIDATION.md), notebooks 01–05 |
| Pipelines, optimización y despliegue reproducible (30–35 %) | F, G, H | [`docs/fases/F07`](docs/fases/F07/VALIDATION.md), [`F09`](docs/fases/F09/VALIDATION.md), [`F10`](docs/fases/F10/VALIDATION.md), `jobs/configuracion.md`, `tests/`, `.github/workflows/ci.yml` |

## Arquitectura

![Arquitectura de Worlds Nexus Analytics](docs/arquitectura.png)

```mermaid
flowchart LR
  R["raw/ — 14 CSV"] -->|ingesta_bronze · R8| B["wn_bronze<br/>teams_raw, champions_raw<br/>(externas)"]
  B -->|validar_silver · R1–R7 · MERGE| S["wn_silver<br/>equipo_anio, campeon_anio<br/>cuarentena, calidad_metricas"]
  S -->|construir_gold| G["wn_gold<br/>dim_* · fact_*"]
  G -->|publicar_marts · Wilson| M["wn_gold<br/>mart_* · vw_*"]
  M -->|verificar| O["wn_ops<br/>ejecuciones, tareas, linaje"]
  M -->|exportar_gold.py · CSV| D["Visualización<br/>Streamlit + Plotly · Power BI"]
```

- **Cómputo:** Spark Standalone 4.1.4 con 1 master y 3 workers (2 núcleos y 2 GB cada uno); cada
  aplicación usa 3 executors de 1 núcleo y 1 GB. JupyterLab actúa como driver.
- **Catálogo:** el catálogo lógico `worlds_nexus` se materializa como bases de datos Hive con
  prefijo por capa (`wn_bronze`, `wn_silver`, `wn_gold`, `wn_ops`). Bronze son tablas externas,
  para que los datos sobrevivan a un `DROP TABLE`; el resto son gestionadas.
- **Orquestación:** `src/worlds_nexus/run_pipeline.py` encadena cinco tareas con dependencias,
  reintentos, códigos de salida y registro por tarea, el equivalente local de un Lakeflow Job
  ([`jobs/configuracion.md`](jobs/configuracion.md)).

Descripción por capas en [`docs/ARQUITECTURA.md`](docs/ARQUITECTURA.md). La elección del entorno
local frente a Azure Databricks, con su equivalencia componente a componente, está en
[`docs/DECISIONES_ENTORNO.md`](docs/DECISIONES_ENTORNO.md) y
[`docs/COMPARATIVA.md`](docs/COMPARATIVA.md).

## Tecnologías

| Área | Tecnología |
|---|---|
| Procesamiento | Apache Spark 4.1.4 (PySpark y Spark SQL), Python 3.10 |
| Almacenamiento | Delta Lake 4.3.0: `MERGE`, historial, *time travel*, `OPTIMIZE` |
| Catálogo | Metastore Hive sobre Derby |
| Entorno | Docker Compose: Spark Standalone (1 master + 3 workers) y JupyterLab |
| Configuración | YAML (`config/pipeline.yaml`) y CSV de mapeo |
| Pruebas y calidad de código | pytest (39 tests), ruff, GitHub Actions |
| Visualización | Streamlit 1.68 + Plotly 7.2; Power BI Desktop (proyecto `.pbip`: modelo TMDL, informe PBIR, DAX) |
| Control de versiones | Git y GitHub: una rama y una *pull request* por fase |

## Instalación y configuración

Requisitos: Docker Desktop, Git y unos 8 GB de RAM libres. No hacen falta credenciales ni servicios
en la nube.

```bash
git clone https://github.com/BigSierra365/worlds-nexus-analytics.git
cd worlds-nexus-analytics/docker
cp .env.example .env              # solo contiene el token local de JupyterLab
docker compose up -d --build      # la primera vez construye la imagen spark-curso:4.1.4-delta
docker compose ps                 # nexus-master, nexus-worker-1..3, nexus-jupyter
docker exec nexus-jupyter python3 /opt/proyecto/docker/smoke_test_delta.py   # SMOKE TEST DELTA: OK
```

| Servicio | URL | Uso |
|---|---|---|
| Spark master | http://localhost:8080 | Workers y aplicaciones (debe haber 0 en marcha antes de lanzar otra) |
| Spark UI de la aplicación | http://localhost:4040 | Jobs, etapas, SQL y executors de la aplicación activa |
| JupyterLab | http://localhost:8888 | Notebooks del proyecto (token en `docker/.env`) |
| Dashboard Streamlit | http://localhost:8501 | Cuadro de mando sobre los marts (se lanza en el host, sin Spark) |

Configuración: rutas, años, prefijos del catálogo y umbrales en `config/pipeline.yaml`; mapeo
equipo → región en `config/equipos_region.csv`. **Una sola sesión Spark a la vez**: el metastore
Derby admite una única conexión.

Para parar sin perder datos: `cd docker && docker compose stop` (nunca `down -v`). Operación,
recuperación y lo que no se debe hacer: [`docs/OPERACION.md`](docs/OPERACION.md). Protocolo de
reproducción desde un clon limpio, ejecutado y verificado:
[`docs/PRUEBA_REPRODUCIBLE.md`](docs/PRUEBA_REPRODUCIBLE.md).

## Datos y modelo

- **Origen:** `teams_AAAA_main_event.csv` (16 equipos por año, 30 columnas) y
  `champions_AAAA_main_event.csv` (92–109 filas por año, 25 columnas). Los porcentajes llegan como
  texto (`"45%"`), hay vacíos y signos negativos, y no existen columnas de año ni de región: el año
  se deriva del nombre del fichero y la región de un mapeo mantenido a mano.
- **Bronze:** texto literal más `_fichero_origen`, `_hash_fichero` (SHA-256), `_fecha_ingesta`,
  `_id_ejecucion` y `_dataset`.
- **Silver:** porcentajes a decimal, vacíos y `"-"` a nulo, negativos conservados; claves de
  negocio (`anio`, `equipo`) y (`anio`, `campeon`, `posicion`); reglas R1–R8 con cuarentena
  ([`docs/CALIDAD_Y_SEGURIDAD.md`](docs/CALIDAD_Y_SEGURIDAD.md)).
- **Gold:** `dim_anio`, `dim_equipo`, `dim_campeon`, `dim_rol`, `fact_equipo_anio`,
  `fact_campeon_anio` y los marts `mart_equipo_anio`, `mart_campeon_anio`, `mart_rol_anio` y
  `mart_region_anio`, con winrate, intervalo de Wilson y partidas en cada fila.
- **Muestra:** `data/sample/`, ficticia y con la misma estructura, para pruebas rápidas y CI, en las
  bases de datos `wn_muestra_*`.

| Capa | Tabla | Filas (datos reales 2020–2026) |
|---|---|---|
| Silver | `equipo_anio` / `campeon_anio` | 112 / 708 |
| Gold | `dim_anio` / `dim_equipo` / `dim_campeon` / `dim_rol` | 7 / 43 / 156 / 6 |
| Gold | `fact_equipo_anio` / `fact_campeon_anio` | 112 / 708 |
| Marts | `mart_equipo_anio` / `mart_campeon_anio` / `mart_rol_anio` / `mart_region_anio` | 112 / 708 / 35 / 43 |

Diccionario de columnas: [`docs/DICCIONARIO_DATOS.md`](docs/DICCIONARIO_DATOS.md).

## Ejemplos de ejecución

```bash
# Pipeline completo con la muestra (5 tareas, registro en wn_muestra_ops)
docker exec -w /opt/proyecto -e PYTHONPATH=/opt/proyecto/src nexus-jupyter \
  python3 -m worlds_nexus.run_pipeline --config config/pipeline.yaml --dataset sample

# Datos reales: carga inicial 2020–2025 y segunda carga preparada (2026, corrección y duplicado)
docker exec -w /opt/proyecto -e PYTHONPATH=/opt/proyecto/src nexus-jupyter \
  python3 -m worlds_nexus.run_pipeline --dataset real --anios 2020-2025
docker exec -w /opt/proyecto nexus-jupyter python3 scripts/preparar_carga_incremental.py \
  --dataset real --salida data/lake/entrada/carga2
docker exec -w /opt/proyecto -e PYTHONPATH=/opt/proyecto/src nexus-jupyter \
  python3 -m worlds_nexus.run_pipeline --dataset real --entrada data/lake/entrada/carga2

# Fallo forzado con reintento, y tests
docker exec -w /opt/proyecto -e PYTHONPATH=/opt/proyecto/src nexus-jupyter \
  python3 -m worlds_nexus.run_pipeline --dataset sample --fallo-forzado construir_gold --reintentos 1
docker exec -w /opt/proyecto -e PYTHONPATH=/opt/proyecto/src nexus-jupyter python3 -m pytest -q
```

Consulta de ejemplo (`sql/02_consultas.sql`, A1): mejores equipos por año según el límite inferior
de Wilson, que no premia a quien gana pocas partidas.

```sql
SELECT anio, equipo, region, partidas, victorias, winrate, wilson_inf, wilson_sup
FROM wn_gold.mart_equipo_anio WHERE partidas >= 5 ORDER BY anio, wilson_inf DESC;
```

![Spark UI: executors durante el pipeline con datos reales](docs/assets/screenshots/f07-02-spark-ui-executors.png)

*Spark UI durante la ejecución del pipeline con datos reales desde un clon limpio: 3 executors de
1 núcleo con 5882 tareas repartidas. No acredita que los executors estén en máquinas físicas
distintas: son contenedores en el mismo equipo.*

## Visualización: dashboards de los marts

Los marts no se quedan en tablas. `scripts/exportar_gold.py` exporta las 10 tablas de `wn_gold` a
CSV en una única sesión Spark, con un manifiesto de filas y SHA-256, y sobre esa instantánea se
ofrecen dos formas de explorar los datos con el mismo criterio: winrate siempre acompañado de su
intervalo de Wilson y de las partidas.

```bash
# 1) Exportar Gold a CSV (una sola sesión Spark, que se cierra al terminar)
docker exec -w /opt/proyecto -e PYTHONPATH=/opt/proyecto/src nexus-jupyter \
  python3 scripts/exportar_gold.py --dataset real
# 2) Dashboard Streamlit en el host (sin Spark): http://localhost:8501
uv run --no-project --python 3.12 --with-requirements dashboard/requirements.txt \
  streamlit run dashboard/app.py --server.port 8501
# 3) Power BI: generar el proyecto con la ruta de este equipo y abrir powerbi/worlds_nexus.pbip
python powerbi/generar_pbip.py
```

**Streamlit + Plotly** ([`dashboard/README.md`](dashboard/README.md)). Cinco pestañas (Resumen,
Equipos, Campeones, Roles y Regiones), filtros globales de año, región, rol y partidas mínimas en la
barra lateral, y una vista en tabla en cada pestaña. Tema oscuro propio, sin logotipos, imágenes ni
tipografías de Riot Games.

![Dashboard Streamlit: pestaña Resumen](docs/assets/screenshots/f12-01-dashboard-resumen.png)

*Pestaña Resumen: 7 ediciones, 556 partidas, 43 equipos y 156 campeones; partidas por edición con
el año del filtro resaltado y campeones distintos por edición.*

![Dashboard Streamlit: pestaña Equipos](docs/assets/screenshots/f12-02-dashboard-equipos.png)

*Pestaña Equipos (2026): winrate por equipo con su intervalo de Wilson, ordenado por el límite
inferior, y ventaja de oro al minuto 15 frente a winrate.*

**Power BI** ([`powerbi/README.md`](powerbi/README.md)). Proyecto `.pbip` versionable con el mismo
modelo en estrella (10 tablas y 22 medidas DAX en una tabla `_Medidas`), seis páginas maquetadas
sobre una rejilla de 1280 × 720 (Resumen, Equipos, Campeones, Roles, Regiones y Metodología),
segmentadores sincronizados y el mismo tema oscuro. Tras actualizar el modelo, las medidas devuelven
los valores de control: 7 ediciones, 556 partidas, 43 equipos, 156 campeones y LCK 2020 con un
65,7 % (IC 95 %: 49,2–79,2 %), idénticos a `mart_region_anio`
([evidencia](docs/evidencias/FDASH/powerbi_refresco.md)). Power Query no admite rutas relativas:
`generar_pbip.py` calcula la ruta de los datos a partir de la raíz del proyecto en cada equipo.

Ambos cuadros de mando leen una instantánea en CSV, no Delta en vivo. En Azure Databricks, Power BI
se conectaría al SQL warehouse con el conector nativo.

## Conclusiones

- **Los datos no se pierden ni se duplican.** La conciliación CSV ↔ bronze ↔ silver ↔ gold cuadra
  en todas las comprobaciones, y repetir una carga no cambia el resultado.
- **La calidad se demuestra, no se supone.** Con entradas incorrectas construidas, las filas sucias
  van a cuarentena con su motivo y un fichero duplicado detiene la carga con código 2 sin escribir
  nada. Los datos reales no tienen rechazos.
- **El proyecto se reproduce desde cero.** Desde una copia limpia del repositorio, con lago y
  metastore vacíos, el smoke test, los 39 tests, el pipeline con la muestra (25/25 comprobaciones) y
  con los datos reales (37/37) y los 8 notebooks terminan sin errores
  ([`docs/fases/F10/VALIDATION.md`](docs/fases/F10/VALIDATION.md)).
- **Wilson cambia la lectura de los rankings.** Con una partida ganada, el intervalo es [0,21;
  1,00]: ordenar por su límite inferior evita premiar muestras pequeñas.
- **Con este volumen, el optimizador de Spark hace casi todo el trabajo.** AQE y el *broadcast*
  automático aportan la mayor mejora; los ajustes manuales dan mejoras pequeñas, que se reportan
  como observaciones y no como benchmark.
- **Límites declarados:** entorno local en lugar de Azure Databricks (LIM-04), sin permisos
  efectivos por usar una sola identidad y no disponer de Unity Catalog (LIM-03), segunda carga
  preparada a partir de los ficheros reales y cuadros de mando sobre una instantánea CSV.

## Documentación

- [`docs/INDICE_EVIDENCIAS.md`](docs/INDICE_EVIDENCIAS.md): requisito del enunciado → estado →
  evidencia → límite, punto por punto.
- [`docs/proyecto.pdf`](docs/proyecto.pdf) (fuente [`docs/proyecto.md`](docs/proyecto.md)) y
  [`presentation/worlds-nexus-dp750.pptx`](presentation/worlds-nexus-dp750.pptx).
- [`docs/ARQUITECTURA.md`](docs/ARQUITECTURA.md), [`docs/DICCIONARIO_DATOS.md`](docs/DICCIONARIO_DATOS.md),
  [`docs/CALIDAD_Y_SEGURIDAD.md`](docs/CALIDAD_Y_SEGURIDAD.md), [`jobs/configuracion.md`](jobs/configuracion.md).
- [`docs/DECISIONES_ENTORNO.md`](docs/DECISIONES_ENTORNO.md), [`docs/COMPARATIVA.md`](docs/COMPARATIVA.md),
  [`docs/DECISIONES.md`](docs/DECISIONES.md), [`docs/INCIDENCIAS.md`](docs/INCIDENCIAS.md).
- [`docs/OPERACION.md`](docs/OPERACION.md), [`docs/PRUEBA_REPRODUCIBLE.md`](docs/PRUEBA_REPRODUCIBLE.md),
  [`docs/DEMOSTRACION.md`](docs/DEMOSTRACION.md), [`docs/EVIDENCIAS_ROADMAP.md`](docs/EVIDENCIAS_ROADMAP.md).
- Validación por fase en [`docs/fases/`](docs/fases/), salidas literales en
  [`docs/evidencias/`](docs/evidencias/) y capturas en
  [`docs/assets/screenshots/INVENTARIO.md`](docs/assets/screenshots/INVENTARIO.md).
- [`dashboard/README.md`](dashboard/README.md) y [`powerbi/README.md`](powerbi/README.md).
- [`DATA_NOTICE.md`](DATA_NOTICE.md): fuente, atribución y SHA-256 de los datos.
