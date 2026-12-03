# Dashboard Worlds Nexus (Streamlit + Plotly)

Panel de solo lectura sobre los marts Gold. No usa Spark: lee los CSV de `dashboard/data/`, que genera `scripts/exportar_gold.py` a partir de `spark_catalog.wn_gold`. pandas solo se usa aquí para filtrar y pintar datos Gold ya agregados.

## Pestañas

| Pestaña | Contenido | Tabla de origen |
|---|---|---|
| Resumen | Indicadores (ediciones, partidas, equipos, campeones), partidas por edición, campeones distintos por edición | `dim_anio`, `dim_equipo`, `mart_campeon_anio` |
| Equipos | Winrate por equipo con intervalo de Wilson al 95 %; diferencia de oro a los 15 min frente al winrate. Filtros: año y regiones | `mart_equipo_anio` |
| Campeones | Top 15 por presencia (picks + bans); winrate por campeón y rol con intervalo de Wilson. Filtros: año, rol y partidas mínimas | `mart_campeon_anio` |
| Roles | Concentración del top 3 y KDA ponderado por rol y año; campeón más jugado por rol | `mart_rol_anio`, `dim_rol` |
| Regiones | Mapa de calor del winrate por región y año; winrate por región con intervalo de Wilson | `mart_region_anio` |

Todas las pestañas tienen un desplegable «Ver datos (tabla)» con las filas que se están pintando.

## Ejecución

```bash
# 1) Exportar Gold (dentro del clúster; una sola sesión Spark, que se cierra al terminar)
docker exec -w /opt/proyecto -e PYTHONPATH=/opt/proyecto/src nexus-jupyter python3 scripts/exportar_gold.py --dataset real

# 2) Lanzar el panel en el host (sin Spark)
uv run --no-project --python 3.12 --with-requirements dashboard/requirements.txt \
    streamlit run dashboard/app.py --server.port 8501
# o bien: pip install -r dashboard/requirements.txt && streamlit run dashboard/app.py
```

Abre http://localhost:8501.

## Límites

- Lee una instantánea en CSV (ver `data/manifiesto.json`: fecha, filas y SHA-256). Si se vuelve a ejecutar el pipeline, hay que repetir la exportación.
- Las victorias de campeón son estimadas (partidas × winrate del CSV agregado de origen; LIM-01).
- Con pocas partidas, los intervalos de Wilson son anchos: el orden por el límite inferior penaliza las muestras pequeñas a propósito.

Evidencia de la verificación: `docs/evidencias/F12/dashboard_playwright.md`.
