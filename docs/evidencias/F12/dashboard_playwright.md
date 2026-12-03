Estado: Acreditado — dashboard arrancado y recorrido con Playwright por el agente (Observado), antes y después del rediseño visual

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

La paleta categórica de la pestaña Roles (5 colores) pasó el validador de paleta de la skill dataviz con un aviso: contraste por debajo de 3:1 en 4 de los 5 colores. Ese aviso obliga a ofrecer una vista en tabla, así que se añadió el desplegable «Ver datos (tabla)» con las series de los dos gráficos de líneas y se repitió el recorrido. Las capturas `f12-0*.png` de esta ejecución se usaron en el PDF y el PPTX de F12. En el repositorio se sustituyeron después por las del rediseño visual (sección siguiente).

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

## Límites (verificación de las 08:13 y 08:16)

Esto demuestra que la aplicación arranca con los CSV exportados y que sus 5 pestañas se pintan sin errores, con los filtros por defecto (año 2026, todas las regiones, todos los roles, 5 partidas mínimas). No demuestra:

- que cada combinación de filtros funcione: solo se probaron los valores por defecto;
- el rendimiento con más datos;
- un despliegue en un servidor: se ejecutó en local, en el host.

El dashboard lee una instantánea en CSV, no las tablas Delta en vivo.

## Rediseño visual (rama `feat/dashboard-diseno`, 2026-12-03 09:45–10:00)

Cambio solo de presentación: tema oscuro (`.streamlit/config.toml`), CSS propio, cabecera, tarjetas de indicadores, filtros globales en la barra lateral, plantilla Plotly común, aviso de intervalo aproximado en Campeones, columnas en español en la tabla de Roles y pie de página. No cambian los CSV, los cálculos ni la agregación de presencia por campeón.

- Arranque: el mismo comando, desde la raíz del repositorio (para que se lea `.streamlit/config.toml`). Versiones: streamlit 1.68.0, plotly 7.2.0, pandas 3.1.2.
- Método: script de Playwright (MCP) en un contexto nuevo del navegador de 1440 × 2600 px y escala 1 (el contexto por defecto de la sesión tenía un zoom de 0,67). Para cada pestaña: clic con reintento, `aria-selected`, gráficos del panel (por `aria-controls`) con su título y su número de puntos leído de Plotly (`_fullData[i]._length`; en el mapa de calor, el número de filas), vistas en tabla, avisos de «sin datos» y excepciones. Después, un filtro de la barra lateral por pestaña y un caso con 0 filas. Los filtros son globales, así que cada uno se mantiene en las pestañas siguientes.
- Valores esperados, calculados con pandas sobre `dashboard/data/*.csv` antes de la ejecución: indicadores 7 / 556 / 43 / 156; 2026: 16 equipos, 15 campeones en el top de presencia, 53 filas campeón-rol con ≥ 5 partidas, 6 regiones; 2022 con LCK: 4 equipos y 1 región; 2022 con rol Medio: 15 en presencia y 8 en winrate; 9 regiones en el mapa de calor; LCL en 2026: 0 equipos.
- Categoría: Observado.

### Resultado literal: escritorio (ejecución de las 09:55, sobre la versión final de `app.py`)

