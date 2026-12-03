# F12 — Validación: dashboard (Streamlit + Plotly) y paquete Power BI

Estado: Acreditado — exportación, dashboard Streamlit y proyecto Power BI verificados; capturas del informe Power BI pendientes

## Alcance

Capa de consumo sobre los marts Gold:

1. `scripts/exportar_gold.py`: exporta las 10 tablas de `spark_catalog.wn_gold` a CSV, con un manifiesto de filas y SHA-256.
2. `dashboard/app.py`: panel Streamlit con gráficos Plotly en 5 pestañas (Resumen, Equipos, Campeones, Roles, Regiones).
3. `powerbi/`: datos, consultas Power Query, medidas DAX, tema y guía para construir `worlds_nexus.pbix`.

Este trabajo amplía la entrega con la visualización de los marts (punto 1 del enunciado: *data mart* consumible) y con las capturas de resultados (puntos 16 y 18). No cambia ninguna tabla, pipeline ni notebook. Solo añade ficheros nuevos en `dashboard/`, `powerbi/` y `scripts/exportar_gold.py`.

## Entorno

- Fecha: 2026-12-03, de 08:07 a 08:17 (Europe/Madrid). Commit base `4073d02`, rama `001-f12-dashboard`.
- Clúster: `nexus-master`, `nexus-worker-1..3` y `nexus-jupyter` en estado `Up` (`docker compose ps`). Spark 4.1.4 y Delta 4.3.0 (imagen sin cambios).
- Dataset: `real` (catálogo `wn_gold`).
- Dashboard: en el host, con Python 3.12 gestionado por `uv`; streamlit 1.68.0, plotly 7.2.0 y pandas 3.1.2. Sin Spark.

## Comandos ejecutados

```bash
# Exportación (una sola sesión Spark; antes y después: activeapps [] en el master)
docker exec -w /opt/proyecto -e PYTHONPATH=/opt/proyecto/src nexus-jupyter python3 scripts/exportar_gold.py --dataset real
# Dashboard
uv run --no-project --python 3.12 --with-requirements dashboard/requirements.txt streamlit run dashboard/app.py --server.port 8501 --server.headless true
# Lint de los ficheros nuevos
uvx ruff check dashboard scripts/exportar_gold.py && uvx ruff format --check dashboard scripts/exportar_gold.py
```

La verificación visual se hizo con Playwright (MCP) sobre http://localhost:8501. El script y su salida están en la evidencia.

## Resultados observados

| Medida | Valor |
|---|---|
| Tablas exportadas | 10 (4 dimensiones, 2 hechos y 4 marts) |
| Filas Spark = filas CSV | Sí, en las 10 (p. ej. `mart_campeon_anio` 708 = 708; `mart_region_anio` 43 = 43) |
| Código de salida de la exportación | 0 (`EXPORTACION GOLD: OK (10 tablas)`) |
| Copias en `dashboard/data` y `powerbi/datos` | Idénticas (`sha256sum` + `diff`) |
| Pestañas del dashboard que se pintan | 5 de 5, con 2 gráficos Plotly y 1 vista en tabla en cada una |
| Excepciones de Streamlit / errores de consola | 0 / 0 |
| Fórmula de Wilson del DAX frente al mart | LCK 2020 (23/35): 0,4915–0,7917 con la fórmula del DAX, igual que `mart_region_anio` (cálculo en Python con la misma expresión) |

## Comprobaciones

| Comprobación | Esperado | Obtenido | Resultado |
|---|---|---|---|
| Sesión Spark única y cerrada | `spark.stop()`; ninguna app activa al terminar | `Sesión Spark cerrada (spark.stop()).`; `activeapps []` | OK |
| Recuentos de la exportación | Spark = CSV | 10 de 10 iguales | OK |
| 5 pestañas verificadas con Playwright antes de las 09:30 | 5 | 5 (08:13 y 08:16) | OK |
| Presencia de campeón ≤ 100 % | Sin apilamientos | Corregido; máximo ≈ 85 % en 2026 | OK tras la corrección |
| Paleta categórica (Roles) | Supera el validador | PASS, con aviso de contraste resuelto con una vista en tabla | OK |
| Informe Power BI | Proyecto que abre y devuelve los valores de control | `.pbip` de 6 páginas; tras actualizar: 7 / 556 / 43 / 156 y LCK 2020 65,7 % (49,2–79,2 %) | OK (`docs/evidencias/FDASH/powerbi_refresco.md`) |

