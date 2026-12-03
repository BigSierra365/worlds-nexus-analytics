Estado: Acreditado — salidas del notebook ejecutado por el agente con nbconvert (Observado)

# F04 — Silver y calidad (salidas del notebook)

Parte A: silver con datos reales 2020–2025 (leídas = válidas + cuarentena por fichero, tipado, métricas). Parte B: pruebas de fallo con la muestra (R2, R3, R7 a cuarentena; R8 detiene la carga). Esto demuestra la separación de válidos y rechazados y la parada ante R8 en los casos construidos; no demuestra que se detecte cualquier error posible.

Notebook: `notebooks/02_silver_calidad.ipynb` (ejecutado con `jupyter nbconvert --to notebook --execute --inplace` dentro de `nexus-jupyter`). Se omiten los avisos de stderr de la JVM.

```text
Ejecución: 20261203T030909-5cb25e
leidas: {'equipo_anio': 96, 'campeon_anio': 600}
equipo_anio: {'operacion': 'create', 'insertadas': 96, 'actualizadas': 0}
campeon_anio: {'operacion': 'create', 'insertadas': 600, 'actualizadas': 0}
cuarentena: {'equipo_anio': {'R1': 0, 'R2': 0, 'R3': 0, 'R4': 0, 'R6': 0, 'R7': 0}, 'campeon_anio': {'R1': 0, 'R2': 0, 'R3': 0, 'R4': 0, 'R5': 0, 'R6': 0}}
validas: {'equipo_anio': 96, 'campeon_anio': 600}

+-----------------------------+------+-------+-------------+------+
|_fichero_origen              |leidas|validas|en_cuarentena|cuadra|
+-----------------------------+------+-------+-------------+------+
|champions_2020_main_event.csv|92    |92     |0            |true  |
|champions_2021_main_event.csv|94    |94     |0            |true  |
|champions_2022_main_event.csv|103   |103    |0            |true  |
|champions_2023_main_event.csv|98    |98     |0            |true  |
|champions_2024_main_event.csv|104   |104    |0            |true  |
|champions_2025_main_event.csv|109   |109    |0            |true  |
|teams_2020_main_event.csv    |16    |16     |0            |true  |
|teams_2021_main_event.csv    |16    |16     |0            |true  |
|teams_2022_main_event.csv    |16    |16     |0            |true  |
|teams_2023_main_event.csv    |16    |16     |0            |true  |
|teams_2024_main_event.csv    |16    |16     |0            |true  |
|teams_2025_main_event.csv    |16    |16     |0            |true  |
+-----------------------------+------+-------+-------------+------+


+----+---------------+------+--------+---------+--------+----------+------------------+--------------------+
|anio|         equipo|region|partidas|victorias|derrotas|dif_oro_15|pct_primera_sangre|pct_dragon_ancestral|
+----+---------------+------+--------+---------+--------+----------+------------------+--------------------+
|2024|Bilibili Gaming|   LPL|      20|       13|       7|        89|            0.7000|                NULL|
|2024|      Dplus Kia|   LCK|       9|        3|       6|     -1175|            0.5600|              0.0000|
|2024|       FlyQuest|   LCS|      14|        7|       7|      -409|            0.2100|              1.0000|
|2024|         Fnatic|   LEC|       6|        2|       4|     -1807|            0.5000|              1.0000|
|2024|     G2 Esports|   LEC|       8|        3|       5|       465|            0.3800|              0.0000|
+----+---------------+------+--------+---------+--------+----------+------------------+--------------------+
only showing top 5 rows

+----+-------+--------+--------+-------+-------------+-------------------+
|anio|campeon|posicion|partidas|pct_ban|pct_victorias|victorias_estimadas|
+----+-------+--------+--------+-------+-------------+-------------------+
|2025|   Ahri|   medio|       1| 0.0250|       1.0000|                  1|
|2025|  Akali|   medio|       5| 0.0630|       0.4000|                  2|
|2025| Anivia|   medio|       4| 0.0000|       0.5000|                  2|
|2025|  Annie|   medio|       4| 0.1130|       0.0000|                  0|
|2025| Aurora|   medio|      16| 0.2630|       0.4400|                  7|
|2025|   Azir|   medio|      14| 0.6370|       0.5000|                  7|
+----+-------+--------+--------+-------+-------------+-------------------+
only showing top 6 rows

+------------+-----+---------+-------+----------+---------+
|     entidad|regla|revisados|validos|rechazados|resultado|
+------------+-----+---------+-------+----------+---------+
|campeon_anio|   R1|      600|    600|         0|       ok|
|campeon_anio|   R2|      600|    600|         0|       ok|
|campeon_anio|   R3|      600|    600|         0|       ok|
|campeon_anio|   R4|      600|    600|         0|       ok|
|campeon_anio|   R6|      600|    600|         0|       ok|
| equipo_anio|   R1|       96|     96|         0|       ok|
| equipo_anio|   R2|       96|     96|         0|       ok|
| equipo_anio|   R3|       96|     96|         0|       ok|
| equipo_anio|   R4|       96|     96|         0|       ok|
| equipo_anio|   R6|       96|     96|         0|       ok|
| equipo_anio|   R7|       96|     96|         0|       ok|
+------------+-----+---------+-------+----------+---------+


Muestra 2020–2025 en bronze: filas escritas 180 | omitidos 0
teams_2026_main_event.csv 11 filas | 3 filas sucias añadidas (R2, R3, R7)
champions_2026_main_event.csv 22 filas | copia exacta

Entrada de prueba en bronze: filas escritas 33

Cuarentena por regla: {'equipo_anio': {'R1': 0, 'R2': 1, 'R3': 1, 'R4': 0, 'R6': 0, 'R7': 1}, 'campeon_anio': {'R1': 0, 'R2': 0, 'R3': 0, 'R4': 0, 'R5': 0, 'R6': 0}}
Válidas: {'equipo_anio': 56, 'campeon_anio': 154}

+-----------+-----+---------------------+--------------------------------------------+-------------------------+
|entidad    |regla|clave                |motivo                                      |_fichero_origen          |
+-----------+-----+---------------------+--------------------------------------------+-------------------------+
|equipo_anio|R2   |2026|Equipo Prueba R2|valor no convertible en: partidas           |teams_2026_main_event.csv|
|equipo_anio|R3   |2026|Equipo Prueba R3|W+L (9) distinto de GP (8)                  |teams_2026_main_event.csv|
|equipo_anio|R7   |2026|Equipo Prueba R7|equipo sin mapeo de región: Equipo Prueba R7|teams_2026_main_event.csv|
+-----------+-----+---------------------+--------------------------------------------+-------------------------+


+-----+--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
|regla|registro                                                                                                                                                                                                                                                                                                                                                                                                                              |
+-----+--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+
|R7   |{"team":"Equipo Prueba R7","gp":"8","w":"1","l":"7","agt":"30.76","k":"88","d":"104","kd":"0.85","ckpm":"0.72","gpr":"-1.09","gspd":"-0.7%","egr":"35.6","mlr":"1.9","gd15":"-412","fb_pct":"34%","ft_pct":"65%","f3t_pct":"75%","ppg":"3.5","hld_pct":"44%","grb_pct":"20%","fd_pct":"9%","drg_pct":"38%","eld_pct":"7%","fbn_pct":"44%","bn_pct":"30%","lne_pct":"55.8%","jng_pct":"42.9%","wpm":"3.39","cwpm":"1.29","wcpm":"2.01"}|
+-----+--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------+


Equipos 2026 válidos en silver (8 reales de la muestra; las filas sucias no entran):

+----+-----+
|anio|count|
+----+-----+
|2026|    8|
+----+-----+


teams_2026_main_event.csv 4f8df4583d58 | 3 filas sucias añadidas (R2, R3, R7)
champions_2026_main_event.csv 190098adf8d6 | copia exacta
teams_2027_main_event.csv 247553e7ae15 | copia exacta con otro nombre (duplicado R8)

ParadaR8: R8 fichero duplicado: ['teams_2024_main_event.csv', 'teams_2027_main_event.csv'] tienen el mismo SHA-256 247553e7ae15…

Filas en wn_muestra_bronze.teams_raw antes: 59 | después: 59

+------------+-----+---------+-------+----------+------------+
|     entidad|regla|revisados|validos|rechazados|   resultado|
+------------+-----+---------+-------+----------+------------+
|campeon_anio|   R1|      154|    154|         0|          ok|
|campeon_anio|   R2|      154|    154|         0|          ok|
|campeon_anio|   R3|      154|    154|         0|          ok|
|campeon_anio|   R4|      154|    154|         0|          ok|
|campeon_anio|   R6|      154|    154|         0|          ok|
| equipo_anio|   R1|       59|     59|         0|          ok|
| equipo_anio|   R2|       59|     58|         1|con_rechazos|
| equipo_anio|   R3|       59|     58|         1|con_rechazos|
| equipo_anio|   R4|       59|     59|         0|          ok|
| equipo_anio|   R6|       59|     59|         0|          ok|
| equipo_anio|   R7|       59|     58|         1|con_rechazos|
|     fichero|   R8|        0|      0|         1|      parada|
+------------+-----+---------+-------+----------+------------+


Sesión cerrada

```
