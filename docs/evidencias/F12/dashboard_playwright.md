Estado: Acreditado — dashboard arrancado y recorrido con Playwright por el agente (Observado)

# F12 — Verificación del dashboard Streamlit (5 pestañas) con Playwright

- Arranque (host, sin Spark; desde la raíz del repo):
  `uv run --no-project --python 3.12 --with-requirements dashboard/requirements.txt streamlit run dashboard/app.py --server.port 8501 --server.headless true --browser.gatherUsageStats false`
- Versiones instaladas por `uv`: streamlit 1.68.0 · plotly 7.2.0 · pandas 3.1.2 (Python 3.12)
- URL verificada: http://localhost:8501/
- Fecha y hora de las verificaciones: 2026-12-03 08:13 y 08:16 (Europe/Madrid); `2026-12-03T07:13:42.384Z` y `2026-12-03T07:16:08.238Z` según el navegador
- Datos: `dashboard/data/*.csv` de la exportación de las 08:08 (ver [exportacion_gold.md](exportacion_gold.md))
- Categoría: Observado

## Método

Script de Playwright (MCP) con ventana de 1440 × 2600 px. Para cada pestaña: clic en el `role="tab"`, espera de 3 s, comprobación de `aria-selected="true"`, recuento de gráficos Plotly (`.js-plotly-plot`) y de sus títulos dentro del panel de esa pestaña (`aria-controls`), recuento de excepciones de Streamlit (`data-testid="stException"`), captura de pantalla y registro de los errores de la consola del navegador.

## Resultado literal (ejecución de las 08:13)

```text
{"fecha":"2026-12-03T07:13:42.384Z","url":"http://localhost:8501/","out":[
 {"pestaña":"Resumen","seleccionada":"true","clics":1,"graficos":2,"titulos":["Partidas por edición","Campeones distintos jugados por edición"],"excepciones":0,"maxBarraH":null,"captura":"docs/assets/screenshots/f12-01-dashboard-resumen.png"},
 {"pestaña":"Equipos","seleccionada":"true","clics":1,"graficos":2,"titulos":["Winrate por equipo — 2026 (orden: límite inferior de Wilson; barra gris = IC 95 %)","Diferencia de oro al minuto 15 vs winrate — 2026"],"excepciones":0,"maxBarraH":null,"captura":"docs/assets/screenshots/f12-02-dashboard-equipos.png"},
 {"pestaña":"Campeones","seleccionada":"true","clics":1,"graficos":2,"titulos":["Top 15 por presencia (picks + bans) — 2026","Winrate por campeón y rol, ≥ 5 partidas — 2026 (orden: límite inferior de Wilson; barra gris = IC 95 %)"],"excepciones":0,"maxBarraH":null,"captura":"docs/assets/screenshots/f12-03-dashboard-campeones.png"},
 {"pestaña":"Roles","seleccionada":"true","clics":1,"graficos":2,"titulos":["Concentración: % de picks de los 3 campeones más jugados","KDA medio ponderado por partidas"],"excepciones":0,"maxBarraH":null,"captura":"docs/assets/screenshots/f12-04-dashboard-roles.png"},
 {"pestaña":"Regiones","seleccionada":"true","clics":1,"graficos":2,"titulos":["Winrate por región y año (vacío = la región no participó)","Winrate por región — 2026 (orden: límite inferior de Wilson; barra gris = IC 95 %)"],"excepciones":0,"maxBarraH":null,"captura":"docs/assets/screenshots/f12-05-dashboard-regiones.png"}
],"erroresConsola":[]}
```

`maxBarraH` era una sonda para leer el valor máximo de las barras desde el objeto Plotly. Devolvió `null` en todas las pestañas porque la sonda no pudo leer los datos del gráfico. **No es una comprobación válida.** La ausencia de barras por encima del 100 % se comprobó mirando la captura `f12-03`.

## Re-verificación de las 08:16 (tras añadir la vista en tabla a Roles)

