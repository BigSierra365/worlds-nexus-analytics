Estado: Acreditado — salida literal de un comando ejecutado por el agente (Observado)

# F05 — Tests

Incluye Wilson en Python puro frente a valores conocidos y la columna Spark frente a la referencia (diferencia < 1e-9).

Fecha: 2026-12-03 04:23:24 +0100 · Código de salida: 0

```bash
docker exec -w /opt/proyecto -e PYTHONPATH=/opt/proyecto/src nexus-jupyter python3 -m pytest -v 2>&1 | grep -E 'PASSED|FAILED|ERROR|passed|failed'
```

```text
tests/test_calidad.py::test_r8_lote_correcto_no_para PASSED              [  3%]
tests/test_calidad.py::test_r8_duplicado_en_el_lote_para PASSED          [  6%]
tests/test_calidad.py::test_r8_duplicado_de_uno_ya_cargado_para PASSED   [  9%]
tests/test_calidad.py::test_r8_deriva_de_esquema_para PASSED             [ 12%]
tests/test_calidad.py::test_muestra_limpia_pasa_todas_las_reglas PASSED  [ 15%]
tests/test_calidad.py::test_r1_clave_repetida PASSED                     [ 18%]
tests/test_calidad.py::test_r2_valor_no_convertible PASSED               [ 21%]
tests/test_calidad.py::test_r3_victorias_mas_derrotas_distinto_de_partidas PASSED [ 25%]
tests/test_calidad.py::test_r3_campeon_con_posicion_y_sin_partidas PASSED [ 28%]
tests/test_calidad.py::test_r3_porcentaje_fuera_de_rango PASSED          [ 31%]
tests/test_calidad.py::test_r4_partidas_no_cuadran_rechaza_el_anio PASSED [ 34%]
tests/test_calidad.py::test_r5_campeon_fuera_de_la_lista PASSED          [ 37%]
tests/test_calidad.py::test_r6_equipos_fuera_de_rango PASSED             [ 40%]
tests/test_calidad.py::test_r7_equipo_sin_region PASSED                  [ 43%]
tests/test_transformaciones.py::test_anio_desde_nombre_valido PASSED     [ 46%]
tests/test_transformaciones.py::test_anio_desde_nombre_invalido[teams_24_main_event.csv] PASSED [ 50%]
tests/test_transformaciones.py::test_anio_desde_nombre_invalido[equipos_2024.csv] PASSED [ 53%]
tests/test_transformaciones.py::test_anio_desde_nombre_invalido[teams_2024_main_event.txt] PASSED [ 56%]
tests/test_transformaciones.py::test_cabeceras_reales_cumplen_contrato PASSED [ 59%]
tests/test_transformaciones.py::test_cabecera_con_deriva_se_detecta PASSED [ 62%]
tests/test_transformaciones.py::test_sha256_fichero PASSED               [ 65%]
tests/test_transformaciones.py::test_parsear_anios PASSED                [ 68%]
tests/test_transformaciones.py::test_generador_muestra_determinista PASSED [ 71%]
tests/test_transformaciones.py::test_expected_counts_estructura PASSED   [ 75%]
tests/test_transformaciones.py::test_expected_counts_coincide_con_raw PASSED [ 78%]
tests/test_transformaciones.py::test_sentencias_sql_catalogo_sustituye_variables PASSED [ 81%]
tests/test_transformaciones.py::test_bronze_ingesta_texto_literal_e_idempotente PASSED [ 84%]
tests/test_transformaciones.py::test_parseo_porcentajes_nulos_y_negativos PASSED [ 87%]
tests/test_transformaciones.py::test_mapeo_posicion_y_anio PASSED        [ 90%]
tests/test_transformaciones.py::test_silver_merge_idempotente_y_correccion PASSED [ 93%]
tests/test_transformaciones.py::test_wilson_referencia_valores_conocidos PASSED [ 96%]
tests/test_transformaciones.py::test_wilson_columna_igual_a_referencia PASSED [100%]
======================== 32 passed in 86.77s (0:01:26) =========================
```
