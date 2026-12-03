# Aviso sobre los datos (DATA_NOTICE)

## Fuente

Los 14 ficheros de `raw/` son las tablas **agregadas** *Team Stats* y *Champion Stats* del
**Main Event de los Worlds de League of Legends 2020–2026**, descargadas de
**Oracle's Elixir** (https://oracleselixir.com), un servicio de estadísticas de esports de
Tim Sevenhuysen.

- **Titularidad:** los datos y sus derechos pertenecen a sus titulares (Oracle's Elixir y, en su
  caso, Riot Games). Este repositorio es un **trabajo académico** (Práctica 17, DP-750) sin fines
  comerciales.
- **Redistribución:** no se han encontrado términos de redistribución publicados por Oracle's
  Elixir. Se publican aquí sin modificar, con atribución, por decisión del autor (D-01), y **se
  retirarán si el titular lo pide** (limitación LIM-05 en `docs/INCIDENCIAS.md`).
- **Fecha de descarga:** no registrada en el repositorio. *Pendiente* de que el autor la comunique;
  la fecha de modificación de los ficheros en disco no la acredita (git la reescribe al hacer
  checkout).
- **Incidencia previa:** dos ficheros Team Stats descargados al principio estaban duplicados
  (2022 = 2023 y 2024 = 2025 por md5) y se volvieron a descargar (INC-01). Los ficheros actuales
  no tienen duplicados (ver tabla).

## Reglas de uso en el proyecto

- `raw/` es de **solo lectura**: el pipeline nunca escribe, renombra ni borra estos ficheros.
  Los ficheros derivados (corregidos, duplicados o con errores para las pruebas) se crean en
  `data/lake/entrada/`, que no se sube al repositorio.
- `.gitattributes` declara `*.csv -text` para que git no convierta los saltos de línea y los
  SHA-256 se mantengan en cualquier clon.

## Ficheros y SHA-256

Calculados con el módulo `csv` de Python y `hashlib` (evidencia:
`docs/evidencias/F00/conteos_referencia.md`; referencia: `docs/expected_counts.json`).

| Fichero | Año | Filas de datos | SHA-256 |
|---|---|---|---|
| `raw/champions/champions_2020_main_event.csv` | 2020 | 92 | `14f1fff10eb234fd1264f179b8ccdd35a539c4feaae0c968e83feaa1a55592e3` |
| `raw/champions/champions_2021_main_event.csv` | 2021 | 94 | `ea5d640d6783ca7e8584822909830c5e723adc3d187a5009960b9e6f2b8c349d` |
| `raw/champions/champions_2022_main_event.csv` | 2022 | 103 | `49cc3c7da2ec6a2c06318d4cf6809f1a1d62236cabfb56b586e60ea4ccfc0ea2` |
| `raw/champions/champions_2023_main_event.csv` | 2023 | 98 | `87ecf2e064b11f51453a483cbfcfc610db8008b12cd7a90124c8ea2336e19b45` |
| `raw/champions/champions_2024_main_event.csv` | 2024 | 104 | `1341e2438c4a1abb4b3516bf8babc58960cb8cabb7a340867eab0326fa78d025` |
| `raw/champions/champions_2025_main_event.csv` | 2025 | 109 | `cb903307ac432ac148a01cdbd25f62c45fc12efefb3572627c11911402968557` |
| `raw/champions/champions_2026_main_event.csv` | 2026 | 108 | `3543256cf51c859043a5a697a34da47580533bd946cdd2cff9121836706172f2` |
| `raw/teams/teams_2020_main_event.csv` | 2020 | 16 | `54f628cc69d9ee1cb7318d2e5de59a044142ab870ea07f9f46d06981e94597f7` |
| `raw/teams/teams_2021_main_event.csv` | 2021 | 16 | `b65b1860c5fabed7a7f4e2c95b3e73941776b4e7ef035ad4435c485a91a4dcf1` |
| `raw/teams/teams_2022_main_event.csv` | 2022 | 16 | `6d0c4854dcb82bcae313a937c8396a75e15dc3ce8d429dd02fa08187d6ffc2c2` |
| `raw/teams/teams_2023_main_event.csv` | 2023 | 16 | `fd2027e50b1836dccc60a6ca8bb74129ee67bdbc38130b07004933b9b9a84be0` |
| `raw/teams/teams_2024_main_event.csv` | 2024 | 16 | `0340df1af0e8e1f8c3ca099e6a07c28d2654003a656e18b3ee52271c5ea4f8eb` |
| `raw/teams/teams_2025_main_event.csv` | 2025 | 16 | `f97215c4326f800cc5b1828732d3b0796654279d581c4c324fee2e094aa72781` |
| `raw/teams/teams_2026_main_event.csv` | 2026 | 16 | `473df5311acc93ec07fea84b38238e0f2fb3abcc6c4a90a8f4e0f972fdcc4d26` |

## Muestra sintética (`data/sample/`)

`data/sample/` contiene 14 CSV **ficticios** (equipos `Muestra Equipo NN`, campeones
`Campeon Muestra NN`) con exactamente el mismo formato que los de origen. Se generan con
`python3 scripts/generar_muestra.py --seed 750` y sirven para el CI y para una reproducción rápida.
Sus cifras no representan ningún resultado real.
