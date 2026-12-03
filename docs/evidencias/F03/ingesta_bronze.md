Estado: Acreditado — salidas del notebook ejecutado por el agente con nbconvert (Observado)

# F03 — Ingesta bronze 2020–2025 (salidas del notebook)

Ficheros con su SHA-256, filas cargadas frente a la referencia, muestra de texto literal, repetición idempotente e historial Delta. Esto demuestra una carga fiel e idempotente; no demuestra calidad (F04).

Notebook: `notebooks/01_ingesta_bronze.ipynb` (ejecutado con `jupyter nbconvert --to notebook --execute --inplace` dentro de `nexus-jupyter`). Se omiten los avisos de stderr de la JVM.

```text
Años de la carga inicial: [2020, 2021, 2022, 2023, 2024, 2025]

champions_2020_main_event.csv      champions  2020  14f1fff10eb234fd1264f179b8ccdd35a539c4feaae0c968e83feaa1a55592e3
champions_2021_main_event.csv      champions  2021  ea5d640d6783ca7e8584822909830c5e723adc3d187a5009960b9e6f2b8c349d
champions_2022_main_event.csv      champions  2022  49cc3c7da2ec6a2c06318d4cf6809f1a1d62236cabfb56b586e60ea4ccfc0ea2
champions_2023_main_event.csv      champions  2023  87ecf2e064b11f51453a483cbfcfc610db8008b12cd7a90124c8ea2336e19b45
champions_2024_main_event.csv      champions  2024  1341e2438c4a1abb4b3516bf8babc58960cb8cabb7a340867eab0326fa78d025
champions_2025_main_event.csv      champions  2025  cb903307ac432ac148a01cdbd25f62c45fc12efefb3572627c11911402968557
teams_2020_main_event.csv          teams      2020  54f628cc69d9ee1cb7318d2e5de59a044142ab870ea07f9f46d06981e94597f7
teams_2021_main_event.csv          teams      2021  b65b1860c5fabed7a7f4e2c95b3e73941776b4e7ef035ad4435c485a91a4dcf1
teams_2022_main_event.csv          teams      2022  6d0c4854dcb82bcae313a937c8396a75e15dc3ce8d429dd02fa08187d6ffc2c2
teams_2023_main_event.csv          teams      2023  fd2027e50b1836dccc60a6ca8bb74129ee67bdbc38130b07004933b9b9a84be0
teams_2024_main_event.csv          teams      2024  0340df1af0e8e1f8c3ca099e6a07c28d2654003a656e18b3ee52271c5ea4f8eb
teams_2025_main_event.csv          teams      2025  f97215c4326f800cc5b1828732d3b0796654279d581c4c324fee2e094aa72781
Total: 12 ficheros

Ejecución: 20261203T025900-75a571
Ficheros cargados: 12 | omitidos (ya cargados): 0
Filas escritas: 696

fichero                            esperado  bronze  hash   resultado
champions_2020_main_event.csv            92      92  igual  OK
champions_2021_main_event.csv            94      94  igual  OK
champions_2022_main_event.csv           103     103  igual  OK
champions_2023_main_event.csv            98      98  igual  OK
champions_2024_main_event.csv           104     104  igual  OK
champions_2025_main_event.csv           109     109  igual  OK
teams_2020_main_event.csv                16      16  igual  OK
teams_2021_main_event.csv                16      16  igual  OK
teams_2022_main_event.csv                16      16  igual  OK
teams_2023_main_event.csv                16      16  igual  OK
teams_2024_main_event.csv                16      16  igual  OK
teams_2025_main_event.csv                16      16  igual  OK
RESULTADO GLOBAL: OK

+---------------+---+---+---+-----+------+-------+-------------------------+
|team           |gp |w  |l  |gd15 |fb_pct|eld_pct|_fichero_origen          |
+---------------+---+---+---+-----+------+-------+-------------------------+
|Bilibili Gaming|20 |13 |7  |89   |70%   |NULL   |teams_2024_main_event.csv|
|Dplus Kia      |9  |3  |6  |-1175|56%   |0%     |teams_2024_main_event.csv|
|FlyQuest       |14 |7  |7  |-409 |21%   |100%   |teams_2024_main_event.csv|
|Fnatic         |6  |2  |4  |-1807|50%   |100%   |teams_2024_main_event.csv|
|G2 Esports     |8  |3  |5  |465  |38%   |0%     |teams_2024_main_event.csv|
+---------------+---+---+---+-----+------+-------+-------------------------+
only showing top 5 rows

+------------+---+---+-----+-----+-----------------------------+
|champion    |pos|gp |b_pct|w_pct|_fichero_origen              |
+------------+---+---+-----+-----+-----------------------------+
|Lee Sin     |-  |0  |3.8% |-    |champions_2025_main_event.csv|
|Lillia      |-  |0  |1.3% |-    |champions_2025_main_event.csv|
|Pyke        |-  |0  |2.5% |-    |champions_2025_main_event.csv|
|Tristana    |-  |0  |2.5% |-    |champions_2025_main_event.csv|
|Twisted Fate|-  |0  |1.3% |-    |champions_2025_main_event.csv|
+------------+---+---+-----+-----+-----------------------------+
only showing top 5 rows

Antes: {'teams_raw': 96, 'champions_raw': 600}
Después: {'teams_raw': 96, 'champions_raw': 600}
Filas escritas en la repetición: 0 | omitidos: 12

teams_raw

+-------+------------+-----+
|version|operation   |filas|
+-------+------------+-----+
|1      |WRITE       |96   |
|0      |CREATE TABLE|NULL |
+-------+------------+-----+

champions_raw

+-------+------------+-----+
|version|operation   |filas|
+-------+------------+-----+
|1      |WRITE       |600  |
|0      |CREATE TABLE|NULL |
+-------+------------+-----+


Sesión cerrada

```
