Estado: Parcialmente acreditado — columnas de origen verificadas contra los 14 CSV (F00); columnas de silver/gold se acreditan en F04–F05

# Diccionario de datos

## Convenciones

- Bronze guarda todo como **texto** (`string`) con el nombre normalizado de la columna (`bronze`).
- Silver tipa y renombra al español (snake_case, sin tildes ni ñ).
- **Porcentaje**: se quita `%`, se convierte con `try_cast` y se divide entre 100 (`"45%"` → 0,4500).
- `""` y `"-"` → nulo. Un valor no vacío que no se puede convertir incumple **R2** (cuarentena).
- Los negativos se conservan (`GD15`, `GD10`, `GPR`, `MLR`, `GSPD`).

## Columnas técnicas (todas las filas de bronze; se arrastran a silver)

| Columna | Tipo | Significado |
|---|---|---|
| `_fichero_origen` | string | Nombre del fichero CSV |
| `_hash_fichero` | string | SHA-256 del fichero |
| `_fecha_ingesta` | timestamp | Momento de la ingesta |
| `_id_ejecucion` | string | Identificador de la ejecución del pipeline |
| `_dataset` | string | `real` o `sample` |

Columnas derivadas en silver: `anio` (del nombre del fichero), `region` (de
`config/equipos_region.csv`, solo equipos), `victorias_estimadas` (solo campeones:
`round(pct_victorias × partidas)`), `_hash_registro` (SHA-256 de las columnas de negocio, para el
MERGE).

## Team Stats (`teams_AAAA_main_event.csv`, 30 columnas)

| Origen | Bronze (string) | Silver | Tipo | Significado | Regla de parseo |
|---|---|---|---|---|---|
| `Team` | `team` | `equipo` | string | Nombre del equipo (clave de negocio con anio) | recorte de espacios |
| `GP` | `gp` | `partidas` | int | Partidas jugadas | entero |
| `W` | `w` | `victorias` | int | Victorias | entero |
| `L` | `l` | `derrotas` | int | Derrotas | entero |
| `AGT` | `agt` | `duracion_media_min` | decimal(6,2) | Duración media de partida (min) | decimal |
| `K` | `k` | `kills` | int | Asesinatos totales | entero |
| `D` | `d` | `muertes` | int | Muertes totales | entero |
| `KD` | `kd` | `ratio_kd` | decimal(6,2) | Kills / muertes | decimal |
| `CKPM` | `ckpm` | `kills_combinadas_min` | decimal(6,2) | Kills de ambos equipos por minuto | decimal |
| `GPR` | `gpr` | `gpr` | decimal(6,2) | Gold Percent Rating (puede ser negativo) | decimal |
| `GSPD` | `gspd` | `dif_oro_gastado_pct` | decimal(7,4) | Diferencia porcentual de oro gastado | porcentaje |
| `EGR` | `egr` | `rating_juego_temprano` | decimal(6,2) | Early-Game Rating | decimal |
| `MLR` | `mlr` | `rating_juego_medio_tardio` | decimal(6,2) | Mid/Late Rating (puede ser negativo) | decimal |
| `GD15` | `gd15` | `dif_oro_15` | int | Diferencia de oro al minuto 15 (puede ser negativa) | entero |
| `FB%` | `fb_pct` | `pct_primera_sangre` | decimal(7,4) | % de partidas con primera sangre | porcentaje |
| `FT%` | `ft_pct` | `pct_primera_torre` | decimal(7,4) | % con primera torre | porcentaje |
| `F3T%` | `f3t_pct` | `pct_primeras_tres_torres` | decimal(7,4) | % con las tres primeras torres | porcentaje |
| `PPG` | `ppg` | `placas_por_partida` | decimal(6,2) | Placas de torre por partida (vacío → nulo) | decimal |
| `HLD%` | `hld_pct` | `pct_heraldo` | decimal(7,4) | % de heraldos | porcentaje |
| `GRB%` | `grb_pct` | `pct_larvas` | decimal(7,4) | % de larvas del vacío (vacío antes de 2024) | porcentaje |
| `FD%` | `fd_pct` | `pct_primer_dragon` | decimal(7,4) | % con primer dragón | porcentaje |
| `DRG%` | `drg_pct` | `pct_dragones` | decimal(7,4) | % de dragones | porcentaje |
| `ELD%` | `eld_pct` | `pct_dragon_ancestral` | decimal(7,4) | % de dragones ancestrales (a menudo vacío) | porcentaje |
| `FBN%` | `fbn_pct` | `pct_primer_baron` | decimal(7,4) | % con primer barón | porcentaje |
| `BN%` | `bn_pct` | `pct_barones` | decimal(7,4) | % de barones | porcentaje |
| `LNE%` | `lne_pct` | `pct_control_linea` | decimal(7,4) | Control de línea (cuota de CS en líneas) | porcentaje |
| `JNG%` | `jng_pct` | `pct_control_jungla` | decimal(7,4) | Control de jungla | porcentaje |
| `WPM` | `wpm` | `wards_min` | decimal(6,2) | Wards colocados por minuto | decimal |
| `CWPM` | `cwpm` | `wards_control_min` | decimal(6,2) | Wards de control por minuto | decimal |
| `WCPM` | `wcpm` | `wards_limpiados_min` | decimal(6,2) | Wards eliminados por minuto | decimal |

