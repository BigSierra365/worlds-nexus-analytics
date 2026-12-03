Estado: Acreditado — salidas literales de la reproducción desde una copia limpia (Observado)

# F10 — Reproducción desde una copia limpia

Copia de los ficheros que se entregan (`git ls-files -co --exclude-standard`) en una carpeta nueva, sin `data/lake`, levantada como un proyecto Compose aparte (`docker compose -p wn-repro up -d --build`) para tener un volumen de metastore vacío (`wn-repro_metastore`). Fecha: 2026-12-03. Las barras de progreso de Spark se han quitado de las salidas; el resto es literal y recortado con `[...]`.

## Arranque del clúster desde la copia limpia (proyecto Compose `wn-repro`)

```text
2026-12-03 11:28:19 +0100
 Image spark-curso:4.1.4-delta Building 
[...]
 Container nexus-worker-2 Starting 
 Container nexus-worker-1 Starting 
 Container nexus-worker-3 Starting 
 Container nexus-worker-2 Started 
 Container nexus-worker-1 Started 
 Container nexus-worker-3 Started 
 Container nexus-jupyter Starting 
 Container nexus-jupyter Started 

real	0m3.267s
user	0m0.107s
sys	0m0.030s
```

## Smoke test de Delta

```text
$ docker exec nexus-jupyter python3 /opt/proyecto/docker/smoke_test_delta.py
Inicio: 2026-12-03 11:28:34 +0100
[...]

                                                                                
SMOKE TEST DELTA: OK | spark 4.1.4 | versiones: [1, 0]
Fin: 2026-12-03 11:29:12 +0100 · duración: 38 s · código de salida: 0
```

## Recuentos de referencia regenerados desde `raw/`

```text
$ docker exec -w /opt/proyecto nexus-jupyter python3 scripts/verify.py --generar-referencia --dataset todos
Inicio: 2026-12-03 11:29:12 +0100
[...]
teams_2023_main_event.csv                8  56101d0acc7d19ad7f4b6e3c44342a7c916984e981291a9e458095aca6d43ef4
teams_2024_main_event.csv                8  247553e7ae158383a59127d466c3da7019a8156aaad1f3a74c7dfc36ae9b85c6
teams_2025_main_event.csv                8  79625177e2d7e903f73a9c3ed43645bb99ad50932ad35f31266ca37c6d5c4833
teams_2026_main_event.csv                8  4400f6702f9206ec888a2a1f0e0eaab5d7feb4900ece6930460f89e91de175e6
año    equipos  camp. baneados part.(eq) part.(camp)  R4
2020         8     22        2      12.0        12.0  cuadra
2021         8     23        3      14.0        14.0  cuadra
2022         8     21        1      16.0        16.0  cuadra
2023         8     22        2      18.0        18.0  cuadra
2024         8     23        3      20.0        20.0  cuadra
2025         8     21        1      22.0        22.0  cuadra
2026         8     22        2      24.0        24.0  cuadra
Referencia escrita en docs/expected_counts.json
Fin: 2026-12-03 11:29:13 +0100 · duración: 1 s · código de salida: 0
```

## Tests (39, con y sin Spark)

```text
$ docker exec -w /opt/proyecto -e PYTHONPATH=/opt/proyecto/src nexus-jupyter python3 -m pytest -q -p no:cacheprovider
Inicio: 2026-12-03 11:29:21 +0100
.......................................                                  [100%]
39 passed in 200.33s (0:03:20)
Fin: 2026-12-03 11:32:43 +0100 · duración: 202 s · código de salida: 0
```

## Pipeline con la muestra

