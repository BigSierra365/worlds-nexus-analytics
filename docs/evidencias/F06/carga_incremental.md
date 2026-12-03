Estado: Acreditado — salidas del notebook ejecutado por el agente con nbconvert (Observado)

# F06 — Segunda carga incremental (salidas del notebook)

Carga 2a con duplicado (R8, código 2, silver sin cambios), carga 2b (2026 + fichero corregido + filas sucias), tabla antes/después, métricas del MERGE en el historial Delta, cuarentena, time travel del valor corregido y repetición idempotente. Esto demuestra MERGE, deduplicación, historial y time travel; la segunda carga está preparada a partir de los ficheros reales, no es una nueva descarga del origen.

Notebook: `notebooks/05_carga_incremental.ipynb` (ejecutado con `jupyter nbconvert --to notebook --execute --inplace` dentro de `nexus-jupyter`). Se omiten los avisos de stderr de la JVM.

```text
Versión de wn_silver.equipo_anio: 2 | campeon_anio: 2
Filas por tabla y año: {('campeon_anio', 2020): 92, ('campeon_anio', 2021): 94, ('campeon_anio', 2022): 103, ('campeon_anio', 2023): 98, ('campeon_anio', 2024): 104, ('campeon_anio', 2025): 109, ('equipo_anio', 2020): 16, ('equipo_anio', 2021): 16, ('equipo_anio', 2022): 16, ('equipo_anio', 2023): 16, ('equipo_anio', 2024): 16, ('equipo_anio', 2025): 16}

teams_2026_main_event.csv          19 filas  1182897dbb0a  3 filas sucias añadidas (R2, R3, R7)
champions_2026_main_event.csv     108 filas  3543256cf51c  copia exacta
teams_2025_main_event.csv          16 filas  eb4b27c36cd7  corregido AGT de "100 Thieves": 30.8 -> 30.9
teams_2027_main_event.csv          16 filas  f97215c4326f  copia exacta con otro nombre (duplicado R8)

2026-12-03 04:02:53 INFO Inicio de la ejecución 20261203T040248-2e8ca3 (dataset=real, años=todos, parámetros={'config': 'config/pipeline.yaml', 'dataset': 'real', 'anios': None, 'entrada': 'data/lake/entrada/carga2', 'full_refresh': False, 'fallo_forzado': None, 'reintentos': 0, 'pausa_ui': 0, 'solo': None})

2026-12-03 04:02:53 INFO Tarea ingesta_bronze: intento 1

2026-12-03 04:03:04 ERROR PARADA R8: R8 fichero duplicado: ['teams_2025_main_event.csv', 'teams_2027_main_event.csv'] tienen el mismo SHA-256 f97215c4326f…

2026-12-03 04:03:07 INFO Tarea ingesta_bronze: fallida en 10.6 s

2026-12-03 04:03:09 INFO Tarea validar_silver omitida por el error anterior

2026-12-03 04:03:12 INFO Tarea construir_gold omitida por el error anterior

2026-12-03 04:03:15 INFO Tarea publicar_marts omitida por el error anterior

2026-12-03 04:03:18 INFO Tarea verificar omitida por el error anterior

2026-12-03 04:03:22 INFO Fin de la ejecución 20261203T040248-2e8ca3: estado=parada, código de salida=2

Código de salida carga 2a: 2

¿Silver sin cambios?: True | versión equipo_anio: 2

teams_2026_main_event.csv          19 filas  1182897dbb0a  3 filas sucias añadidas (R2, R3, R7)
champions_2026_main_event.csv     108 filas  3543256cf51c  copia exacta
teams_2025_main_event.csv          16 filas  eb4b27c36cd7  corregido AGT de "100 Thieves": 30.8 -> 30.9

2026-12-03 04:03:33 INFO Inicio de la ejecución 20261203T040330-ee85f2 (dataset=real, años=todos, parámetros={'config': 'config/pipeline.yaml', 'dataset': 'real', 'anios': None, 'entrada': 'data/lake/entrada/carga2', 'full_refresh': False, 'fallo_forzado': None, 'reintentos': 0, 'pausa_ui': 0, 'solo': None})

2026-12-03 04:03:33 INFO Tarea ingesta_bronze: intento 1

2026-12-03 04:03:42 INFO ingesta_bronze: 3 ficheros cargados, 11 omitidos (ya cargados), 143 filas

2026-12-03 04:03:47 INFO Tarea ingesta_bronze: ok en 10.9 s

2026-12-03 04:03:47 INFO Tarea validar_silver: intento 1

2026-12-03 04:04:51 INFO validar_silver: 823 leídas, válidas {'equipo_anio': 112, 'campeon_anio': 708}, insertadas/actualizadas 125, rechazos por regla {'equipo_anio': {'R2': 1, 'R3': 1, 'R7': 1}, 'campeon_anio': {}}

2026-12-03 04:04:56 INFO Tarea validar_silver: ok en 65.3 s

2026-12-03 04:04:56 INFO Tarea construir_gold: intento 1

2026-12-03 04:05:33 INFO construir_gold: {'dim_anio': 7, 'dim_equipo': 43, 'dim_campeon': 156, 'dim_rol': 6, 'fact_equipo_anio': {'operacion': 'merge', 'insertadas': 16, 'actualizadas': 1}, 'fact_campeon_anio': {'operacion': 'merge', 'insertadas': 108, 'actualizadas': 0}}

2026-12-03 04:05:38 INFO Tarea construir_gold: ok en 39.8 s

2026-12-03 04:05:38 INFO Tarea publicar_marts: intento 1

2026-12-03 04:06:04 INFO publicar_marts: {'mart_equipo_anio': 112, 'mart_campeon_anio': 708, 'mart_rol_anio': 35, 'mart_region_anio': 43}

2026-12-03 04:06:09 INFO Tarea publicar_marts: ok en 27.4 s

2026-12-03 04:06:09 INFO Tarea verificar: intento 1

2026-12-03 04:06:29 INFO comprobación                                                 |   esperado |       obtenido | resultado

2026-12-03 04:06:29 INFO filas CSV = bronze: teams_2024_main_event.csv (0340df1a)     |         16 |             16 | OK

2026-12-03 04:06:29 INFO filas CSV = bronze: teams_2025_main_event.csv (f97215c4)     |         16 |             16 | OK

2026-12-03 04:06:29 INFO filas CSV = bronze: teams_2021_main_event.csv (b65b1860)     |         16 |             16 | OK

2026-12-03 04:06:29 INFO filas CSV = bronze: teams_2022_main_event.csv (6d0c4854)     |         16 |             16 | OK

2026-12-03 04:06:29 INFO filas CSV = bronze: teams_2025_main_event.csv (eb4b27c3)     |         16 |             16 | OK

2026-12-03 04:06:29 INFO filas CSV = bronze: teams_2020_main_event.csv (54f628cc)     |         16 |             16 | OK

2026-12-03 04:06:29 INFO filas CSV = bronze: teams_2026_main_event.csv (1182897d)     |         19 |             19 | OK

2026-12-03 04:06:29 INFO filas CSV = bronze: teams_2023_main_event.csv (fd2027e5)     |         16 |             16 | OK

2026-12-03 04:06:29 INFO filas CSV = bronze: champions_2025_main_event.csv (cb903307) |        109 |            109 | OK

2026-12-03 04:06:29 INFO filas CSV = bronze: champions_2023_main_event.csv (87ecf2e0) |         98 |             98 | OK

2026-12-03 04:06:29 INFO filas CSV = bronze: champions_2024_main_event.csv (1341e243) |        104 |            104 | OK

2026-12-03 04:06:29 INFO filas CSV = bronze: champions_2022_main_event.csv (49cc3c7d) |        103 |            103 | OK

2026-12-03 04:06:29 INFO filas CSV = bronze: champions_2026_main_event.csv (3543256c) |        108 |            108 | OK

2026-12-03 04:06:29 INFO filas CSV = bronze: champions_2021_main_event.csv (ea5d640d) |         94 |             94 | OK

2026-12-03 04:06:29 INFO filas CSV = bronze: champions_2020_main_event.csv (14f1fff1) |         92 |             92 | OK

2026-12-03 04:06:29 INFO bronze vigente = silver + cuarentena: equipo_anio            |        115 |        112 + 3 | OK

2026-12-03 04:06:29 INFO bronze vigente = silver + cuarentena: campeon_anio           |        708 |        708 + 0 | OK

2026-12-03 04:06:29 INFO partidas 2020: dim = equipos/2 = campeones/10                |         76 |        76 / 76 | OK

2026-12-03 04:06:29 INFO partidas 2021: dim = equipos/2 = campeones/10                |         83 |        83 / 83 | OK

2026-12-03 04:06:29 INFO partidas 2022: dim = equipos/2 = campeones/10                |         80 |        80 / 80 | OK

2026-12-03 04:06:29 INFO partidas 2023: dim = equipos/2 = campeones/10                |         79 |        79 / 79 | OK

2026-12-03 04:06:29 INFO partidas 2024: dim = equipos/2 = campeones/10                |         82 |        82 / 82 | OK

2026-12-03 04:06:29 INFO partidas 2025: dim = equipos/2 = campeones/10                |         80 |        80 / 80 | OK

2026-12-03 04:06:29 INFO partidas 2026: dim = equipos/2 = campeones/10                |         76 |        76 / 76 | OK

2026-12-03 04:06:29 INFO filas silver = hecho = mart: equipo_anio                     |        112 |      112 / 112 | OK

2026-12-03 04:06:29 INFO filas silver = hecho = mart: campeon_anio                    |        708 |      708 / 708 | OK

2026-12-03 04:06:29 INFO Verificación: 26 OK, 0 KO

2026-12-03 04:06:36 INFO Tarea verificar: ok en 20.2 s

2026-12-03 04:06:40 INFO Fin de la ejecución 20261203T040330-ee85f2: estado=ok, código de salida=0

Código de salida carga 2b: 0

tabla            año   antes  después diferencia
campeon_anio    2020      92       92          0
campeon_anio    2021      94       94          0
campeon_anio    2022     103      103          0
campeon_anio    2023      98       98          0
campeon_anio    2024     104      104          0
campeon_anio    2025     109      109          0
campeon_anio    2026       0      108        108
equipo_anio     2020      16       16          0
equipo_anio     2021      16       16          0
equipo_anio     2022      16       16          0
equipo_anio     2023      16       16          0
equipo_anio     2024      16       16          0
equipo_anio     2025      16       16          0
equipo_anio     2026       0       16         16

wn_silver.equipo_anio

+-------+----------------------+----------+------------+--------+
|version|operation             |insertadas|actualizadas|copiadas|
+-------+----------------------+----------+------------+--------+
|3      |MERGE                 |16        |1           |95      |
|2      |RESTORE               |NULL      |NULL        |NULL    |
|1      |MERGE                 |16        |1           |95      |
|0      |CREATE TABLE AS SELECT|NULL      |NULL        |NULL    |
+-------+----------------------+----------+------------+--------+

wn_silver.campeon_anio

+-------+----------------------+----------+------------+--------+
|version|operation             |insertadas|actualizadas|copiadas|
+-------+----------------------+----------+------------+--------+
|3      |MERGE                 |108       |0           |600     |
|2      |RESTORE               |NULL      |NULL        |NULL    |
|1      |MERGE                 |108       |0           |600     |
|0      |CREATE TABLE AS SELECT|NULL      |NULL        |NULL    |
+-------+----------------------+----------+------------+--------+

wn_gold.fact_equipo_anio

+-------+----------------------+----------+------------+--------+
|version|operation             |insertadas|actualizadas|copiadas|
+-------+----------------------+----------+------------+--------+
|3      |MERGE                 |16        |1           |95      |
|2      |RESTORE               |NULL      |NULL        |NULL    |
|1      |MERGE                 |16        |1           |95      |
|0      |CREATE TABLE AS SELECT|NULL      |NULL        |NULL    |
+-------+----------------------+----------+------------+--------+


+-----+---------------------+--------------------------------------------+
|regla|clave                |motivo                                      |
+-----+---------------------+--------------------------------------------+
|R2   |2026|Equipo Prueba R2|valor no convertible en: partidas           |
|R3   |2026|Equipo Prueba R3|W+L (5) distinto de GP (4)                  |
|R7   |2026|Equipo Prueba R7|equipo sin mapeo de región: Equipo Prueba R7|
+-----+---------------------+--------------------------------------------+


Cambio aplicado: corregido AGT de "100 Thieves": 30.8 -> 30.9

+-----------------+-----------+------------------+
|momento          |equipo     |duracion_media_min|
+-----------------+-----------+------------------+
|antes (versión 2)|100 Thieves|30.80             |
|después (actual) |100 Thieves|30.90             |
+-----------------+-----------+------------------+


Filas de 2026 en la versión anterior: 0

2026-12-03 04:06:58 INFO Inicio de la ejecución 20261203T040655-80377b (dataset=real, años=todos, parámetros={'config': 'config/pipeline.yaml', 'dataset': 'real', 'anios': None, 'entrada': 'data/lake/entrada/carga2', 'full_refresh': False, 'fallo_forzado': None, 'reintentos': 0, 'pausa_ui': 0, 'solo': None})

2026-12-03 04:06:58 INFO Tarea ingesta_bronze: intento 1

2026-12-03 04:07:00 INFO ingesta_bronze: 0 ficheros cargados, 14 omitidos (ya cargados), 0 filas

2026-12-03 04:07:04 INFO Tarea ingesta_bronze: ok en 2.5 s

2026-12-03 04:07:04 INFO Tarea validar_silver: intento 1

2026-12-03 04:07:44 INFO validar_silver: 823 leídas, válidas {'equipo_anio': 112, 'campeon_anio': 708}, insertadas/actualizadas 0, rechazos por regla {'equipo_anio': {'R2': 1, 'R3': 1, 'R7': 1}, 'campeon_anio': {}}

2026-12-03 04:07:50 INFO Tarea validar_silver: ok en 41.8 s

2026-12-03 04:07:50 INFO Tarea construir_gold: intento 1

2026-12-03 04:08:27 INFO construir_gold: {'dim_anio': 7, 'dim_equipo': 43, 'dim_campeon': 156, 'dim_rol': 6, 'fact_equipo_anio': {'operacion': 'merge', 'insertadas': 0, 'actualizadas': 0}, 'fact_campeon_anio': {'operacion': 'merge', 'insertadas': 0, 'actualizadas': 0}}

2026-12-03 04:08:36 INFO Tarea construir_gold: ok en 42.4 s

2026-12-03 04:08:36 INFO Tarea publicar_marts: intento 1

2026-12-03 04:09:01 INFO publicar_marts: {'mart_equipo_anio': 112, 'mart_campeon_anio': 708, 'mart_rol_anio': 35, 'mart_region_anio': 43}

2026-12-03 04:09:08 INFO Tarea publicar_marts: ok en 27.3 s

2026-12-03 04:09:08 INFO Tarea verificar: intento 1

2026-12-03 04:09:29 INFO comprobación                                                 |   esperado |       obtenido | resultado

2026-12-03 04:09:29 INFO filas CSV = bronze: teams_2020_main_event.csv (54f628cc)     |         16 |             16 | OK

2026-12-03 04:09:29 INFO filas CSV = bronze: teams_2026_main_event.csv (1182897d)     |         19 |             19 | OK

2026-12-03 04:09:29 INFO filas CSV = bronze: teams_2023_main_event.csv (fd2027e5)     |         16 |             16 | OK

2026-12-03 04:09:29 INFO filas CSV = bronze: teams_2025_main_event.csv (eb4b27c3)     |         16 |             16 | OK

2026-12-03 04:09:29 INFO filas CSV = bronze: teams_2024_main_event.csv (0340df1a)     |         16 |             16 | OK

2026-12-03 04:09:29 INFO filas CSV = bronze: teams_2025_main_event.csv (f97215c4)     |         16 |             16 | OK

2026-12-03 04:09:29 INFO filas CSV = bronze: teams_2021_main_event.csv (b65b1860)     |         16 |             16 | OK

2026-12-03 04:09:29 INFO filas CSV = bronze: teams_2022_main_event.csv (6d0c4854)     |         16 |             16 | OK

2026-12-03 04:09:29 INFO filas CSV = bronze: champions_2025_main_event.csv (cb903307) |        109 |            109 | OK

2026-12-03 04:09:29 INFO filas CSV = bronze: champions_2023_main_event.csv (87ecf2e0) |         98 |             98 | OK

2026-12-03 04:09:29 INFO filas CSV = bronze: champions_2024_main_event.csv (1341e243) |        104 |            104 | OK

2026-12-03 04:09:29 INFO filas CSV = bronze: champions_2022_main_event.csv (49cc3c7d) |        103 |            103 | OK

2026-12-03 04:09:29 INFO filas CSV = bronze: champions_2026_main_event.csv (3543256c) |        108 |            108 | OK

2026-12-03 04:09:29 INFO filas CSV = bronze: champions_2021_main_event.csv (ea5d640d) |         94 |             94 | OK

2026-12-03 04:09:29 INFO filas CSV = bronze: champions_2020_main_event.csv (14f1fff1) |         92 |             92 | OK

2026-12-03 04:09:29 INFO bronze vigente = silver + cuarentena: equipo_anio            |        115 |        112 + 3 | OK

2026-12-03 04:09:29 INFO bronze vigente = silver + cuarentena: campeon_anio           |        708 |        708 + 0 | OK

2026-12-03 04:09:29 INFO partidas 2020: dim = equipos/2 = campeones/10                |         76 |        76 / 76 | OK

2026-12-03 04:09:29 INFO partidas 2021: dim = equipos/2 = campeones/10                |         83 |        83 / 83 | OK

2026-12-03 04:09:29 INFO partidas 2022: dim = equipos/2 = campeones/10                |         80 |        80 / 80 | OK

2026-12-03 04:09:29 INFO partidas 2023: dim = equipos/2 = campeones/10                |         79 |        79 / 79 | OK

2026-12-03 04:09:29 INFO partidas 2024: dim = equipos/2 = campeones/10                |         82 |        82 / 82 | OK

2026-12-03 04:09:29 INFO partidas 2025: dim = equipos/2 = campeones/10                |         80 |        80 / 80 | OK

2026-12-03 04:09:29 INFO partidas 2026: dim = equipos/2 = campeones/10                |         76 |        76 / 76 | OK

2026-12-03 04:09:29 INFO filas silver = hecho = mart: equipo_anio                     |        112 |      112 / 112 | OK

2026-12-03 04:09:29 INFO filas silver = hecho = mart: campeon_anio                    |        708 |      708 / 708 | OK

2026-12-03 04:09:29 INFO Verificación: 26 OK, 0 KO

2026-12-03 04:09:33 INFO Tarea verificar: ok en 21.1 s

2026-12-03 04:09:39 INFO Fin de la ejecución 20261203T040655-80377b: estado=ok, código de salida=0

Código de salida de la repetición: 0

¿Mismos recuentos?: True

+-------+---------+----------+------------+
|version|operation|insertadas|actualizadas|
+-------+---------+----------+------------+
|4      |MERGE    |0         |0           |
|3      |MERGE    |16        |1           |
|2      |RESTORE  |NULL      |NULL        |
+-------+---------+----------+------------+
only showing top 3 rows

wn_silver.equipo_anio        112
wn_silver.campeon_anio       708
wn_gold.dim_anio             7
wn_gold.dim_equipo           43
wn_gold.dim_campeon          156
wn_gold.dim_rol              6
wn_gold.fact_equipo_anio     112
wn_gold.fact_campeon_anio    708
wn_gold.mart_equipo_anio     112
wn_gold.mart_campeon_anio    708
wn_gold.mart_rol_anio        35
wn_gold.mart_region_anio     43

Sesión cerrada

```