## Champion Stats (`champions_AAAA_main_event.csv`, 25 columnas)

Las filas con `Pos = "-"` son campeones **solo baneados** (GP = 0, métricas `"-"`).

| Origen | Bronze (string) | Silver | Tipo | Significado | Regla de parseo |
|---|---|---|---|---|---|
| `Champion` | `champion` | `campeon` | string | Nombre del campeón (clave con anio y posicion) | recorte de espacios |
| `Pos` | `pos` | `posicion` | string | Posición: top, jungla, medio, tirador, soporte; `ninguna` si solo fue baneado (`-`) | mapeo; otro valor → R2 |
| `GP` | `gp` | `partidas` | int | Partidas jugadas en esa posición (0 si solo baneado) | entero |
| `P%` | `p_pct` | `pct_pick` | decimal(7,4) | % de partidas en que fue elegido | porcentaje |
| `B%` | `b_pct` | `pct_ban` | decimal(7,4) | % de partidas en que fue baneado | porcentaje |
| `P+B%` | `pb_pct` | `pct_presencia` | decimal(7,4) | Presencia (pick + ban) | porcentaje |
| `W%` | `w_pct` | `pct_victorias` | decimal(7,4) | % de victorias (redondeado a entero en origen) | porcentaje; `-` → nulo |
| `CTR%` | `ctr_pct` | `pct_counter_pick` | decimal(7,4) | % de veces elegido como counter | porcentaje |
| `K` | `k` | `kills` | int | Kills totales | entero |
| `D` | `d` | `muertes` | int | Muertes totales | entero |
| `A` | `a` | `asistencias` | int | Asistencias totales | entero |
| `KDA` | `kda` | `kda` | decimal(6,2) | (K + A) / D | decimal |
| `KP` | `kp` | `pct_participacion_kills` | decimal(7,4) | Participación en kills | porcentaje |
| `DTH%` | `dth_pct` | `pct_muertes_equipo` | decimal(7,4) | Cuota de las muertes del equipo | porcentaje |
| `FB%` | `fb_pct` | `pct_primera_sangre` | decimal(7,4) | Participación en primera sangre | porcentaje |
| `GD10` | `gd10` | `dif_oro_10` | int | Diferencia de oro al minuto 10 | entero |
| `XPD10` | `xpd10` | `dif_xp_10` | int | Diferencia de experiencia al minuto 10 | entero |
| `CSD10` | `csd10` | `dif_cs_10` | decimal(6,2) | Diferencia de súbditos al minuto 10 | decimal |
| `CSPM` | `cspm` | `cs_min` | decimal(6,2) | Súbditos por minuto | decimal |
| `CS%P15` | `cs_pct_p15` | `pct_cs_post15` | decimal(7,4) | Cuota de súbditos tras el minuto 15 | porcentaje |
| `DPM` | `dpm` | `dano_min` | int | Daño a campeones por minuto | entero |
| `DMG%` | `dmg_pct` | `pct_dano` | decimal(7,4) | Cuota del daño del equipo | porcentaje |
| `GOLD%` | `gold_pct` | `pct_oro` | decimal(7,4) | Cuota del oro del equipo | porcentaje |
| `WPM` | `wpm` | `wards_min` | decimal(6,2) | Wards colocados por minuto | decimal |
| `WCPM` | `wcpm` | `wards_limpiados_min` | decimal(6,2) | Wards eliminados por minuto | decimal |

## Perfil observado en los ficheros reales (F00, módulo csv, sin Spark)

- Teams: vacíos solo en `PPG`, `GRB%` y `ELD%`; ningún `"-"`.
- Champions: columnas enteras (`GP`, `K`, `D`, `A`, `GD10`, `XPD10`, `DPM`) solo con enteros o
  `"-"`; columnas porcentuales con `NN.N%` o `"-"`.

Las tablas de silver, gold y marts se documentan en `docs/ARQUITECTURA.md` cuando se construyen.