```text
{"fecha":"2026-12-03T08:55:07.697Z","url":"http://localhost:8501/","kpisInicio":["Ediciones=7","Partidas (Main Event)=556","Equipos distintos=43","Campeones distintos=156"],"porDefecto":[{"pestaña":"Resumen","clics":1,"seleccionada":"true","graficos":[{"titulo":"Partidas por edición (resaltado: 2026)","puntos":[7]},{"titulo":"Campeones distintos jugados por edición","puntos":[7]}],"vistasTabla":2,"avisosSinDatos":0,"excepciones":0},{"pestaña":"Equipos","clics":1,"seleccionada":"true","graficos":[{"titulo":"Winrate por equipo — 2026","puntos":[16]},{"titulo":"Diferencia de oro al minuto 15 frente al winrate — 2026","puntos":[16]}],"vistasTabla":2,"avisosSinDatos":0,"excepciones":0},{"pestaña":"Campeones","clics":1,"seleccionada":"true","graficos":[{"titulo":"Top 15 por presencia (picks + bans) — 2026","puntos":[15]},{"titulo":"Winrate por campeón y rol, ≥ 5 partidas — 2026","puntos":[53]}],"vistasTabla":2,"avisosSinDatos":0,"excepciones":0},{"pestaña":"Roles","clics":1,"seleccionada":"true","graficos":[{"titulo":"Concentración: % de picks de los 3 campeones más jugados","puntos":[7,7,7,7,7]},{"titulo":"KDA medio ponderado por partidas","puntos":[7,7,7,7,7]}],"vistasTabla":3,"avisosSinDatos":0,"excepciones":0},{"pestaña":"Regiones","clics":1,"seleccionada":"true","graficos":[{"titulo":"Winrate por región y año (vacío = la región no participó)","puntos":["filas=9"]},{"titulo":"Winrate por región — 2026","puntos":[6]}],"vistasTabla":2,"avisosSinDatos":0,"excepciones":0}],"filtros":[{"pestaña":"Resumen","filtro":"Año = 2022","kpis":["Ediciones=7","Partidas (Main Event)=556","Equipos distintos=43","Campeones distintos=156"],"seleccionada":"true","graficos":[{"titulo":"Partidas por edición (resaltado: 2022)","puntos":[7]},{"titulo":"Campeones distintos jugados por edición","puntos":[7]}],"vistasTabla":2,"avisosSinDatos":0,"excepciones":0},{"pestaña":"Equipos","filtro":"Año = 2022, Región = LCK","seleccionada":"true","graficos":[{"titulo":"Winrate por equipo — 2022","puntos":[4]},{"titulo":"Diferencia de oro al minuto 15 frente al winrate — 2022","puntos":[4]}],"vistasTabla":2,"avisosSinDatos":0,"excepciones":0},{"pestaña":"Campeones","filtro":"Año = 2022, Rol = Medio","seleccionada":"true","graficos":[{"titulo":"Top 15 por presencia (picks + bans) — 2022","puntos":[15]},{"titulo":"Winrate por campeón y rol, ≥ 5 partidas — 2022","puntos":[8]}],"vistasTabla":2,"avisosSinDatos":0,"excepciones":0},{"pestaña":"Roles","filtro":"Rol = Medio (global)","seleccionada":"true","graficos":[{"titulo":"Concentración: % de picks de los 3 campeones más jugados","puntos":[7]},{"titulo":"KDA medio ponderado por partidas","puntos":[7]}],"vistasTabla":3,"avisosSinDatos":0,"excepciones":0},{"pestaña":"Regiones","filtro":"Región = LCK (global), Año = 2022","seleccionada":"true","graficos":[{"titulo":"Winrate por región y año (vacío = la región no participó)","puntos":["filas=1"]},{"titulo":"Winrate por región — 2022","puntos":[1]}],"vistasTabla":2,"avisosSinDatos":0,"excepciones":0},{"pestaña":"Equipos","filtro":"Año = 2026, Región = LCL (0 filas)","seleccionada":"true","graficos":[],"vistasTabla":0,"avisosSinDatos":1,"excepciones":0,"mensaje":"filter_alt_off\n\nNo hay equipos en 2026 con los filtros actuales. Amplía la selección en la barra lateral."}],"kpisFin":["Ediciones=7","Partidas (Main Event)=556","Equipos distintos=43","Campeones distintos=156"],"erroresConsola":[]}
```

Una ejecución idéntica a las 09:53 dio el mismo resultado. Entre las dos solo cambió una regla CSS para pantallas de menos de 640 px (ocultar la barra de herramientas de Plotly). `filter_alt_off` es el nombre del icono de Material del aviso, que `innerText` devuelve como texto.

### Resultado literal: móvil (390 × 2200 px, escala 2×, táctil)

```text
{"fecha":"2026-12-03T08:54:46.211Z","ancho":390,"scrollAncho":390,"barraLateralVisible":false,"columnasKpi":"176px 176px","barraPlotlyVisible":false,"kpis":["7","556","43","156"],"excepciones":0,"erroresConsola":[]}
```

### Resultado literal: nueva captura de Campeones (1440 × 3200 px)

La pestaña Campeones es más alta que 2600 px: en la ejecución de escritorio su captura salía cortada. Se repitió solo esa captura con una ventana de 3200 px.

```text
{"fecha":"2026-12-03T08:56:50.661Z","clics":1,"scroll":{"alto":3200,"visible":3200},"erroresConsola":[]}
```

### Comprobaciones del rediseño

