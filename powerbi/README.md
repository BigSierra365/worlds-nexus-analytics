# Paquete Power BI — Worlds Nexus

Estado: **Parcialmente acreditado.** Los datos, las consultas, las medidas, el tema y el proyecto `worlds_nexus.pbip` (modelo e informe de 6 páginas) están generados y validados contra los esquemas JSON publicados por Microsoft. Falta abrirlo en Power BI Desktop, actualizar los datos y guardar `worlds_nexus.pbix` con sus capturas: hasta entonces, el informe renderizado figura como *Pendiente*.

## Por qué CSV y no conexión directa

En Azure Databricks, Power BI se conectaría al SQL warehouse con el conector de Databricks. En esta edición local no hay SQL warehouse ni Spark Thrift Server configurado, y Power BI Desktop no lee tablas Delta de un metastore Hive/Derby dentro de Docker. Por eso `scripts/exportar_gold.py` exporta las 10 tablas Gold a CSV con un manifiesto (filas y SHA-256), y el informe se construye sobre esa instantánea. Es la misma decisión que se tomó para el dashboard de Streamlit (ver `docs/fases/F12/VALIDATION.md`).

## Contenido

| Fichero | Para qué sirve |
|---|---|
| `datos/*.csv` | 4 dimensiones, 2 hechos y 4 marts de `spark_catalog.wn_gold` (UTF-8, coma, punto decimal) |
| `datos/manifiesto.json` | Fecha de exportación, filas en Spark y en CSV, columnas y SHA-256 de cada fichero |
| `consultas_powerquery.m` | Parámetro `RutaDatos`, función `fnCargarCsv` y una consulta por tabla, con los tipos fijados en cultura `en-US` |
| `medidas.dax` | Partidas, victorias, winrate e intervalo de Wilson (z = 1,96) recalculados con los filtros activos, más presencia y recuentos |
| `tema_worlds_nexus.json` | Tema oscuro con la paleta del dashboard de Streamlit (azul noche, dorado y cian) |
| `generar_pbip.py` | Genera el proyecto Power BI a partir de los CSV y de `consultas_powerquery.m` |
| `worlds_nexus.pbip` | Proyecto Power BI: se abre con Power BI Desktop |
| `worlds_nexus.SemanticModel/` | Modelo semántico en TMDL: 10 tablas, 11 relaciones y 22 medidas |
| `worlds_nexus.Report/` | Informe en formato PBIR: 6 páginas y el tema |
| `worlds_nexus.pbix` | *Pendiente*: se guarda desde Power BI Desktop |
| `capturas/` | *Pendiente*: capturas del informe, con los nombres propuestos más abajo |

## Abrir el informe generado (recomendado)

1. Si hace falta, regenera el proyecto desde la raíz del repositorio: `python powerbi/generar_pbip.py --ruta-datos <ruta absoluta de powerbi\datos\>`. Sin el argumento, usa la carpeta `datos` junto al script.
2. Abre `powerbi/worlds_nexus.pbip` con Power BI Desktop. El proyecto no incluye datos: pulsa **Inicio > Actualizar**. Si la ruta no es la de tu equipo, cambia el parámetro en **Transformar datos > Editar parámetros > RutaDatos**.
3. Comprueba las cifras de la sección *Comprobación sugerida*.
4. **Archivo > Guardar como > Archivo de Power BI (.pbix)** → `powerbi/worlds_nexus.pbix`.

| Página | Contenido |
|---|---|
| Resumen | 4 KPI (ediciones, partidas, equipos, campeones), partidas y campeones por edición, winrate por región en todo el periodo y una guía de lectura |
| Equipos | Segmentadores de año (2026 por defecto) y región; 4 KPI; winrate de los 16 primeros equipos ordenados por el límite inferior de Wilson; dispersión oro a los 15 frente a winrate; tabla con IC 95 % |
| Campeones | Segmentadores de año y rol; 4 KPI; top 15 por presencia; winrate aproximado de los 15 más jugados; tabla de detalle |
| Roles | Concentración del top 3 y KDA ponderado por rol y año; campeón más jugado por rol y año con IC 95 % |
| Regiones | Matriz región × edición con escala divergente centrada en el 50 %; winrate y detalle del año elegido |
| Metodología | Origen, modelo, Wilson, límites y aviso de no afiliación |

Los segmentadores de año, región y rol se sincronizan entre páginas. Diseño: lienzo 1280 × 720, fondo `#0A1428`, tarjetas `#0F1F3A` con borde `#3A4560`, títulos en dorado `#C8AA6E`, Segoe UI. No usa material de Riot Games.

## Construcción manual (alternativa)

