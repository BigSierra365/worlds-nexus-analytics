# Paquete Power BI — Worlds Nexus

Estado: **Parcialmente acreditado.** Los datos, las medidas, el tema y la guía de construcción están preparados y revisados. El informe `worlds_nexus.pbix` y sus capturas los construye el autor en Power BI Desktop; hasta que estén en el repositorio, el informe figura como *Pendiente*.

## Por qué CSV y no conexión directa

En Azure Databricks, Power BI se conectaría al SQL warehouse con el conector de Databricks. En esta edición local no hay SQL warehouse ni Spark Thrift Server configurado, y Power BI Desktop no lee tablas Delta de un metastore Hive/Derby dentro de Docker. Por eso `scripts/exportar_gold.py` exporta las 10 tablas Gold a CSV con un manifiesto (filas y SHA-256), y el informe se construye sobre esa instantánea. Es la misma decisión que se tomó para el dashboard de Streamlit (ver `docs/fases/F12/VALIDATION.md`).

## Contenido

| Fichero | Para qué sirve |
|---|---|
| `datos/*.csv` | 4 dimensiones, 2 hechos y 4 marts de `spark_catalog.wn_gold` (UTF-8, coma, punto decimal) |
| `datos/manifiesto.json` | Fecha de exportación, filas en Spark y en CSV, columnas y SHA-256 de cada fichero |
| `medidas.dax` | Las 22 medidas del informe, todas en la tabla `_Medidas` (partidas, winrate e intervalo de Wilson con z = 1,96, presencia, ban y recuentos) |
| `tema_worlds_nexus.json` | Tema oscuro con la paleta del dashboard de Streamlit (azul noche, dorado y cian) |
| `consultas_powerquery.m` | Alternativa a la importación manual: parámetro `RutaDatos` y una consulta por tabla con los tipos fijados en cultura `en-US` |
| `comprobar_colisiones.py` | Comprueba que ninguna medida se llama como una columna de su tabla y que no hay referencias rotas |
| `generar_pbip.py`, `worlds_nexus.pbip`, `worlds_nexus.SemanticModel/`, `worlds_nexus.Report/` | **Opcional.** Proyecto Power BI generado (modelo TMDL e informe PBIR de 6 páginas); ver el final de este documento |
| `worlds_nexus.pbix` | *Pendiente*: se guarda desde Power BI Desktop |
| `capturas/` | *Pendiente*: capturas del informe, con los nombres propuestos más abajo |

## Construcción del informe (camino principal)

1. **Configuración regional.** Archivo > Opciones y configuración > Opciones > *Archivo actual* > Configuración regional > **Inglés (Estados Unidos)**. Es necesario porque los CSV usan punto decimal: con la configuración española, `0.5` se leería como `5`.
2. **Datos.** Inicio > Obtener datos > **Texto/CSV**, una vez por cada fichero de `powerbi/datos/` (los 10 `.csv`). En el cuadro de vista previa: origen `65001: Unicode (UTF-8)`, delimitador `Coma`, detección de tipos *Basado en todo el conjunto de datos*. Pulsa **Transformar datos** y, en `fact_equipo_anio` y `fact_campeon_anio`, quita la columna técnica `_hash_registro`. Comprueba que las columnas `pct_*`, `winrate` y `wilson_*` son *Número decimal* con valores entre 0 y 1. Cerrar y aplicar.
3. **Tabla de medidas.** Inicio > Especificar datos > nombre **`_Medidas`**, sin filas > Cargar. Oculta su única columna. Todas las medidas van en esta tabla: así ninguna coincide con el nombre de una columna. Power BI no distingue mayúsculas, y una medida `Partidas` en `fact_equipo_anio` choca con la columna `partidas` (error `PFE_XL_MEASURE_COLUMN_ALREADY_EXIST`).
4. **Relaciones** (Vista de modelo; todas de uno a varios, con filtro en una dirección):

   | Desde (lado uno) | Hacia (lado varios) | Columna |
   |---|---|---|
   | `dim_anio` | `fact_equipo_anio`, `fact_campeon_anio`, `mart_equipo_anio`, `mart_campeon_anio`, `mart_rol_anio`, `mart_region_anio` | `anio` |
   | `dim_equipo` | `fact_equipo_anio` | `sk_equipo` |
   | `dim_campeon` | `fact_campeon_anio` | `sk_campeon` |
   | `dim_rol` | `fact_campeon_anio`, `mart_rol_anio`, `mart_campeon_anio` | `rol` |

   Los marts están desnormalizados (incluyen `equipo`, `region` y `campeon` como texto). Solo se relacionan con `dim_anio` y `dim_rol`, para que los segmentadores de año y rol filtren todas las páginas sin crear rutas ambiguas. Si Power BI crea relaciones automáticas distintas, bórralas.