| Comprobación | Esperado | Obtenido | Resultado |
|---|---|---|---|
| Indicadores sin cambios | 7 / 556 / 43 / 156 | 7 / 556 / 43 / 156, antes y después de los filtros | OK |
| Puntos por gráfico (por defecto) | 7, 7 · 16, 16 · 15, 53 · 5 × 7 · 9 filas, 6 | Iguales | OK |
| Filtro en cada pestaña | Resumen 2022 resaltado · Equipos LCK 4 · Campeones Medio 15 y 8 · Roles 1 línea · Regiones 1 fila y 1 barra | Iguales | OK |
| Filtro sin filas | Aviso, sin excepción | 1 aviso, 0 excepciones | OK |
| Errores de consola / excepciones | 0 / 0 | 0 / 0 (escritorio y móvil) | OK |
| Móvil a 390 px | Sin desplazamiento horizontal | `scrollAncho` 390 = ancho; tarjetas en 2 columnas | OK |
| Paleta de las marcas de datos (validador de la skill dataviz, modo oscuro) | Todas las comprobaciones en PASS | PASS sobre `#0A1428` y `#0F1F3A` (ver incidencia 4) | OK |
| Texto del mapa de calor | Contraste ≥ 4,5:1 | ≥ 8,4:1 en los extremos de la escala (cálculo WCAG) | OK |
| Texto de la interfaz (texto, gris secundario, dorado y cian sobre `#0A1428` y `#0F1F3A`) | ≥ 4,5:1 | 14,8 / 8,7 / 8,2 / 8,7 sobre `#0A1428`; 13,3 / 7,8 / 7,4 / 7,8 sobre `#0F1F3A` (cálculo WCAG) | OK |

### Incidencias del rediseño

4. **La paleta pedida no pasaba el validador en modo oscuro.** Salida literal sobre `#0A1428`:

   ```text
   [FAIL] Lightness band         outside band: [["#C8AA6E",0.751],["#0AC8B9",0.749],["#A78BFA",0.709]]
   [FAIL] Chroma floor           below floor (reads gray): [["#C8AA6E",0.086]]
   [PASS] CVD separation         worst adjacent #0AC8B9↔#C8AA6E ΔE 10.1 (protan) · tritan 10.5
   [PASS] Normal-vision floor    worst adjacent #0AC8B9↔#C8AA6E ΔE 17.0 (normal)
   [PASS] Contrast vs surface    all 5 >= 3:1
   ```

   Se mantuvieron los tonos y se bajó la luminosidad (OKLCH L ≤ 0,69; croma del dorado ≥ 0,105): `#BA9649, #00B5A6, #3C8DFF, #E84057, #A185F3`, con `ALL CHECKS PASS` sobre los dos fondos. Estos colores solo se usan en las marcas de datos; el tema de la interfaz usa los valores exactos pedidos.
5. **Texto del mapa de calor con poco contraste.** El texto automático de Plotly (gris) apenas se leía sobre las celdas cian. Elegir texto claro u oscuro por celda dejaba 6 de las 43 celdas por debajo de 4,5:1 (mínimo 3,85:1 con winrate 0,412): una escala continua siempre pasa por una zona de luminosidad media. Solución: cada etiqueta va sobre una pastilla oscura semiopaca, con un contraste mínimo de 8,4:1.
6. **Selectores de las pestañas.** Streamlit 1.68 construye las pestañas con React Aria (`role="tab"`, `.react-aria-SelectionIndicator`), no con BaseWeb. El primer CSS no se aplicaba y se corrigió antes de la verificación.
7. **Barra de herramientas de Plotly en móvil.** En pantallas táctiles está siempre visible y tapaba los títulos. Se oculta por debajo de 640 px.

### Límites del rediseño

Demuestra que, tras el cambio de presentación, las 5 pestañas se pintan sin errores, las cifras coinciden con los CSV y un filtro por pestaña cambia lo esperado. No demuestra:

- todas las combinaciones de filtros (se probaron 6 escenarios);
- el aspecto en un teléfono real (es la emulación de Playwright, y solo la pestaña Resumen);
- la carga de Cinzel e Inter sin conexión: en la ejecución sí había red; sin ella, el CSS y el tema usan las fuentes del sistema, pero ese caso no se ha probado;
- el contraste de los textos dentro de los widgets de Streamlit, que toman sus colores del tema y no se midieron uno a uno.

El PDF y el PPTX de F12 llevan la captura `f12-05` anterior al rediseño: no se han regenerado en esta rama.