1. **Parámetro.** Inicio > Transformar datos > Administrar parámetros > Nuevo: `RutaDatos`, de tipo Texto, con la ruta absoluta de `powerbi\datos\` terminada en `\`.
2. **Consultas.** Crea una consulta en blanco por bloque de `consultas_powerquery.m`: primero `fnCargarCsv` y después las 10 tablas, con el mismo nombre. La cultura `en-US` es necesaria: con la configuración regional española, `0.5` se leería como `5`. Las columnas técnicas `_hash_registro` se eliminan en la propia consulta.
3. **Relaciones** (Vista de modelo; todas de uno a varios, con filtro en una dirección):

   | Desde (lado uno) | Hacia (lado varios) | Columna |
   |---|---|---|
   | `dim_anio` | `fact_equipo_anio`, `fact_campeon_anio`, `mart_equipo_anio`, `mart_campeon_anio`, `mart_rol_anio`, `mart_region_anio` | `anio` |
   | `dim_equipo` | `fact_equipo_anio` | `sk_equipo` |
   | `dim_campeon` | `fact_campeon_anio` | `sk_campeon` |
   | `dim_rol` | `fact_campeon_anio`, `mart_rol_anio`, `mart_campeon_anio` | `rol` |

   Los marts están desnormalizados (incluyen `equipo`, `region` y `campeon` como texto). Solo se relacionan con `dim_anio` y `dim_rol`, para que los segmentadores de año y rol filtren todas las páginas sin crear rutas ambiguas.
4. **Ordenación.** `dim_rol[nombre_rol]` > Ordenar por columna > `orden`. Oculta en la vista de informe las claves `sk_*`.
5. **Medidas.** Crea las de `medidas.dax` en la tabla que indica cada bloque. Formato: porcentaje con un decimal para `Winrate`, `Wilson inferior`, `Wilson superior`, `Winrate campeon` y `Presencia campeon`.
6. **Tema.** Vista > Temas > Buscar temas > `tema_worlds_nexus.json`.
7. **Páginas** (las mismas 5 vistas que el dashboard de Streamlit):

   | Página | Objetos visuales propuestos |
   |---|---|
   | Resumen | Tarjetas: `Ediciones`, `Partidas Main Event`, `Equipos participantes`, `Campeones distintos`; columnas de `dim_anio[num_partidas]` por año; líneas de `dim_anio[num_campeones_distintos]` |
   | Equipos | Segmentadores de año y región; barras de `Winrate` por `dim_equipo[equipo]` con `Wilson inferior` y `Wilson superior` en la información sobre herramientas; dispersión de `fact_equipo_anio[dif_oro_15]` frente a `Winrate` |
   | Campeones | Segmentadores de año y rol; barras del top 15 por `Presencia campeon` (filtro Top N); tabla de `mart_campeon_anio` con al menos 5 partidas |
   | Roles | Líneas de `mart_rol_anio[concentracion_top3]` y `[kda_ponderado]` por año y `dim_rol[nombre_rol]`; tabla del campeón más jugado por rol |
   | Regiones | Matriz `region` × `anio` con `mart_region_anio[winrate]` y formato condicional (escala azul); barras de `Winrate` por región con Wilson en la información sobre herramientas |

8. Guarda como `powerbi/worlds_nexus.pbix`.

## Capturas (nombres propuestos)

`powerbi/capturas/pbi-01-resumen.png` … `pbi-05-regiones.png` y `pbi-06-modelo.png` (vista de modelo con las relaciones). Cuando estén en el repositorio, se añaden a `docs/assets/screenshots/INVENTARIO.md` con fecha, qué muestran y qué no acreditan.

## Comprobación sugerida

Valores esperados sin filtros, calculados a partir de los CSV de esta exportación:

- `Ediciones` = 7.
- `Partidas Main Event` = 556 (suma de `dim_anio[num_partidas]`).
- `Equipos participantes` = 43.
- `Campeones distintos` = 156 (incluye los campeones que solo fueron baneados, con rol `ninguna`). En Regiones, LCK 2020 debe mostrar un winrate de 65,7 % con un intervalo de Wilson de 49,2 % a 79,2 %, los mismos valores que `mart_region_anio`. Esta comprobación queda *Pendiente* hasta que exista el `.pbix`.

## Límites

- El informe trabaja sobre una instantánea en CSV, no sobre Delta en vivo. Si el pipeline se vuelve a ejecutar, hay que repetir `exportar_gold.py` y actualizar el informe.
- Las victorias de campeón son estimadas (LIM-01).
- Las medidas de Wilson recalculan el intervalo con los filtros activos. Los campos `wilson_inf` y `wilson_sup` de los marts corresponden al grano del mart y no se deben sumar.
