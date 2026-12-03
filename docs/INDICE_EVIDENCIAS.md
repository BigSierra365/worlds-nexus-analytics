Estado: Parcialmente acreditado — estado final de la entrega (2026-12-03); B.1, F.5, H.3, H.4 y #18 con límites

# Índice de evidencias — Práctica 17 (DP-750)

Fuente: enunciado *Práctica 17 - Proyecto Final DP-750*, puntos 1–19. Cada fila indica **Estado**, **Evidencia** (ruta en el repositorio) y **Límite**. Las filas de bloque se citan como `A.1`, `A.2`… según su orden dentro del bloque.
Estados permitidos: `Acreditado` · `Parcialmente acreditado` · `No demostrado` · `Pendiente`. Columna **Límite** obligatoria si no es Acreditado o si la evidencia tiene alcance reducido.

## Puntos generales

| # | Punto del enunciado | Cómo se cubre en Worlds Nexus | Fase | Estado | Evidencia | Límite |
|---|---|---|---|---|---|---|
| 1 | Escenario: caso de negocio pequeño, datos reales/públicos/sintéticos; *data mart* con mínimo 3 marts | Analítica de Worlds de LoL 2020–2026 para analistas/casters; 4 marts | F05 | Acreditado | wn_gold.mart_* (4 marts); docs/evidencias/F05/gold_marts.md |  |
| 2 | Restricciones: Databricks previsto; sin secretos; costes y parada de recursos | `DECISIONES_ENTORNO.md` + `COMPARATIVA.md`; `.env` ignorado; procedimiento de parada (`docker compose stop`) | F01, F11 | Acreditado | docs/DECISIONES_ENTORNO.md; docs/COMPARATIVA.md; docs/OPERACION.md; .gitignore (.env) | LIM-04 |
| 3 | Al menos un bloque A–H con requisitos y pruebas | Se implementan A–H (tabla siguiente) | todas | Acreditado | Bloques A–H: docs/fases/; README (tabla DP-750) | B y H parciales |
| 11 | Diagrama de arquitectura coherente con lo implementado | `docs/arquitectura.png` (+ mermaid en README) | F11 | Acreditado | docs/arquitectura.png; docs/arquitectura.mmd; README (mermaid) |  |
| 12 | Todo en GitHub con estructura orientativa | Repo público `worlds-nexus-analytics` (estructura en README) | F00 | Acreditado | README.md; docs/assets/screenshots/f11-02-github-prs.png | - |
| 13 | README: Descripción, Arquitectura, Tecnologías, Instalación y configuración, Datos y modelo, Ejemplos de ejecución, Conclusiones | `README.md` con esas 7 secciones exactas | F11 | Acreditado | README.md (7 secciones + Resultados acreditados + Documentación) |  |
| 14 | PDF: portada, objetivo, caso y fuentes, arquitectura, modelo, bloques, fragmentos, calidad/seguridad/automatización/optimización, capturas, problemas y soluciones, conclusiones | `docs/proyecto.md` → `docs/proyecto.pdf` (11 secciones) | F11 | Acreditado | docs/proyecto.pdf (fuente docs/proyecto.md, 11 secciones) |  |
| 15 | Presentación 8 slides (título y objetivo, problema, arquitectura, fuentes/tablas/procesamiento, funcionalidades DP-750, demostración, resultados y validaciones, conclusiones) | `presentation/worlds-nexus-dp750.pptx`; demo en directo o capturas | F11 | Acreditado | presentation/worlds-nexus-dp750.pptx (8 diapositivas); docs/DEMOSTRACION.md | Maquetación no revisada renderizada |
| 16 | Entregables: repo, README, PDF, PPTX, código y evidencias (notebooks, SQL/PySpark, datos de ejemplo, capturas, pruebas, instrucciones de config) | Checklist de entrega en `docs/INDICE_EVIDENCIAS.md` | F11 | Acreditado | Repo, README, PDF, PPTX, notebooks 00–07, sql/, data/sample/, capturas, tests, docs/OPERACION.md | Faltan PDF, PPTX, notebooks y capturas (F11) |
| 17 | Niveles: objetivo Nivel 3 (orquestación, monitorización, errores, seguridad, pruebas automatizadas, optimización demostrada) | Suma de F04–F10 | todas | Parcialmente acreditado | docs/fases/F04–F09 (orquestación, monitorización, errores, seguridad, pruebas, optimización) | Seguridad sin permisos efectivos; reproducción limpia pendiente |
| 18 | Demostrar que funciona: código→ejecución→resultado→validación; datos de ejemplo; antes/después; incremental; historial de jobs; pruebas ante entradas incorrectas; limitaciones | Notebooks ejecutados con salidas, `docs/evidencias/`, `PRUEBA_REPRODUCIBLE.md` | todas | Parcialmente acreditado | Notebooks ejecutados; docs/evidencias/; antes/después (F06, F09); historial (F07); entradas incorrectas (F04, F06, F07) | Reproducción en otro equipo no probada (F10) |
| 1 (consumo) | *Data mart* consumible por usuarios de negocio | Dashboard Streamlit + Plotly de 5 pestañas sobre los marts; paquete Power BI | F12 | Parcialmente acreditado | docs/fases/F12/VALIDATION.md; docs/evidencias/F12/; f12-01…f12-05; dashboard/; powerbi/ | Lee una exportación CSV, no Delta en vivo; `.pbix` pendiente del autor |
| 19 | Correspondencia con áreas DP-750 (A 15–20 %, B 15–20 %, C/D/E 30–35 %, F/G/H 30–35 %) | Tabla de correspondencia en README y PDF | F11 | Acreditado | README (Correspondencia DP-750); docs/proyecto.pdf §6 |  |

