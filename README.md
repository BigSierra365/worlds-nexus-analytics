# Worlds Nexus Analytics

Plataforma analítica de las estadísticas del Main Event de los Worlds de League of Legends
2020–2026 para analistas y comentaristas, que compara equipos, campeones, roles y regiones entre
años con un winrate acompañado de su intervalo de Wilson y de las partidas jugadas. Está construida
con PySpark, Spark SQL y Delta Lake sobre un clúster Spark local en Docker, como proyecto final de la
Práctica 17 (DP-750).

## Descripción

- **Caso de negocio:** los formatos del Worlds cambian cada año y cada equipo juega entre 4 y 21
  partidas; un 100 % con una partida no vale lo mismo que con veinte. Los marts muestran siempre el
  winrate con su intervalo de Wilson al 95 % y las partidas.
- **Fuente:** 14 CSV agregados de Oracle's Elixir (Team Stats y Champion Stats, 2020–2026) en
  `raw/`, publicados sin modificar con atribución y SHA-256 (`DATA_NOTICE.md`).
- **Resultado:** modelo medallion (bronze → silver → gold) con 8 reglas de calidad, cuarentena,
  modelo dimensional y 4 marts, carga incremental con MERGE, orquestación con reintentos y
  registro, gobierno con vistas por rol y optimización medida. Los marts se consumen en un
  dashboard Streamlit + Plotly de 5 pestañas y en un paquete preparado para Power BI.

### Correspondencia con las áreas de DP-750

| Área DP-750 (peso) | Bloques | Dónde se demuestra |
|---|---|---|
| Configurar y gestionar el entorno: cómputo, catálogo (15–20 %) | A | `docs/fases/F01`, `docs/fases/F02`, `notebooks/00_entorno.ipynb`, `sql/01_catalogo_y_tablas.sql` |
| Seguridad y gobierno (15–20 %) | B | `docs/fases/F08`, `sql/03_seguridad.sql`, `notebooks/06_seguridad_gobierno.ipynb` |
| Ingesta, transformación, Delta y calidad (30–35 %) | C, D, E | `docs/fases/F03`–`F06`, notebooks 01–05 |
| Orquestación, optimización e ingeniería (30–35 %) | F, G, H | `docs/fases/F07`, `F09`, `jobs/configuracion.md`, `tests/`, `.github/workflows/ci.yml` |

## Arquitectura

```mermaid
flowchart LR
  R["raw/ — 14 CSV"] -->|ingesta_bronze · R8| B["wn_bronze<br/>teams_raw, champions_raw<br/>(externas)"]
  B -->|validar_silver · R1–R7 · MERGE| S["wn_silver<br/>equipo_anio, campeon_anio<br/>cuarentena, calidad_metricas"]
  S -->|construir_gold| G["wn_gold<br/>dim_* · fact_*"]
  G -->|publicar_marts · Wilson| M["wn_gold<br/>mart_* · vw_*"]
  M -->|verificar| O["wn_ops<br/>ejecuciones, tareas, linaje"]
  M -->|exportar_gold.py · CSV| D["dashboard/ (Streamlit + Plotly)<br/>powerbi/ (Power Query + DAX)"]
```

Diagrama completo: [`docs/arquitectura.png`](docs/arquitectura.png) (fuente
[`docs/arquitectura.mmd`](docs/arquitectura.mmd)) y descripción de capas en
[`docs/ARQUITECTURA.md`](docs/ARQUITECTURA.md). El catálogo lógico `worlds_nexus` se implementa
como bases de datos Hive con prefijo `wn_` (sin Unity Catalog, ver LIM-03 y LIM-04).

## Tecnologías

