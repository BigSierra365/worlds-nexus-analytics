Estado: Acreditado — salidas del notebook ejecutado por el agente con nbconvert (Observado)

# F05 — Conciliación origen-resultado y consultas de análisis (salidas del notebook)

CSV ↔ bronze por fichero, bronze ↔ silver + cuarentena por año, partidas por año en gold, filas y sumas silver ↔ hechos ↔ marts, y consultas de análisis A1–A4. Esto demuestra que no se pierden ni duplican filas; no demuestra que los valores de origen sean correctos.

Notebook: `notebooks/04_consultas_origen_resultado.ipynb` (ejecutado con `jupyter nbconvert --to notebook --execute --inplace` dentro de `nexus-jupyter`). Se omiten los avisos de stderr de la JVM.

```text
champions_2020_main_event.csv      csv=  92 bronze=  92 OK
champions_2021_main_event.csv      csv=  94 bronze=  94 OK
champions_2022_main_event.csv      csv= 103 bronze= 103 OK
champions_2023_main_event.csv      csv=  98 bronze=  98 OK
champions_2024_main_event.csv      csv= 104 bronze= 104 OK
champions_2025_main_event.csv      csv= 109 bronze= 109 OK
teams_2020_main_event.csv          csv=  16 bronze=  16 OK
teams_2021_main_event.csv          csv=  16 bronze=  16 OK
teams_2022_main_event.csv          csv=  16 bronze=  16 OK
teams_2023_main_event.csv          csv=  16 bronze=  16 OK
teams_2024_main_event.csv          csv=  16 bronze=  16 OK
teams_2025_main_event.csv          csv=  16 bronze=  16 OK
12/12 ficheros cuadran


[C1] Bronze vigente frente a silver + cuarentena, por entidad y año (última validación)

+------------+----+------+------+----------+---------+
|entidad     |anio|bronze|silver|cuarentena|resultado|
+------------+----+------+------+----------+---------+
|campeon_anio|2020|92    |92    |0         |OK       |
|campeon_anio|2021|94    |94    |0         |OK       |
|campeon_anio|2022|103   |103   |0         |OK       |
|campeon_anio|2023|98    |98    |0         |OK       |
|campeon_anio|2024|104   |104   |0         |OK       |
|campeon_anio|2025|109   |109   |0         |OK       |
|equipo_anio |2020|16    |16    |0         |OK       |
|equipo_anio |2021|16    |16    |0         |OK       |
|equipo_anio |2022|16    |16    |0         |OK       |
|equipo_anio |2023|16    |16    |0         |OK       |
|equipo_anio |2024|16    |16    |0         |OK       |
|equipo_anio |2025|16    |16    |0         |OK       |
+------------+----+------+------+----------+---------+


Comprobaciones KO: 0

[C2] Partidas por año: dim_anio frente a hechos de equipos (GP/2) y de campeones (GP/10)

+----+------------+----------------------+------------------------+---------+
|anio|num_partidas|partidas_desde_equipos|partidas_desde_campeones|resultado|
+----+------------+----------------------+------------------------+---------+
|2020|76          |76.0                  |76.0                    |OK       |
|2021|83          |83.0                  |83.0                    |OK       |
|2022|80          |80.0                  |80.0                    |OK       |
|2023|79          |79.0                  |79.0                    |OK       |
|2024|82          |82.0                  |82.0                    |OK       |
|2025|80          |80.0                  |80.0                    |OK       |
+----+------------+----------------------+------------------------+---------+


Comprobaciones KO: 0

[C3] Filas y sumas: silver frente a hechos y marts

+------------------------------------------------------------------------------------+------+-----+-----+
|comprobacion                                                                        |silver|gold |mart |
+------------------------------------------------------------------------------------+------+-----+-----+
|equipos: filas silver = hechos = mart                                               |96    |96   |96   |
|campeones: filas silver = hechos = mart                                             |600   |600  |600  |
|equipos: suma de kills silver = hechos = mart (kills/partida × partidas, redondeado)|12627 |12627|12627|
|campeones: suma de partidas silver = hechos = mart                                  |4800  |4800 |4800 |
+------------------------------------------------------------------------------------+------+-----+-----+


[A1] Mejores equipos por año según el límite inferior de Wilson (con partidas suficientes)

+----+---------------+------+--------+---------+-------+----------+----------+
|anio|equipo         |region|partidas|victorias|winrate|wilson_inf|wilson_sup|
+----+---------------+------+--------+---------+-------+----------+----------+
|2020|Dplus Kia      |LCK   |17      |14       |0.8235 |0.5897    |0.9381    |
|2020|Suning         |LPL   |19      |12       |0.6316 |0.4104    |0.8085    |
|2020|Top Esports    |LPL   |15      |9        |0.6    |0.3575    |0.8018    |
|2021|Dplus Kia      |LCK   |19      |14       |0.7368 |0.5121    |0.8819    |
|2021|T1             |LCK   |14      |10       |0.7143 |0.4535    |0.8828    |
|2021|EDward Gaming  |LPL   |21      |13       |0.619  |0.4088    |0.7925    |
|2022|T1             |LCK   |18      |13       |0.7222 |0.4913    |0.875     |
|2022|Kiwoom DRX     |LCK   |21      |14       |0.6667 |0.4537    |0.8281    |
|2022|JD Gaming      |LPL   |14      |10       |0.7143 |0.4535    |0.8828    |
|2023|T1             |LCK   |15      |13       |0.8667 |0.6212    |0.9626    |
|2023|Weibo Gaming   |LPL   |19      |11       |0.5789 |0.3628    |0.7686    |
|2023|JD Gaming      |LPL   |13      |8        |0.6154 |0.3552    |0.8229    |
|2024|T1             |LCK   |17      |13       |0.7647 |0.5274    |0.9045    |
|2024|Bilibili Gaming|LPL   |20      |13       |0.65   |0.4329    |0.8188    |
|2024|Gen.G          |LCK   |14      |8        |0.5714 |0.3259    |0.7862    |
|2025|KT Rolster     |LCK   |16      |12       |0.75   |0.505     |0.8982    |
|2025|T1             |LCK   |20      |14       |0.7    |0.481     |0.8545    |
|2025|Gen.G          |LCK   |13      |8        |0.6154 |0.3552    |0.8229    |
+----+---------------+------+--------+---------+-------+----------+----------+


[A2] Campeones con mayor presencia en el último año disponible (winrate con GP visible)

+----+-------+-------+--------+-------------+-------+-------+----------+----------+
|anio|campeon|rol    |partidas|pct_presencia|pct_ban|winrate|wilson_inf|wilson_sup|
+----+-------+-------+--------+-------------+-------+-------+----------+----------+
|2025|Yunara |tirador|15      |0.8880       |0.7000 |0.6667 |0.4171    |0.8482    |
|2025|Azir   |medio  |14      |0.8130       |0.6370 |0.5    |0.268     |0.732     |
|2025|Orianna|medio  |19      |0.8000       |0.5630 |0.5789 |0.3628    |0.7686    |
|2025|Poppy  |soporte|8       |0.7000       |0.5380 |0.875  |0.5291    |0.9776    |
|2025|Poppy  |top    |3       |0.7000       |0.5380 |0.6667 |0.2077    |0.9385    |
|2025|Poppy  |jungla |2       |0.7000       |0.5380 |0.5    |0.0945    |0.9055    |
|2025|Neeko  |soporte|19      |0.6880       |0.4500 |0.6316 |0.4104    |0.8085    |
|2025|Sion   |top    |21      |0.6500       |0.3880 |0.6667 |0.4537    |0.8281    |
|2025|Alistar|soporte|24      |0.6130       |0.3130 |0.5417 |0.3507    |0.7211    |
|2025|Wukong |jungla |21      |0.6130       |0.3500 |0.5714 |0.3655    |0.7553    |
+----+-------+-------+--------+-------------+-------+-------+----------+----------+


[A3] Diversidad y concentración por rol en el último año disponible

+----+-------+------------+-------------------+------------------+-------------+------------------+---------------------------+--------------------------+----------+----------+
|anio|rol    |partidas_rol|campeones_distintos|concentracion_top3|kda_ponderado|campeon_mas_jugado|partidas_campeon_mas_jugado|winrate_campeon_mas_jugado|wilson_inf|wilson_sup|
+----+-------+------------+-------------------+------------------+-------------+------------------+---------------------------+--------------------------+----------+----------+
|2025|jungla |160         |18                 |0.4375            |3.84         |Xin Zhao          |28                         |0.6071                    |0.4241    |0.7643    |
|2025|medio  |160         |23                 |0.3938            |4.11         |Ryze              |22                         |0.3636                    |0.1973    |0.5705    |
|2025|soporte|160         |21                 |0.4               |3.71         |Alistar           |24                         |0.5417                    |0.3507    |0.7211    |
|2025|tirador|160         |20                 |0.3375            |4.42         |Corki             |21                         |0.5238                    |0.3237    |0.7166    |
|2025|top    |160         |20                 |0.4188            |3.17         |K'Sante           |26                         |0.3462                    |0.1941    |0.5378    |
+----+-------+------------+-------------------+------------------+-------------+------------------+---------------------------+--------------------------+----------+----------+


[A4] Rendimiento por región y año (winrate con intervalo y partidas)

+----+------+-------+--------+---------+-------+----------+----------+---------------+
|anio|region|equipos|partidas|victorias|winrate|wilson_inf|wilson_sup|mejor_equipo   |
+----+------+-------+--------+---------+-------+----------+----------+---------------+
|2020|LCK   |3      |35      |23       |0.6571 |0.4915    |0.7917    |Dplus Kia      |
|2021|LCK   |4      |59      |38       |0.6441 |0.5166    |0.754     |Dplus Kia      |
|2022|LCK   |4      |67      |44       |0.6567 |0.5373    |0.7591    |T1             |
|2023|LCK   |4      |44      |29       |0.6591 |0.5114    |0.7812    |T1             |
|2024|LCK   |4      |52      |30       |0.5769 |0.4419    |0.7013    |T1             |
|2025|LCK   |4      |58      |39       |0.6724 |0.5442    |0.7792    |KT Rolster     |
|2020|LCS   |3      |18      |6        |0.3333 |0.1628    |0.5625    |FlyQuest       |
|2021|LCS   |3      |23      |9        |0.3913 |0.2216    |0.5921    |100 Thieves    |
|2022|LCS   |3      |18      |3        |0.1667 |0.0584    |0.3922    |100 Thieves    |
|2023|LCS   |3      |19      |7        |0.3684 |0.1915    |0.5896    |NRG            |
|2024|LCS   |2      |24      |12       |0.5    |0.3143    |0.6857    |FlyQuest       |
|2025|LCS   |2      |13      |4        |0.3077 |0.1268    |0.5763    |FlyQuest       |
|2020|LEC   |3      |31      |15       |0.4839 |0.3197    |0.6516    |G2 Esports     |
|2021|LEC   |3      |25      |8        |0.32   |0.172     |0.5159    |MAD Lions KOI  |
|2022|LEC   |3      |22      |7        |0.3182 |0.1636    |0.5268    |Rogue          |
|2023|LEC   |4      |27      |8        |0.2963 |0.1585    |0.4848    |Fnatic         |
|2024|LEC   |3      |19      |6        |0.3158 |0.1536    |0.5399    |G2 Esports     |
|2025|LEC   |3      |25      |10       |0.4    |0.234     |0.5926    |G2 Esports     |
|2020|LPL   |4      |50      |29       |0.58   |0.4423    |0.7063    |Suning         |
|2021|LPL   |4      |47      |25       |0.5319 |0.3923    |0.6667    |EDward Gaming  |
|2022|LPL   |4      |41      |24       |0.5854 |0.4337    |0.7224    |JD Gaming      |
|2023|LPL   |4      |61      |33       |0.541  |0.4172    |0.6599    |Weibo Gaming   |
|2024|LPL   |4      |52      |30       |0.5769 |0.4419    |0.7013    |Bilibili Gaming|
|2025|LPL   |3      |34      |17       |0.5    |0.3407    |0.6593    |Anyone's Legend|
+----+------+-------+--------+---------+-------+----------+----------+---------------+


wn_silver.equipo_anio        96
wn_silver.campeon_anio       600
wn_gold.dim_anio             6
wn_gold.dim_equipo           39
wn_gold.dim_campeon          152
wn_gold.dim_rol              6
wn_gold.fact_equipo_anio     96
wn_gold.fact_campeon_anio    600
wn_gold.mart_equipo_anio     96
wn_gold.mart_campeon_anio    600
wn_gold.mart_rol_anio        30
wn_gold.mart_region_anio     37

Sesión cerrada

```