5. **Ordenación.** `dim_rol[nombre_rol]` > Ordenar por columna > `orden`. Oculta en la vista de informe las claves `sk_*`.
6. **Medidas.** Selecciona `_Medidas` > Modelado > Nueva medida, y pega cada bloque de `medidas.dax`, en el orden del fichero (algunas usan otras anteriores). Cada bloque indica su formato. Porcentaje con un decimal en `Winrate (%)`, `IC Wilson inf.`, `IC Wilson sup.`, `Winrate campeón (%)`, `IC Wilson inf. campeón`, `IC Wilson sup. campeón`, `Presencia (%)`, `Ban rate (%)` y `Concentración top 3 (%)`.
7. **Tema.** Vista > Temas > Buscar temas > `tema_worlds_nexus.json`.
8. **Páginas** (las 5 vistas del dashboard de Streamlit, más una de metodología):

   | Página | Objetos visuales |
   |---|---|
   | Resumen | Tarjetas `Ediciones`, `Partidas Main Event`, `Equipos participantes` y `Campeones distintos`; columnas de `Partidas Main Event` por `dim_anio[anio]`; líneas de `Campeones por edición`; barras de `Winrate (%)` por `dim_equipo[region]` |
   | Equipos | Segmentadores `dim_anio[anio]` y `dim_equipo[region]`; barras de `Winrate (%)` por `dim_equipo[equipo]`, ordenadas por `IC Wilson inf.` y con `Total partidas`, `IC Wilson inf.` e `IC Wilson sup.` en la información sobre herramientas; dispersión de `Oro a los 15 (media)` frente a `Winrate (%)` (tamaño `Total partidas`); tabla con IC 95 % |
   | Campeones | Segmentadores `dim_anio[anio]` y `dim_rol[nombre_rol]`; barras del top 15 por `Presencia (%)` (filtro N superior por `dim_campeon[campeon]`); barras de `Winrate campeón (%)` de los 15 con más `Partidas de campeón`, con el aviso de que el intervalo es aproximado |
   | Roles | Filtro de página `dim_rol[rol]` distinto de `ninguna`; líneas de `Concentración top 3 (%)` y `KDA ponderado` por `dim_anio[anio]` y `dim_rol[nombre_rol]`; tabla de `mart_rol_anio` con el campeón más jugado y su IC 95 % |
   | Regiones | Matriz `dim_equipo[region]` × `dim_anio[anio]` con `Winrate (%)` y formato condicional divergente centrado en 0,5; barras de `Winrate (%)` por región del año elegido |
   | Metodología | Cuadros de texto: origen, modelo, Wilson, límites y aviso de no afiliación a Riot Games |

   Diseño propuesto: lienzo 1280 × 720, fondo `#0A1428`, tarjetas `#0F1F3A` con borde `#3A4560`, títulos en dorado `#C8AA6E`, Segoe UI. Segmentadores de año, región y rol sincronizados entre páginas (Vista > Sincronizar segmentaciones). No uses material de Riot Games.
9. Guarda como `powerbi/worlds_nexus.pbix`.