| Área | Tecnología |
|---|---|
| Procesamiento | Apache Spark 4.1.4 (PySpark y Spark SQL), Python 3.10 |
| Almacenamiento | Delta Lake 4.3.0 (MERGE, historial, time travel, OPTIMIZE) |
| Catálogo | Metastore Hive sobre Derby |
| Entorno | Docker Compose: Spark Standalone (1 master + 3 workers) y JupyterLab |
| Configuración | YAML (`config/pipeline.yaml`) y CSV de mapeo |
| Pruebas y calidad de código | pytest, ruff, GitHub Actions |
| Figuras | matplotlib (solo sobre datos de gold ya agregados) |
| Visualización | Streamlit 1.68 + Plotly 7.2 (dashboard); Power BI Desktop (paquete en `powerbi/`) |
| Desarrollo | Git/GitHub (rama y PR por fase), Claude Code + Spec Kit |

## Instalación y configuración

Requisitos: Docker Desktop, Git y unos 8 GB de RAM libres. No hacen falta credenciales.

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
| Spark master | http://localhost:8080 | workers y aplicaciones (debe haber 0 en marcha antes de lanzar otra) |
| Spark UI de la aplicación | http://localhost:4040 | jobs, etapas y executors de la aplicación activa |
| JupyterLab | http://localhost:8888 | notebooks del proyecto (token en `docker/.env`) |
| Dashboard Streamlit | http://localhost:8501 | panel de 5 pestañas sobre los marts (se lanza en el host, sin Spark) |

Configuración manual: rutas, años, prefijos del catálogo y umbrales en `config/pipeline.yaml`;
mapeo equipo → región en `config/equipos_region.csv`. **Una sola sesión Spark a la vez** (el
metastore Derby solo admite una conexión).

Parar sin perder datos: `cd docker && docker compose stop` (nunca `down -v`). Más detalle en
[`docs/OPERACION.md`](docs/OPERACION.md).

## Datos y modelo

- **Origen:** `teams_AAAA_main_event.csv` (16 equipos por año, 30 columnas) y
  `champions_AAAA_main_event.csv` (92–109 filas por año, 25 columnas). El año sale del nombre del
  fichero y la región del mapeo. Diccionario: [`docs/DICCIONARIO_DATOS.md`](docs/DICCIONARIO_DATOS.md).
- **Bronze:** texto literal más `_fichero_origen`, `_hash_fichero` (SHA-256), `_fecha_ingesta`,
  `_id_ejecucion` y `_dataset`. Tablas externas.
- **Silver:** porcentajes a decimal, vacíos y `"-"` a nulo, negativos conservados; claves
  (`anio`, `equipo`) y (`anio`, `campeon`, `posicion`); reglas R1–R8
  ([`docs/CALIDAD_Y_SEGURIDAD.md`](docs/CALIDAD_Y_SEGURIDAD.md)).
- **Gold:** `dim_anio`, `dim_equipo`, `dim_campeon`, `dim_rol`, `fact_equipo_anio`,
  `fact_campeon_anio` y los marts `mart_equipo_anio`, `mart_campeon_anio`, `mart_rol_anio` y
  `mart_region_anio`.
- **Muestra:** `data/sample/` (ficticia, misma estructura) para pruebas rápidas y CI, en las bases
  de datos `wn_muestra_*`.

## Ejemplos de ejecución

