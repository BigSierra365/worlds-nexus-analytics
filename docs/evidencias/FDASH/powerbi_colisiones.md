Estado: Acreditado — comprobación estática ejecutada; salidas literales (Observado)

# Power BI: colisiones de nombre entre medidas y columnas

Fecha: 2026-12-03, 10:35–10:45 (Europe/Madrid). Rama `001-f12-dashboard`, worktree local `wn-f12`.

## Problema

Al abrir `powerbi/worlds_nexus.pbip` (commit `6685a49`), Power BI Desktop mostró este error, comunicado por el autor:

```
No se puede crear la medida 'Partidas' porque ya existe una columna con el mismo nombre
(PFE_XL_MEASURE_COLUMN_ALREADY_EXIST)
```

Power BI no distingue mayúsculas en los nombres: la medida `Partidas` de la tabla `fact_equipo_anio` coincide con la columna `partidas` de esa misma tabla. Lo mismo pasaba con `Victorias` y `victorias`. El error estaba también en `medidas.dax`, la guía de construcción manual.

## Corrección

Solo se cambian nombres y la tabla donde viven las medidas. Los datos (`powerbi/datos/*.csv`), las consultas y las fórmulas no cambian.

1. Las 22 medidas pasan a una tabla propia, `_Medidas`. Es una tabla vacía con una única columna oculta (`auxiliar`), así que ninguna medida comparte tabla con columnas de datos.
2. Las medidas de nombre ambiguo se renombran:

| Antes | Tabla anterior | Ahora | ¿Colisionaba? |
|---|---|---|---|
| `Partidas` | `fact_equipo_anio` | `Total partidas` | Sí: columna `partidas` |
| `Victorias` | `fact_equipo_anio` | `Total victorias` | Sí: columna `victorias` |
| `Winrate` | `fact_equipo_anio` | `Winrate (%)` | No |
| `Wilson inferior` | `fact_equipo_anio` | `IC Wilson inf.` | No |
| `Wilson superior` | `fact_equipo_anio` | `IC Wilson sup.` | No |
| `Oro a los 15` | `fact_equipo_anio` | `Oro a los 15 (media)` | No |
| `Duracion media (min)` | `fact_equipo_anio` | `Duración media (min)` | No |
| `Partidas campeon` | `fact_campeon_anio` | `Partidas de campeón` | No |
| `Victorias estimadas campeon` | `fact_campeon_anio` | `Victorias estimadas de campeón` | No |
| `Winrate campeon` | `fact_campeon_anio` | `Winrate campeón (%)` | No |
| `Wilson inferior campeon` | `fact_campeon_anio` | `IC Wilson inf. campeón` | No |
| `Wilson superior campeon` | `fact_campeon_anio` | `IC Wilson sup. campeón` | No |
| `Presencia campeon` | `fact_campeon_anio` | `Presencia (%)` | No |
| `Ban campeon` | `fact_campeon_anio` | `Ban rate (%)` | No |
| `Campeones por edicion` | `dim_anio` | `Campeones por edición` | No |
| `Concentracion top 3` | `mart_rol_anio` | `Concentración top 3 (%)` | No |

No se renombran `Equipos participantes`, `Kills por partida`, `Campeones distintos`, `Partidas Main Event`, `Ediciones` ni `KDA ponderado`: ninguna coincide con una columna y también pasan a `_Medidas`.

3. Se actualizan las referencias entre medidas (`[Total partidas]`, `[Winrate (%)]`, …), las 21 medidas usadas en los visuales del informe PBIR (ahora con la entidad `_Medidas`), `medidas.dax` (lo escribe ahora `generar_pbip.py`, para que no se desincronice del modelo), `powerbi/README.md` y `docs/fases/F12/VALIDATION.md`.
4. `powerbi/README.md` deja como camino principal la construcción manual (Obtener datos > Texto/CSV y las medidas de `medidas.dax`). El `.pbip` pasa a ser opcional.

## Comprobación

Herramienta: `powerbi/comprobar_colisiones.py`, una revisión estática en Python. No hay pbi-tools ni Tabular Editor en el equipo. El script lee:

- las columnas de los CSV de `powerbi/datos` y de `consultas_powerquery.m`;
- las medidas de `medidas.dax` y del modelo TMDL;
- las referencias de los visuales PBIR.