## Incidencias

- **Presencia de campeón apilada por encima del 100 %** (defecto del dashboard, detectado en la revisión visual y corregido antes de confirmar el código). El grano de `mart_campeon_anio` es (anio, campeon, rol) y `pct_presencia` se repite en cada rol. Detalle en `docs/evidencias/F12/dashboard_playwright.md`, incidencia 1. La medida DAX `Presencia (%)` usa `MAX` por la misma razón.
- **Rutas `/opt/...` reescritas por Git Bash.** El primer `docker exec` falló con `OCI runtime exec failed: exec failed: Cwd must be an absolute path`, porque Git Bash convierte las rutas POSIX. Se resolvió con `MSYS_NO_PATHCONV=1`. Con PowerShell no ocurre.
- **Temporización de los clics en Playwright.** Alguna pestaña necesitó más de un clic para quedar seleccionada. No se asoció a ningún error de la app (ver evidencia).

## Límites

Esta validación demuestra que las tablas Gold se pueden consumir fuera de Spark con el mismo número de filas, y que el panel de 5 pestañas funciona con los filtros por defecto. No demuestra:

- que todas las combinaciones de filtros funcionen;
- un despliegue en un servidor;
- la conexión en vivo a Delta: tanto el panel como Power BI leen una instantánea en CSV;
- el aspecto final del informe Power BI con datos: las capturas de sus 6 páginas están pendientes.

En Databricks, el equivalente sería un dashboard de Databricks SQL o Power BI conectado al SQL warehouse.

## Documentación actualizada

- `docs/proyecto.md` y `docs/proyecto.pdf`: subsección «Consumo: dashboard y Power BI» en el §8 y una captura en el §9. Se mantienen las 11 secciones. PDF regenerado con xhtml2pdf (0 errores): 7 páginas, con Arial y Consolas incrustadas. Se revisaron visualmente las páginas 3 y 6.
- `presentation/worlds-nexus-dp750.pptx`: nueva diapositiva «Dashboard» (la 8.ª, antes de Conclusiones), con notas del ponente. Antes de regenerar el deck se comprobó que el texto de las 8 diapositivas existentes coincidía con el del generador de F11. `validate.py` de la skill de PPTX: `All validations PASSED!`. No se pudo renderizar el deck, porque en este equipo no hay LibreOffice ni PowerPoint. Como sustituto se hizo una comprobación geométrica: todas las formas caben en la diapositiva, el texto (0,6–6,2") y la imagen (6,4–12,9") no se solapan, y la altura estimada del texto es de 3,5" sobre 6,1" disponibles. Es el mismo límite que se declaró en F11.
- README, `docs/EVIDENCIAS_ROADMAP.md`, `docs/DECISIONES.md` (D-19), `docs/INDICE_EVIDENCIAS.md`, `docs/DEMOSTRACION.md` (paso 8b) y `docs/assets/screenshots/INVENTARIO.md`.

## Evidencias

- `docs/evidencias/F12/exportacion_gold.md` — salida literal de la exportación y tabla de recuentos y SHA-256.
- `docs/evidencias/F12/dashboard_playwright.md` — recorrido de Playwright, salidas literales e incidencias.
- `docs/assets/screenshots/f12-01-dashboard-resumen.png` … `f12-05-dashboard-regiones.png`.
- `dashboard/data/manifiesto.json` y `powerbi/datos/manifiesto.json`.
- `powerbi/README.md` — guía de construcción y comprobación sugerida del informe.