```text
$ docker exec -w /opt/proyecto -e PYTHONPATH=/opt/proyecto/src nexus-jupyter python3 -m worlds_nexus.run_pipeline --config config/pipeline.yaml --dataset sample
Inicio: 2026-12-03 11:32:48 +0100
[...]
2026-12-03 10:36:05 INFO bronze vigente = silver + cuarentena: campeon_anio           |        154 |        154 + 0 | OK
2026-12-03 10:36:05 INFO partidas 2020: dim = equipos/2 = campeones/10                |         12 |        12 / 12 | OK
2026-12-03 10:36:05 INFO partidas 2021: dim = equipos/2 = campeones/10                |         14 |        14 / 14 | OK
2026-12-03 10:36:05 INFO partidas 2022: dim = equipos/2 = campeones/10                |         16 |        16 / 16 | OK
2026-12-03 10:36:05 INFO partidas 2023: dim = equipos/2 = campeones/10                |         18 |        18 / 18 | OK
2026-12-03 10:36:05 INFO partidas 2024: dim = equipos/2 = campeones/10                |         20 |        20 / 20 | OK
2026-12-03 10:36:05 INFO partidas 2025: dim = equipos/2 = campeones/10                |         22 |        22 / 22 | OK
2026-12-03 10:36:05 INFO partidas 2026: dim = equipos/2 = campeones/10                |         24 |        24 / 24 | OK
2026-12-03 10:36:05 INFO filas silver = hecho = mart: equipo_anio                     |         56 |        56 / 56 | OK
2026-12-03 10:36:05 INFO filas silver = hecho = mart: campeon_anio                    |        154 |      154 / 154 | OK
2026-12-03 10:36:05 INFO Verificación: 25 OK, 0 KO
2026-12-03 10:36:06 INFO Tarea verificar: ok en 13.9 s
2026-12-03 10:36:09 INFO Fin de la ejecución 20261203T103249-57fc85: estado=ok, código de salida=0
Fin: 2026-12-03 11:36:11 +0100 · duración: 203 s · código de salida: 0
```

## Pipeline con los datos reales desde cero (`--full-refresh`)

```text
$ docker exec -w /opt/proyecto -e PYTHONPATH=/opt/proyecto/src nexus-jupyter python3 -m worlds_nexus.run_pipeline --config config/pipeline.yaml --dataset real --full-refresh --pausa-ui 150
Inicio: 2026-12-03 11:36:19 +0100
[...]
2026-12-03 10:40:51 INFO recuento esperado: wn_silver.campeon_anio                    |        708 |            708 | OK
2026-12-03 10:40:51 INFO recuento esperado: wn_gold.dim_anio                          |          7 |              7 | OK
2026-12-03 10:40:51 INFO recuento esperado: wn_gold.dim_equipo                        |         43 |             43 | OK
2026-12-03 10:40:51 INFO recuento esperado: wn_gold.dim_campeon                       |        156 |            156 | OK
2026-12-03 10:40:51 INFO recuento esperado: wn_gold.dim_rol                           |          6 |              6 | OK
2026-12-03 10:40:51 INFO recuento esperado: wn_gold.fact_equipo_anio                  |        112 |            112 | OK
2026-12-03 10:40:51 INFO recuento esperado: wn_gold.fact_campeon_anio                 |        708 |            708 | OK
2026-12-03 10:40:51 INFO recuento esperado: wn_gold.mart_equipo_anio                  |        112 |            112 | OK
2026-12-03 10:40:51 INFO recuento esperado: wn_gold.mart_campeon_anio                 |        708 |            708 | OK
2026-12-03 10:40:51 INFO recuento esperado: wn_gold.mart_rol_anio                     |         35 |             35 | OK
2026-12-03 10:40:51 INFO recuento esperado: wn_gold.mart_region_anio                  |         43 |             43 | OK
2026-12-03 10:40:51 INFO Verificación: 37 OK, 0 KO
2026-12-03 10:40:53 INFO Tarea verificar: ok en 24.6 s
2026-12-03 10:40:57 INFO Fin de la ejecución 20261203T103620-42c341: estado=ok, código de salida=0
2026-12-03 10:40:57 INFO Pausa de 150 s para consultar la Spark UI
Fin: 2026-12-03 11:43:29 +0100 · duración: 430 s · código de salida: 0
```

## Notebooks 00–07 ejecutados en orden con nbconvert

| Notebook | Duración y código de salida |
|---|---|
| `00_entorno.ipynb` | duración: 35 s · código de salida: 0 |
| `01_ingesta_bronze.ipynb` | duración: 53 s · código de salida: 0 |
| `02_silver_calidad.ipynb` | duración: 214 s · código de salida: 0 |
| `03_gold_marts.ipynb` | duración: 155 s · código de salida: 0 |
| `04_consultas_origen_resultado.ipynb` | duración: 109 s · código de salida: 0 |
| `05_carga_incremental.ipynb` | duración: 468 s · código de salida: 0 |
| `06_seguridad_gobierno.ipynb` | duración: 81 s · código de salida: 0 |
| `07_optimizacion.ipynb` | duración: 143 s · código de salida: 0 |

## Comparación de la referencia

`docs/expected_counts.json` regenerado en la copia limpia es idéntico al versionado salvo el campo `generado` (fecha de generación).
