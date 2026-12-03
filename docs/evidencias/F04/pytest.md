Estado: Acreditado — salida literal de un comando ejecutado por el agente (Observado)

# F04 — Tests (sin Spark y con Spark)

Un caso que pasa y otro que falla por regla (R1–R8), parseo de porcentajes, nulos y negativos, mapeo de posición y año, y MERGE idempotente de silver.

Fecha: 2026-12-03 04:14:43 +0100 · Código de salida: 0

```bash
docker exec -w /opt/proyecto -e PYTHONPATH=/opt/proyecto/src nexus-jupyter python3 -m pytest -v 2>&1 | grep -E 'PASSED|FAILED|ERROR|passed|failed'
```

```text
tests/test_calidad.py::test_r8_lote_correcto_no_para PASSED              [  3%]
tests/test_calidad.py::test_r8_duplicado_en_el_lote_para PASSED          [  6%]
tests/test_calidad.py::test_r8_duplicado_de_uno_ya_cargado_para PASSED   [ 10%]
tests/test_calidad.py::test_r8_deriva_de_esquema_para PASSED             [ 13%]
tests/test_calidad.py::test_muestra_limpia_pasa_todas_las_reglas PASSED  [ 16%]
tests/test_calidad.py::test_r1_clave_repetida PASSED                     [ 20%]
tests/test_calidad.py::test_r2_valor_no_convertible PASSED               [ 23%]
tests/test_calidad.py::test_r3_victorias_mas_derrotas_distinto_de_partidas PASSED [ 26%]
tests/test_calidad.py::test_r3_campeon_con_posicion_y_sin_partidas PASSED [ 30%]
tests/test_calidad.py::test_r3_porcentaje_fuera_de_rango PASSED          [ 33%]
tests/test_calidad.py::test_r4_partidas_no_cuadran_rechaza_el_anio PASSED [ 36%]
tests/test_calidad.py::test_r5_campeon_fuera_de_la_lista PASSED          [ 40%]
tests/test_calidad.py::test_r6_equipos_fuera_de_rango PASSED             [ 43%]
tests/test_calidad.py::test_r7_equipo_sin_region PASSED                  [ 46%]
tests/test_transformaciones.py::test_anio_desde_nombre_valido PASSED     [ 50%]
tests/test_transformaciones.py::test_anio_desde_nombre_invalido[teams_24_main_event.csv] PASSED [ 53%]
tests/test_transformaciones.py::test_anio_desde_nombre_invalido[equipos_2024.csv] PASSED [ 56%]
tests/test_transformaciones.py::test_anio_desde_nombre_invalido[teams_2024_main_event.txt] PASSED [ 60%]
tests/test_transformaciones.py::test_cabeceras_reales_cumplen_contrato PASSED [ 63%]
tests/test_transformaciones.py::test_cabecera_con_deriva_se_detecta PASSED [ 66%]
tests/test_transformaciones.py::test_sha256_fichero PASSED               [ 70%]
tests/test_transformaciones.py::test_parsear_anios PASSED                [ 73%]
tests/test_transformaciones.py::test_generador_muestra_determinista PASSED [ 76%]
tests/test_transformaciones.py::test_expected_counts_estructura PASSED   [ 80%]
tests/test_transformaciones.py::test_expected_counts_coincide_con_raw PASSED [ 83%]
tests/test_transformaciones.py::test_sentencias_sql_catalogo_sustituye_variables PASSED [ 86%]
tests/test_transformaciones.py::test_bronze_ingesta_texto_literal_e_idempotente PASSED [ 90%]
tests/test_transformaciones.py::test_parseo_porcentajes_nulos_y_negativos PASSED [ 93%]
tests/test_transformaciones.py::test_mapeo_posicion_y_anio PASSED        [ 96%]
tests/test_transformaciones.py::test_silver_merge_idempotente_y_correccion PASSED [100%]
======================== 30 passed in 86.28s (0:01:26) =========================
```
