Estado: Acreditado — salidas del notebook ejecutado por el agente con nbconvert (Observado)

# F05 — Gold y marts (salidas del notebook)

Dimensiones, hechos, los 4 marts con winrate, Wilson y partidas, la vista vw_resumen_anio y la figura por región. Esto demuestra el modelo dimensional y los marts; no demuestra conclusiones deportivas (victorias de campeones estimadas).

Notebook: `notebooks/03_gold_marts.ipynb` (ejecutado con `jupyter nbconvert --to notebook --execute --inplace` dentro de `nexus-jupyter`). Se omiten los avisos de stderr de la JVM.

```text
dim_anio             6
dim_equipo           39
dim_campeon          152
dim_rol              6
fact_equipo_anio     {'operacion': 'create', 'insertadas': 96, 'actualizadas': 0}
fact_campeon_anio    {'operacion': 'create', 'insertadas': 600, 'actualizadas': 0}

mart_equipo_anio     96 filas
mart_campeon_anio    600 filas
mart_rol_anio        30 filas
mart_region_anio     37 filas
+---------+-----------------+-----------+
|namespace|tableName        |isTemporary|
+---------+-----------------+-----------+
|wn_gold  |dim_anio         |false      |
|wn_gold  |dim_campeon      |false      |
|wn_gold  |dim_equipo       |false      |
|wn_gold  |dim_rol          |false      |
|wn_gold  |fact_campeon_anio|false      |
|wn_gold  |fact_equipo_anio |false      |
|wn_gold  |mart_campeon_anio|false      |
|wn_gold  |mart_equipo_anio |false      |
|wn_gold  |mart_region_anio |false      |
|wn_gold  |mart_rol_anio    |false      |
|wn_gold  |vw_resumen_anio  |false      |
+---------+-----------------+-----------+


+--------------------+-------------------+------+--------+---------+-------+----------+----------+
|ranking_winrate_anio|equipo             |region|partidas|victorias|winrate|wilson_inf|wilson_sup|
+--------------------+-------------------+------+--------+---------+-------+----------+----------+
|1                   |KT Rolster         |LCK   |16      |12       |0.75   |0.505     |0.8982    |
|2                   |T1                 |LCK   |20      |14       |0.7    |0.481     |0.8545    |
|3                   |Gen.G              |LCK   |13      |8        |0.6154 |0.3552    |0.8229    |
|4                   |Anyone's Legend    |LPL   |10      |6        |0.6    |0.3127    |0.8318    |
|5                   |Hanwha Life Esports|LCK   |9       |5        |0.5556 |0.2666    |0.8112    |
|6                   |G2 Esports         |LEC   |10      |5        |0.5    |0.2366    |0.7634    |
|7                   |Top Esports        |LPL   |16      |7        |0.4375 |0.231     |0.6682    |
|8                   |Bilibili Gaming    |LPL   |8       |4        |0.5    |0.2152    |0.7848    |
|9                   |CTBC Flying Oyster |PCS   |12      |5        |0.4167 |0.1933    |0.6805    |
|10                  |Movistar KOI       |LEC   |10      |4        |0.4    |0.1682    |0.6873    |
|11                  |FlyQuest           |LCS   |8       |3        |0.375  |0.1368    |0.6943    |
|12                  |Team Secret Whales |VCS   |6       |2        |0.3333 |0.0968    |0.7       |
|13                  |Vivo Keyd Stars    |CBLOL |7       |2        |0.2857 |0.0822    |0.6411    |
|14                  |PSG Talon          |PCS   |5       |1        |0.2    |0.0362    |0.6245    |
|14                  |Fnatic             |LEC   |5       |1        |0.2    |0.0362    |0.6245    |
|14                  |100 Thieves        |LCS   |5       |1        |0.2    |0.0362    |0.6245    |
+--------------------+-------------------+------+--------+---------+-------+----------+----------+


+----------+-------+--------+-------------------+-------+----------+----------+
|campeon   |rol    |partidas|victorias_estimadas|winrate|wilson_inf|wilson_sup|
+----------+-------+--------+-------------------+-------+----------+----------+
|Ahri      |medio  |1       |1                  |1.0    |0.2065    |1.0       |
|Aurora    |top    |1       |1                  |1.0    |0.2065    |1.0       |
|Blitzcrank|soporte|1       |0                  |0.0    |0.0       |0.7935    |
|Elise     |soporte|1       |0                  |0.0    |0.0       |0.7935    |
|Gnar      |top    |1       |1                  |1.0    |0.2065    |1.0       |
|Gragas    |top    |1       |1                  |1.0    |0.2065    |1.0       |
|Gwen      |top    |1       |1                  |1.0    |0.2065    |1.0       |
|Ivern     |jungla |1       |0                  |0.0    |0.0       |0.7935    |
+----------+-------+--------+-------------------+-------+----------+----------+
only showing top 8 rows

+----+-------+------------+-------------------+------------------+-------------+------------------+----------------+------------------+---------------------------+--------------------------+----------+----------+
|anio|rol    |partidas_rol|campeones_distintos|concentracion_top3|kda_ponderado|dano_min_ponderado|cs_min_ponderado|campeon_mas_jugado|partidas_campeon_mas_jugado|winrate_campeon_mas_jugado|wilson_inf|wilson_sup|
+----+-------+------------+-------------------+------------------+-------------+------------------+----------------+------------------+---------------------------+--------------------------+----------+----------+
|2025|jungla |160         |18                 |0.4375            |3.84         |444.9             |6.78            |Xin Zhao          |28                         |0.6071                    |0.4241    |0.7643    |
|2025|medio  |160         |23                 |0.3938            |4.11         |706.84            |8.49            |Ryze              |22                         |0.3636                    |0.1973    |0.5705    |
|2025|soporte|160         |21                 |0.4               |3.71         |224.97            |1.01            |Alistar           |24                         |0.5417                    |0.3507    |0.7211    |
|2025|tirador|160         |20                 |0.3375            |4.42         |782.06            |9.17            |Corki             |21                         |0.5238                    |0.3237    |0.7166    |
|2025|top    |160         |20                 |0.4188            |3.17         |562.86            |7.73            |K'Sante           |26                         |0.3462                    |0.1941    |0.5378    |
+----+-------+------------+-------------------+------------------+-------------+------------------+----------------+------------------+---------------------------+--------------------------+----------+----------+


+----+------+-------+--------+---------+-------+----------+----------+------------------+
|anio|region|equipos|partidas|victorias|winrate|wilson_inf|wilson_sup|mejor_equipo      |
+----+------+-------+--------+---------+-------+----------+----------+------------------+
|2025|LCK   |4      |58      |39       |0.6724 |0.5442    |0.7792    |KT Rolster        |
|2025|LPL   |3      |34      |17       |0.5    |0.3407    |0.6593    |Anyone's Legend   |
|2025|LEC   |3      |25      |10       |0.4    |0.234     |0.5926    |G2 Esports        |
|2025|PCS   |2      |17      |6        |0.3529 |0.1731    |0.587     |CTBC Flying Oyster|
|2025|LCS   |2      |13      |4        |0.3077 |0.1268    |0.5763    |FlyQuest          |
|2025|VCS   |1      |6       |2        |0.3333 |0.0968    |0.7       |Team Secret Whales|
|2025|CBLOL |1      |7       |2        |0.2857 |0.0822    |0.6411    |Vivo Keyd Stars   |
+----+------+-------+--------+---------+-------+----------+----------+------------------+


+----+-----------+------------+-----------------------+------------+-------+----------+--------+
|anio|num_equipos|num_partidas|num_campeones_distintos|mejor_equipo|winrate|wilson_inf|partidas|
+----+-----------+------------+-----------------------+------------+-------+----------+--------+
|2020|16         |76          |80                     |Dplus Kia   |0.8235 |0.5897    |17      |
|2021|16         |83          |80                     |Dplus Kia   |0.7368 |0.5121    |19      |
|2022|16         |80          |94                     |T1          |0.7222 |0.4913    |18      |
|2023|16         |79          |87                     |T1          |0.8667 |0.6212    |15      |
|2024|16         |82          |90                     |T1          |0.7647 |0.5274    |17      |
|2025|16         |80          |102                    |KT Rolster  |0.75   |0.505     |16      |
+----+-----------+------------+-----------------------+------------+-------+----------+--------+


Figura guardada en docs/assets/figuras/f05_winrate_region.png

Sesión cerrada

```