La paleta categórica de la pestaña Roles (5 colores) pasó el validador de paleta de la skill dataviz con un aviso: contraste por debajo de 3:1 en 4 de los 5 colores. Ese aviso obliga a ofrecer una vista en tabla, así que se añadió el desplegable «Ver datos (tabla)» con las series de los dos gráficos de líneas y se repitió el recorrido. Las capturas `f12-0*.png` corresponden a esta ejecución; después se recortó solo el margen blanco inferior para el PDF y el PPTX, sin modificar el contenido.

```text
{"fecha":"2026-12-03T07:16:08.238Z","out":[{"pestaña":"Resumen","seleccionada":"true","clics":1,"graficos":2,"vistasTabla":1,"excepciones":0},{"pestaña":"Equipos","seleccionada":"true","clics":1,"graficos":2,"vistasTabla":1,"excepciones":0},{"pestaña":"Campeones","seleccionada":"true","clics":1,"graficos":2,"vistasTabla":1,"excepciones":0},{"pestaña":"Roles","seleccionada":"true","clics":1,"graficos":2,"vistasTabla":1,"excepciones":0},{"pestaña":"Regiones","seleccionada":"true","clics":3,"graficos":2,"vistasTabla":1,"excepciones":0}],"erroresConsola":[]}
```

## Comprobaciones

| Comprobación | Esperado | Obtenido | Resultado |
|---|---|---|---|
| Pestañas presentes | 5 (Resumen, Equipos, Campeones, Roles, Regiones) | 5 | OK |
| Cada pestaña se selecciona al hacer clic | `aria-selected="true"` | 5 de 5 (a las 08:16, Regiones necesitó 3 clics; las demás, 1) | OK, con la nota de temporización |
| Vista en tabla por pestaña | 1 | 1 en cada pestaña (08:16) | OK |
| Gráficos Plotly por pestaña | ≥ 1 | 2 en cada pestaña | OK |
| Excepciones de Streamlit | 0 | 0 | OK |
| Errores en la consola del navegador | 0 | 0 | OK |
| Presencia de campeón ≤ 100 % | sin barras apiladas | 15 campeones distintos, máximo ≈ 85 % (captura f12-03) | OK tras la corrección |

## Incidencias durante la verificación

1. **Presencia de campeón apilada por encima del 100 % (defecto del dashboard, corregido).** En la primera versión, la pestaña Campeones mostraba a Cassiopeia y Jayce con barras de ≈ 140 % y ≈ 108 %. Causa (confirmada): `mart_campeon_anio` tiene grano (anio, campeon, rol) y `pct_presencia` es un dato del campeón, que se repite en cada rol (`2026,Cassiopeia,medio,…,0.6970,…` y `2026,Cassiopeia,tirador,…,0.6970,…`). Plotly apiló las dos filas. Solución: el gráfico de presencia agrupa por campeón (máximo de `pct_presencia` y de `pct_ban`, suma de partidas, lista de roles en el tooltip). El gráfico de winrate etiqueta cada barra como «campeón (rol)». El mart no se ha modificado.
2. **Primer script de verificación poco fiable (no era un fallo de la app).** El primer recorrido localizaba el panel con `[role="tabpanel"]:visible` y asoció títulos a la pestaña equivocada. En el segundo, la pestaña Campeones no quedó seleccionada tras un único clic. Se rehízo el script: identifica el panel por `aria-controls` y reintenta el clic hasta 3 veces. A las 08:13 bastó un clic en cada pestaña; a las 08:16, Regiones necesitó 3. Hipótesis (no confirmada): el clic llega mientras Streamlit todavía está repintando la pestaña anterior. No se observó ningún error asociado.
3. Aviso de Streamlit 1.68 sobre `use_container_width` (obsoleto): se sustituyó por `width="stretch"` antes de la verificación final.

## Límites

Esto demuestra que la aplicación arranca con los CSV exportados y que sus 5 pestañas se pintan sin errores, con los filtros por defecto (año 2026, todas las regiones, todos los roles, 5 partidas mínimas). No demuestra:

- que cada combinación de filtros funcione: solo se probaron los valores por defecto;
- el rendimiento con más datos;
- un despliegue en un servidor: se ejecutó en local, en el host.

El dashboard lee una instantánea en CSV, no las tablas Delta en vivo.