## Bloques A–H (puntos 3–10)

| Bloque | Requisito esencial del enunciado | Implementación | Fase | Estado | Evidencia | Límite |
|---|---|---|---|---|---|---|
| A | Cómputo justificado | Spark Standalone 1 master + 3 workers; recursos por app; comparación con SQL warehouse/serverless/job compute | F01 | Acreditado | notebooks/00_entorno.ipynb; docs/evidencias/F01/; docs/DECISIONES_ENTORNO.md; docs/COMPARATIVA.md; f01-01-master-ui.png | Workers en contenedores, no máquinas físicas |
| A | Catálogos, esquemas y tablas; convenciones; ≥1 tabla y vista; managed vs external | `wn_bronze/silver/gold/ops`; bronze externa, resto managed; `vw_*` | F02 | Acreditado | sql/01_catalogo_y_tablas.sql; docs/evidencias/F02/; docs/ARQUITECTURA.md | Hive ≠ Unity Catalog |
| A | Mostrar qué se creó, cómo se accede y por qué | `SHOW DATABASES/TABLES`, `DESCRIBE EXTENDED` guardados | F02 | Acreditado | docs/evidencias/F02/show_catalogo.md; describe_extended_*.md; docs/ARQUITECTURA.md |  |
| B | ≥2 medidas de seguridad/gobierno con demostración verificable | (1) vistas restringidas por rol (columnas/filas); (2) `COMMENT` en tablas y columnas; (3) `TBLPROPERTIES` owner/etiquetas/clasificación; (4) tabla de linaje; (5) intento real de `GRANT` con error capturado | F08 | Parcialmente acreditado | notebooks/06_seguridad_gobierno.ipynb; sql/03_seguridad.sql; docs/evidencias/F08/; docs/CALIDAD_Y_SEGURIDAD.md | LIM-03: una sola identidad; sin permisos efectivos |
| C | Fuente identificable; carga con notebooks PySpark/SQL | 14 CSV; `notebooks/01_ingesta_bronze.ipynb` | F03 | Acreditado | notebooks/01_ingesta_bronze.ipynb; docs/evidencias/F03/ingesta_bronze.md |  |
| C | Tipos, nulos y duplicados | Esquema explícito, parseo de %, vacíos → null, R1 | F04 | Acreditado | notebooks/02_silver_calidad.ipynb; docs/evidencias/F04/ |  |
| C | ≥2 transformaciones significativas | Normalización %, derivación de año/región, joins con dims, agregaciones por rol/región, Wilson | F04–F05 | Acreditado | docs/fases/F04/TECNICA.md; src/worlds_nexus/gold.py; docs/evidencias/F05/ | Agregaciones y Wilson en F05 |
| C | Escritura Delta | Todas las capas | F03–F05 | Acreditado | bronze/silver/gold/ops Delta (F03–F05) | - |
| C | Consultas origen vs resultado | Recuentos y sumas CSV ↔ bronze ↔ silver ↔ gold | F05 | Acreditado | notebooks/04_consultas_origen_resultado.ipynb; sql/02_consultas.sql; docs/evidencias/F05/reconciliacion.md |  |
| C | Explicar 5 puntos (procedencia, errores, transformaciones, estructura final, comprobación) | `docs/fases/F04/TECNICA.md` + README | F04 | Acreditado | docs/fases/F04/TECNICA.md |  |
| D | Delta + MERGE + segunda carga + deduplicación + claves | Carga 1: 2020–2025; Carga 2: 2026 + fichero corregido + fichero duplicado | F06 | Acreditado | notebooks/05_carga_incremental.ipynb; docs/evidencias/F06/carga_incremental.md | Segunda carga preparada |
| D | Modelado dimensional; Medallion; historial | dims/facts/marts; `DESCRIBE HISTORY`; `VERSION AS OF` | F05–F06 | Acreditado | docs/ARQUITECTURA.md; docs/evidencias/F05/; docs/evidencias/F06/ (DESCRIBE HISTORY, VERSION AS OF) | Historial de segunda carga en F06 |
| D | Demostrar segunda carga y cómo evita duplicados/pérdidas | Tabla antes/después con métricas MERGE (inserted/updated) | F06 | Acreditado | docs/fases/F06/VALIDATION.md (antes/después, métricas MERGE) | Segunda carga preparada |
| E | ≥2 reglas documentadas y qué ocurre al incumplirlas | R1–R8; fichero sucio de prueba → cuarentena / parada | F04, F06 | Acreditado | docs/CALIDAD_Y_SEGURIDAD.md; docs/evidencias/F04/; docs/evidencias/F06/ | Casos construidos |
| E | Separación válidos/rechazados; métricas; pruebas automáticas; schema drift | `cuarentena`, `calidad_metricas`, pytest, R8 | F04 | Acreditado | wn_silver.cuarentena/calidad_metricas; tests/test_calidad.py; docs/evidencias/F04/ |  |
| F | Tareas y orden | `run_pipeline.py` + `jobs/configuracion.md` (DAG) | F07 | Acreditado | docs/fases/F07/VALIDATION.md; docs/evidencias/F07/; jobs/configuracion.md | No es Lakeflow Jobs |
| F | Ejecución completa y resultado | Run real con `wn_ops.pipeline_ejecuciones` | F07 | Acreditado | docs/fases/F07/VALIDATION.md; docs/evidencias/F07/; jobs/configuracion.md | No es Lakeflow Jobs |
| F | Error o entrada incorrecta | `--fallo-forzado` + fichero sucio; reintentos | F07 | Acreditado | docs/fases/F07/VALIDATION.md; docs/evidencias/F07/; jobs/configuracion.md | No es Lakeflow Jobs |
| F | Observar estado | Tabla de ejecuciones, logs, Spark UI (captura) | F07 | Acreditado | docs/fases/F07/VALIDATION.md; docs/evidencias/F07/; jobs/configuracion.md | No es Lakeflow Jobs |
| F | (valorado) disparador/programación/reintentos | Reintentos implementados; programación documentada (Programador de tareas / bucle) | F07 | Parcialmente acreditado | docs/evidencias/F07/run_reintento.md; jobs/configuracion.md | Reintentos ejecutados; programación solo documentada |
| G | Estado inicial: tiempo, plan, operaciones costosas, tamaño | `explain("formatted")`, métricas Spark UI/REST, tiempos | F09 | Acreditado | notebooks/07_optimizacion.ipynb; docs/evidencias/F09/optimizacion.md | Volumen pequeño: mejora pequeña, observación |
| G | Mejora justificada y comparación antes/después | Poda de columnas, broadcast de dims, `shuffle.partitions`, `OPTIMIZE`/`ZORDER` | F09 | Acreditado | notebooks/07_optimizacion.ipynb; docs/evidencias/F09/optimizacion.md | Volumen pequeño: mejora pequeña, observación |
| G | No `VACUUM` sin entender retención | Explicación; no se ejecuta con < 168 h | F09 | Acreditado | notebooks/07_optimizacion.ipynb; docs/evidencias/F09/optimizacion.md | Volumen pequeño: mejora pequeña, observación |
| H | Git/GitHub, ramas y PR | Rama por fase, PR squash | todas | Acreditado | 11 PR (uno por fase), squash; f11-02-github-prs.png | - |
| H | Código reutilizable, config separada, parámetros | `src/`, `config/`, `--dataset`, `--anios` | F00, F07 | Acreditado | config/pipeline.yaml; src/worlds_nexus/; jobs/configuracion.md (parámetros CLI) | Parámetros CLI del pipeline en F07 |
| H | Pruebas unitarias/integración/e2e | pytest (sin Spark + Spark) + CI | F04, F10 | Parcialmente acreditado | tests/ (39 tests: unitarios, Spark e2e); CI ruff + pytest sin Spark | Job Spark del CI no activado (F10) |
| H | Reproducir parte significativa desde el repo + config manual | `PRUEBA_REPRODUCIBLE.md`; ejecución limpia desde `git archive` con `data/sample`; `verify.py` | F10 | No demostrado | docs/PRUEBA_REPRODUCIBLE.md (protocolo) | F10 no ejecutada antes de la congelación (07:30) |
