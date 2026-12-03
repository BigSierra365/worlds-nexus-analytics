Estado: Acreditado — guion basado en comandos ya ejecutados; plan B con capturas inventariadas

# Guion de la demostración (≈ 9 minutos)

Preparación (antes de la presentación): clúster arrancado (`docker compose ps`), 0 aplicaciones en
:8080, navegador con :8080, JupyterLab, el dashboard (:8501) y el repositorio en GitHub abiertos.

| # | Qué enseñar | Comando o pantalla | Resultado esperado | Plan B (captura) |
|---|---|---|---|---|
| 1 | Clúster y recursos | http://localhost:8080 | 3 workers vivos, 0 aplicaciones | `f01-01-master-ui.png` |
| 2 | Datos de origen | `DATA_NOTICE.md` | 14 CSV con SHA-256 | — |
| 3 | Pipeline completo | `run_pipeline --dataset sample --pausa-ui 60` | 5 tareas ok, `Verificación: ... 0 KO`, código 0 | `docs/evidencias/F07/run_ok.md` |
| 4 | Spark UI | http://localhost:4040 durante la pausa | jobs y 3 executors | `f07-01-*.png`, `f07-02-*.png` |
| 5 | Fallo y reintento | `--fallo-forzado construir_gold --reintentos 1` | intento 1 fallido, intento 2 ok | `run_reintento.md` |
| 6 | Entrada incorrecta | `--entrada data/lake/entrada/prueba_r8` | `PARADA R8`, código 2 | `run_entrada_incorrecta.md` |
| 7 | Carga incremental | notebook `05_carga_incremental.ipynb` en JupyterLab | antes/después, MERGE 16/1, time travel | `f11-01-jupyterlab-carga-incremental.png` |
| 8 | Marts y Wilson | `SELECT ... FROM wn_gold.mart_equipo_anio` | winrate, intervalo y partidas | figura `f05_winrate_region.png` |
| 8b | Dashboard | http://localhost:8501 (lanzado antes de empezar con `streamlit run dashboard/app.py`; ver `dashboard/README.md`) | 5 pestañas; Regiones: mapa de calor y winrate con Wilson | `f12-01…f12-05-dashboard-*.png` |
| 9 | Gobierno | notebook `06_seguridad_gobierno.ipynb` | vista caster 8 columnas/32 filas; GRANT rechazado | `docs/evidencias/F08/seguridad_gobierno.md` |
| 10 | Trabajo en GitHub | PR y Actions | 11 PR fusionados, CI en verde | `f11-02-github-prs.png`, `f11-03-github-actions.png` |

Comando base: `docker exec -w /opt/proyecto -e PYTHONPATH=/opt/proyecto/src nexus-jupyter python3 -m worlds_nexus.run_pipeline --config config/pipeline.yaml ...`

Si el clúster no arranca o va lento, se presenta con las capturas y las evidencias indicadas.