```bash
# Pipeline completo con la muestra (5 tareas, registro en wn_muestra_ops)
docker exec -w /opt/proyecto -e PYTHONPATH=/opt/proyecto/src nexus-jupyter \
  python3 -m worlds_nexus.run_pipeline --config config/pipeline.yaml --dataset sample

# Datos reales, carga inicial y segunda carga preparada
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
de Wilson.

```sql
SELECT anio, equipo, region, partidas, victorias, winrate, wilson_inf, wilson_sup
FROM wn_gold.mart_equipo_anio WHERE partidas >= 5 ORDER BY anio, wilson_inf DESC;
```

![Winrate por región con intervalo de Wilson](docs/assets/figuras/f05_winrate_region.png)

*Figura generada en el notebook 03 desde `wn_gold.mart_region_anio` (2020–2025). No acredita
diferencias significativas entre regiones: los intervalos se solapan en varios años.*

![Spark UI: executors de una ejecución del pipeline](docs/assets/screenshots/f07-02-spark-ui-executors.png)

*Spark UI durante una ejecución del pipeline: 3 executors de 1 núcleo con tareas repartidas. No
acredita que los executors estén en máquinas físicas distintas (son contenedores).*

### Dashboard y Power BI

```bash
# 1) Exportar Gold a CSV (una sola sesión Spark, que se cierra al terminar)
docker exec -w /opt/proyecto -e PYTHONPATH=/opt/proyecto/src nexus-jupyter   python3 scripts/exportar_gold.py --dataset real
# 2) Lanzar el dashboard en el host (sin Spark) y abrir http://localhost:8501
uv run --no-project --python 3.12 --with-requirements dashboard/requirements.txt   streamlit run dashboard/app.py --server.port 8501
```

Pestañas: Resumen, Equipos, Campeones, Roles y Regiones, con el winrate siempre acompañado de su
intervalo de Wilson y una vista en tabla en cada pestaña ([`dashboard/README.md`](dashboard/README.md)).
Los filtros (año, región, rol y partidas mínimas) están en la barra lateral y se aplican a todas las
pestañas donde tienen sentido. El tema oscuro está en `.streamlit/config.toml`, así que el panel se
lanza desde la raíz del repositorio. El diseño es propio: no usa logos, imágenes ni tipografías de
Riot Games.
Para Power BI, [`powerbi/README.md`](powerbi/README.md) explica cómo construir el informe con los
CSV, las consultas Power Query, las medidas DAX y el tema incluidos.

![Dashboard: pestaña Resumen](docs/assets/screenshots/f12-01-dashboard-resumen.png)

*Pestaña Resumen: indicadores de las 7 ediciones (556 partidas, 43 equipos, 156 campeones),
partidas por edición con el año del filtro resaltado y campeones distintos por edición.*

![Dashboard: pestaña Campeones](docs/assets/screenshots/f12-03-dashboard-campeones.png)

*Pestaña Campeones (2026): top 15 por presencia y winrate por campeón y rol con su intervalo de
Wilson, junto al aviso de que ese intervalo es aproximado (victorias estimadas).*

![Dashboard: pestaña Regiones](docs/assets/screenshots/f12-05-dashboard-regiones.png)

*Pestaña Regiones: mapa de calor del winrate por región y año y winrate de 2026 con Wilson.*

Las tres capturas leen la exportación CSV de Gold del 2026-12-03 a las 08:08, no Delta en vivo. Con
Playwright se comprobó un filtro de la barra lateral en cada pestaña y un caso sin filas, no todas
las combinaciones ([evidencia](docs/evidencias/F12/dashboard_playwright.md)). Hay también una
[captura a 390 px de ancho](docs/assets/screenshots/f12-06-dashboard-movil.png).

## Conclusiones

- El pipeline carga los 14 ficheros sin perder ni duplicar filas: la conciliación CSV ↔ bronze ↔
  silver ↔ gold cuadra en todas las comprobaciones, y repetir una carga no cambia nada.
- Las reglas de calidad funcionan con entradas incorrectas construidas: filas sucias a cuarentena con
  motivo y un fichero duplicado que detiene la carga sin escribir. Los datos reales no tienen
  rechazos.
- Wilson evita sobrevalorar muestras pequeñas: con 1 partida ganada el intervalo es [0,21; 1,00].
- Con este volumen, la mayor mejora de rendimiento la aportan AQE y el broadcast que Spark ya aplica
  por defecto; los ajustes manuales dan mejoras pequeñas.
- Límites principales: entorno local en lugar de Azure Databricks, sin permisos efectivos (una sola
  identidad), segunda carga preparada y reproducción limpia en otro equipo no probada.

## Resultados acreditados

Datos reales 2020–2026: 112 filas de equipos y 708 de campeones en silver (0 rechazos de origen; 3
filas sucias de prueba en cuarentena), 7 años con partidas cuadradas entre equipos y campeones
(76–83 por año), 4 marts (112, 708, 35 y 43 filas). Segunda carga: +16 equipos y +108 campeones de
2026, 1 fila actualizada por un fichero corregido, duplicado rechazado con código de salida 2.
Orquestación: ejecuciones con salida 0, 1 y 2 registradas, y un reintento que se recupera. 39 tests
automáticos en verde. Dashboard: 10 tablas Gold exportadas con las mismas filas que en Spark, y
las 5 pestañas verificadas con Playwright sin errores ([`docs/fases/F12/VALIDATION.md`](docs/fases/F12/VALIDATION.md)).
Detalle y límites en [`docs/INDICE_EVIDENCIAS.md`](docs/INDICE_EVIDENCIAS.md) y
en cada `docs/fases/FNN/VALIDATION.md`.

## Documentación

- [`docs/INDICE_EVIDENCIAS.md`](docs/INDICE_EVIDENCIAS.md): requisito → estado → evidencia → límite
- [`docs/proyecto.pdf`](docs/proyecto.pdf) (fuente [`docs/proyecto.md`](docs/proyecto.md)) y
  [`presentation/worlds-nexus-dp750.pptx`](presentation/worlds-nexus-dp750.pptx)
- [`docs/ARQUITECTURA.md`](docs/ARQUITECTURA.md), [`docs/DICCIONARIO_DATOS.md`](docs/DICCIONARIO_DATOS.md),
  [`docs/CALIDAD_Y_SEGURIDAD.md`](docs/CALIDAD_Y_SEGURIDAD.md), [`jobs/configuracion.md`](jobs/configuracion.md)
- [`docs/DECISIONES_ENTORNO.md`](docs/DECISIONES_ENTORNO.md), [`docs/COMPARATIVA.md`](docs/COMPARATIVA.md),
  [`docs/DECISIONES.md`](docs/DECISIONES.md), [`docs/INCIDENCIAS.md`](docs/INCIDENCIAS.md)
- [`docs/OPERACION.md`](docs/OPERACION.md), [`docs/PRUEBA_REPRODUCIBLE.md`](docs/PRUEBA_REPRODUCIBLE.md),
  [`docs/DEMOSTRACION.md`](docs/DEMOSTRACION.md), [`docs/EVIDENCIAS_ROADMAP.md`](docs/EVIDENCIAS_ROADMAP.md)
- Validación por fase: [`docs/fases/`](docs/fases/) · evidencias: [`docs/evidencias/`](docs/evidencias/) ·
  capturas: [`docs/assets/screenshots/INVENTARIO.md`](docs/assets/screenshots/INVENTARIO.md)
- [`docs/RESUMEN_ESPECIFICACION.md`](docs/RESUMEN_ESPECIFICACION.md) y
  [`docs/RESUMEN_EJECUCION.md`](docs/RESUMEN_EJECUCION.md)
- [`dashboard/README.md`](dashboard/README.md) y [`powerbi/README.md`](powerbi/README.md): consumo de los marts
- [`DATA_NOTICE.md`](DATA_NOTICE.md): fuente, atribución y SHA-256 de los datos

## Desarrollo agéntico

El código, la ejecución y la documentación los ha producido un agente de IA (Claude Code) guiado
por una especificación de Spec Kit (constitución, especificación, plan y 102 tareas), fase a fase,
con una rama y un PR por fase. El autor, Emmanuel Grande Sierra, definió el alcance, las reglas y la
decisión de publicar los datos, y revisó la especificación y los resultados. Los artefactos internos
del agente no se incluyen en el repositorio; su resumen está en
[`docs/RESUMEN_ESPECIFICACION.md`](docs/RESUMEN_ESPECIFICACION.md).