Informa de toda medida cuyo nombre coincide, sin distinguir mayúsculas, con una columna de su misma tabla, y de las medidas repetidas. También informa de las referencias rotas: medida o columna inexistente en el DAX o en los visuales, o medida usada con una tabla que no es la suya.

### Antes (paquete del commit `6685a49`)

```
$ python powerbi/comprobar_colisiones.py <copia de powerbi/ en 6685a49>
Tablas con columnas (CSV + M): 10; columnas: 124
Tablas TMDL: 10; medidas analizadas: 44
  medidas.dax dim_anio            3 medidas,  4 columnas
  medidas.dax fact_campeon_anio   8 medidas, 28 columnas
  medidas.dax fact_equipo_anio    9 medidas, 32 columnas
  medidas.dax mart_rol_anio       2 medidas, 13 columnas
  tmdl        dim_anio            3 medidas,  4 columnas
  tmdl        fact_campeon_anio   8 medidas, 28 columnas
  tmdl        fact_equipo_anio    9 medidas, 32 columnas
  tmdl        mart_rol_anio       2 medidas, 13 columnas
COLISIÓN [medidas.dax] tabla fact_equipo_anio: medida 'Partidas' = columna 'partidas'
COLISIÓN [medidas.dax] tabla fact_equipo_anio: medida 'Victorias' = columna 'victorias'
COLISIÓN [tmdl] tabla fact_equipo_anio: medida 'Partidas' = columna 'partidas'
COLISIÓN [tmdl] tabla fact_equipo_anio: medida 'Victorias' = columna 'victorias'
Total de colisiones: 4
Medidas usadas en visuales: 21; referencias rotas (DAX + visuales): 0
```

### Después

```
$ python powerbi/comprobar_colisiones.py powerbi
Tablas con columnas (CSV + M): 10; columnas: 124
Tablas TMDL: 11; medidas analizadas: 44
  medidas.dax _Medidas           22 medidas,  1 columnas
  tmdl        _Medidas           22 medidas,  1 columnas
Total de colisiones: 0
Medidas usadas en visuales: 21; referencias rotas (DAX + visuales): 0
```

### Prueba negativa (el comprobador detecta los fallos)

En una copia del paquete corregido se introducen tres errores a propósito:

- se renombra una medida a `auxiliar`, el nombre de la columna de `_Medidas`;
- se vuelve a escribir `[Partidas]` en el DAX;
- se usa el nombre antiguo `Winrate` en un visual.

```
$ python powerbi/comprobar_colisiones.py <copia con errores>
Tablas con columnas (CSV + M): 10; columnas: 124
Tablas TMDL: 11; medidas analizadas: 44
  medidas.dax _Medidas           22 medidas,  1 columnas
  tmdl        _Medidas           22 medidas,  1 columnas
COLISIÓN [tmdl] tabla _Medidas: medida 'auxiliar' = columna 'auxiliar'
Total de colisiones: 1
REF ROTA medida [Total victorias] en _Medidas.tmdl
REF ROTA medida [Partidas] en _Medidas.tmdl
REF ROTA medida [Partidas] en _Medidas.tmdl
REF ROTA medida [Partidas] en _Medidas.tmdl
REF ROTA medida [Partidas] en _Medidas.tmdl
REF ROTA medida [Partidas] en _Medidas.tmdl
REF ROTA medida [Partidas] en _Medidas.tmdl
REF ROTA visual tabla_equipos: _Medidas.Total victorias
REF ROTA visual tabla_equipos: _Medidas.Winrate
Medidas usadas en visuales: 22; referencias rotas (DAX + visuales): 9
```

### Esquemas y lint

```
$ python validar_pbir.py powerbi   # script auxiliar de la sesión (no está en el repo): jsonschema con los esquemas de github.com/microsoft/json-schemas
68 ficheros validados, 0 errores
$ uvx ruff check powerbi/ && uvx ruff format --check powerbi/
All checks passed!
3 files already formatted
```

## Límites

- La comprobación es estática: no ejecuta el motor de Power BI. Validar el DAX y abrir el proyecto corregido en Power BI Desktop queda *Pendiente* de que lo haga el autor.
- No se ha probado la construcción manual descrita en `powerbi/README.md`; está *Pendiente* de que la haga el autor.
- `worlds_nexus.pbix` y las capturas siguen *Pendientes*.
