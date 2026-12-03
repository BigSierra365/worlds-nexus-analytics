# Dashboard Worlds Nexus (Streamlit + Plotly)

Panel de solo lectura sobre los marts Gold. No usa Spark: lee los CSV de `dashboard/data/`, que genera `scripts/exportar_gold.py` a partir de `spark_catalog.wn_gold`. pandas solo se usa aquí para filtrar y pintar datos Gold ya agregados.

## Pestañas

| Pestaña | Contenido | Tabla de origen |
|---|---|---|
| Resumen | Indicadores (ediciones, partidas, equipos, campeones), partidas por edición, campeones distintos por edición | `dim_anio`, `dim_equipo`, `mart_campeon_anio` |
| Equipos | Winrate por equipo con intervalo de Wilson al 95 %; diferencia de oro a los 15 min frente al winrate | `mart_equipo_anio` |
| Campeones | Top 15 por presencia (picks + bans); winrate por campeón y rol con intervalo de Wilson (aproximado: victorias estimadas) | `mart_campeon_anio` |
| Roles | Concentración del top 3 y KDA ponderado por rol y año; campeón más jugado por rol | `mart_rol_anio`, `dim_rol` |
| Regiones | Mapa de calor del winrate por región y año; winrate por región con intervalo de Wilson | `mart_region_anio` |

Todas las pestañas tienen un desplegable «Ver datos (tabla)» con las filas que se están pintando.

## Filtros

Están en la barra lateral y son comunes a todas las pestañas:

| Filtro | Se aplica a | Valor por defecto |
|---|---|---|
| Año | Equipos, Campeones, Roles (tabla) y Regiones (barras); en Resumen resalta la barra del año | 2026 |
| Región | Equipos y Regiones | Todas |
| Rol | Campeones y Roles | Todos |
| Partidas mínimas | Winrate de campeones | 5 |

Los indicadores del Resumen cubren siempre las 7 ediciones. Si un filtro deja una vista sin filas, el panel muestra un aviso en lugar del gráfico.

## Diseño

- Tema oscuro en `.streamlit/config.toml` (fondo `#0A1428`, dorado `#C8AA6E`, texto `#F0E6D2`, acento cian `#0AC8B9`; menú de desarrollo oculto). Streamlit solo lo lee si el panel se lanza desde la raíz del repositorio.
- CSS propio en `aplicar_estilo()`: Cinzel para los títulos e Inter para el texto (Google Fonts; sin red se usan las fuentes del sistema), tarjetas con borde dorado tenue y ajustes para pantallas de menos de 640 px.
- Plantilla Plotly común (`worlds_nexus`, aplicada con `estilo_figura()`): fondo transparente, rejilla tenue, títulos alineados a la izquierda y etiquetas de valor. Las marcas de datos usan los tonos dorado, cian, azul, rojo y lila con la luminosidad ajustada para superar el validador de paletas sobre el fondo oscuro (`#BA9649`, `#00B5A6`, `#3C8DFF`, `#E84057`, `#A185F3`).
- Mapa de calor con escala continua azul noche → cian → dorado; cada valor va sobre una pastilla oscura para mantener un contraste AA en cualquier celda.
- Diseño original: no se usa material de Riot Games (logos, trofeo, ilustraciones, iconos de campeones ni tipografías propias). Los símbolos de las tarjetas son caracteres Unicode.

## Ejecución

```bash
# 1) Exportar Gold (dentro del clúster; una sola sesión Spark, que se cierra al terminar)
docker exec -w /opt/proyecto -e PYTHONPATH=/opt/proyecto/src nexus-jupyter python3 scripts/exportar_gold.py --dataset real

# 2) Lanzar el panel en el host (sin Spark)
uv run --no-project --python 3.12 --with-requirements dashboard/requirements.txt \
    streamlit run dashboard/app.py --server.port 8501   # desde la raíz del repositorio
# o bien: pip install -r dashboard/requirements.txt && streamlit run dashboard/app.py
```

Abre http://localhost:8501.

## Límites

- Lee una instantánea en CSV (ver `data/manifiesto.json`: fecha, filas y SHA-256). Si se vuelve a ejecutar el pipeline, hay que repetir la exportación.
- Las victorias de campeón son estimadas (partidas × winrate del CSV agregado de origen; LIM-01).
- Con pocas partidas, los intervalos de Wilson son anchos: el orden por el límite inferior penaliza las muestras pequeñas a propósito.

Evidencia de la verificación: `docs/evidencias/F12/dashboard_playwright.md`.