Alternativa para el paso 2: en lugar de Texto/CSV, crea el parámetro `RutaDatos` y una consulta en blanco por bloque de `consultas_powerquery.m`. Fija la cultura `en-US` en la propia consulta y no depende del paso 1.

Para comprobar el paquete después de cambiar medidas o consultas:

```bash
python powerbi/comprobar_colisiones.py powerbi
```

## Capturas (nombres propuestos)

`powerbi/capturas/pbi-01-resumen.png` … `pbi-05-regiones.png` y `pbi-06-modelo.png` (vista de modelo con las relaciones). Cuando estén en el repositorio, se añaden a `docs/assets/screenshots/INVENTARIO.md` con fecha, qué muestran y qué no acreditan.

## Comprobación sugerida

Valores esperados sin filtros, calculados a partir de los CSV de esta exportación:

- `Ediciones` = 7.
- `Partidas Main Event` = 556 (suma de `dim_anio[num_partidas]`).
- `Equipos participantes` = 43.
- `Campeones distintos` = 156 (incluye los campeones que solo fueron baneados, con rol `ninguna`).
- En Regiones, LCK 2020 debe mostrar un `Winrate (%)` de 65,7 % con `IC Wilson inf.` 49,2 % e `IC Wilson sup.` 79,2 %, los mismos valores que `mart_region_anio`.

Esta comprobación queda *Pendiente* hasta que exista el `.pbix`.

## Opcional: proyecto `.pbip` generado

`generar_pbip.py` escribe un proyecto Power BI (`worlds_nexus.pbip`) con el mismo modelo, las mismas medidas en `_Medidas` y las 6 páginas descritas arriba ya maquetadas. No es imprescindible: el informe se puede construir entero con la guía anterior.

- Los ficheros JSON del informe se validaron contra los esquemas publicados por Microsoft, y `comprobar_colisiones.py` no encuentra colisiones ni referencias rotas (evidencia en `docs/evidencias/FDASH/powerbi_colisiones.md`).
- La primera versión no abría en Power BI Desktop por la colisión `Partidas`/`partidas`, ya corregida. La versión corregida abre en Power BI Desktop. Al abrirla, los objetos visuales salen vacíos hasta la primera actualización, porque el proyecto no guarda datos. Tras actualizar, el modelo carga las 10 tablas y las medidas dan los valores de la comprobación sugerida (evidencia en `docs/evidencias/FDASH/powerbi_refresco.md`).
- Ruta de los datos: Power Query no admite rutas relativas, así que el parámetro `RutaDatos` necesita una ruta absoluta. En el repositorio lleva un valor genérico (`C:\ruta\al\repositorio\powerbi\datos\`). Tras clonar, ejecuta desde la raíz del proyecto `python powerbi/generar_pbip.py`: el script calcula `<raíz del proyecto>\powerbi\datos\` en tu equipo y la escribe en el parámetro. No hagas commit de ese cambio; para volver al valor del repositorio, usa `python powerbi/generar_pbip.py --marcador`. También se puede cambiar a mano en Transformar datos > Editar parámetros > `RutaDatos`.
- Uso: abre `worlds_nexus.pbip` con Power BI Desktop, pulsa Inicio > Actualizar (el proyecto no lleva datos) y guarda como `.pbix`. Los ficheros que Power BI Desktop crea al guardar (`.pbi/`, `diagramLayout.json`) están en `.gitignore`.
- `medidas.dax` lo escribe este mismo script: si cambias una medida, cámbiala en `generar_pbip.py` y vuelve a ejecutarlo.

## Límites

- El informe trabaja sobre una instantánea en CSV, no sobre Delta en vivo. Si el pipeline se vuelve a ejecutar, hay que repetir `exportar_gold.py` y actualizar el informe.
- Las victorias de campeón son estimadas (LIM-01).
- Las medidas de Wilson recalculan el intervalo con los filtros activos. Los campos `wilson_inf` y `wilson_sup` de los marts corresponden al grano del mart y no se deben sumar.
