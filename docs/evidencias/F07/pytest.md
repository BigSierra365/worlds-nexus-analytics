Estado: Acreditado — salida literal de un comando ejecutado por el agente (Observado)

# F07 — Tests

Todos los tests: incluye CLI y el extremo a extremo del pipeline con la muestra (ok, reintento y fallo con tareas omitidas).

Fecha: 2026-12-03 04:50:21 +0100 · Código de salida: 0

```bash
docker exec -w /opt/proyecto -e PYTHONPATH=/opt/proyecto/src nexus-jupyter python3 -m pytest -v 2>&1 | grep -E 'PASSED|FAILED|ERROR|passed|failed'
```

```text
tests/test_calidad.py::test_r8_lote_correcto_no_para PASSED              [  2%]
tests/test_calidad.py::test_r8_duplicado_en_el_lote_para PASSED          [  5%]
tests/test_calidad.py::test_r8_duplicado_de_uno_ya_cargado_para PASSED   [  7%]
tests/test_calidad.py::test_r8_deriva_de_esquema_para PASSED             [ 10%]
tests/test_calidad.py::test_muestra_limpia_pasa_todas_las_reglas PASSED  [ 12%]
tests/test_calidad.py::test_r1_clave_repetida PASSED                     [ 15%]
tests/test_calidad.py::test_r2_valor_no_convertible PASSED               [ 17%]
tests/test_calidad.py::test_r3_victorias_mas_derrotas_distinto_de_partidas PASSED [ 20%]
tests/test_calidad.py::test_r3_campeon_con_posicion_y_sin_partidas PASSED [ 23%]
tests/test_calidad.py::test_r3_porcentaje_fuera_de_rango PASSED          [ 25%]
tests/test_calidad.py::test_r4_partidas_no_cuadran_rechaza_el_anio PASSED [ 28%]
tests/test_calidad.py::test_r5_campeon_fuera_de_la_lista PASSED          [ 30%]
tests/test_calidad.py::test_r6_equipos_fuera_de_rango PASSED             [ 33%]
tests/test_calidad.py::test_r7_equipo_sin_region PASSED                  [ 35%]
tests/test_pipeline.py::test_orden_de_tareas PASSED                      [ 38%]
tests/test_pipeline.py::test_parseo_de_argumentos PASSED                 [ 41%]
tests/test_pipeline.py::test_argumentos_invalidos_devuelven_4[argv0] PASSED [ 43%]
tests/test_pipeline.py::test_argumentos_invalidos_devuelven_4[argv1] PASSED [ 46%]
tests/test_pipeline.py::test_argumentos_invalidos_devuelven_4[argv2] PASSED [ 48%]
tests/test_pipeline.py::test_argumentos_invalidos_devuelven_4[argv3] PASSED [ 51%]
tests/test_pipeline.py::test_pipeline_extremo_a_extremo_con_la_muestra PASSED [ 53%]
tests/test_transformaciones.py::test_anio_desde_nombre_valido PASSED     [ 56%]
tests/test_transformaciones.py::test_anio_desde_nombre_invalido[teams_24_main_event.csv] PASSED [ 58%]
tests/test_transformaciones.py::test_anio_desde_nombre_invalido[equipos_2024.csv] PASSED [ 61%]
tests/test_transformaciones.py::test_anio_desde_nombre_invalido[teams_2024_main_event.txt] PASSED [ 64%]
tests/test_transformaciones.py::test_cabeceras_reales_cumplen_contrato PASSED [ 66%]
tests/test_transformaciones.py::test_cabecera_con_deriva_se_detecta PASSED [ 69%]
tests/test_transformaciones.py::test_sha256_fichero PASSED               [ 71%]
tests/test_transformaciones.py::test_parsear_anios PASSED                [ 74%]
tests/test_transformaciones.py::test_generador_muestra_determinista PASSED [ 76%]
tests/test_transformaciones.py::test_expected_counts_estructura PASSED   [ 79%]
tests/test_transformaciones.py::test_expected_counts_coincide_con_raw PASSED [ 82%]
tests/test_transformaciones.py::test_sentencias_sql_catalogo_sustituye_variables PASSED [ 84%]
tests/test_transformaciones.py::test_bronze_ingesta_texto_literal_e_idempotente PASSED [ 87%]
tests/test_transformaciones.py::test_parseo_porcentajes_nulos_y_negativos PASSED [ 89%]
tests/test_transformaciones.py::test_mapeo_posicion_y_anio PASSED        [ 92%]
tests/test_transformaciones.py::test_silver_merge_idempotente_y_correccion PASSED [ 94%]
tests/test_transformaciones.py::test_wilson_referencia_valores_conocidos PASSED [ 97%]
tests/test_transformaciones.py::test_wilson_columna_igual_a_referencia PASSED [100%]
======================== 39 passed in 210.73s (0:03:30) ========================
```
