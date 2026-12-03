Estado: Acreditado — salida literal de un comando ejecutado por el agente (Observado)

# F03 — Tests (sin Spark y con Spark)

Incluye las pruebas de R8 (duplicado en el lote, duplicado de uno ya cargado, deriva de esquema) y la ingesta bronze con Spark local (texto literal, columnas técnicas, idempotencia).

Fecha: 2026-12-03 04:00:25 +0100 · Código de salida: 0

```bash
docker exec -w /opt/proyecto -e PYTHONPATH=/opt/proyecto/src nexus-jupyter python3 -m pytest -v 2>&1 | grep -E 'PASSED|FAILED|ERROR|passed|failed'
```

```text
tests/test_calidad.py::test_r8_lote_correcto_no_para PASSED              [  5%]
tests/test_calidad.py::test_r8_duplicado_en_el_lote_para PASSED          [ 11%]
tests/test_calidad.py::test_r8_duplicado_de_uno_ya_cargado_para PASSED   [ 17%]
tests/test_calidad.py::test_r8_deriva_de_esquema_para PASSED             [ 23%]
tests/test_transformaciones.py::test_anio_desde_nombre_valido PASSED     [ 29%]
tests/test_transformaciones.py::test_anio_desde_nombre_invalido[teams_24_main_event.csv] PASSED [ 35%]
tests/test_transformaciones.py::test_anio_desde_nombre_invalido[equipos_2024.csv] PASSED [ 41%]
tests/test_transformaciones.py::test_anio_desde_nombre_invalido[teams_2024_main_event.txt] PASSED [ 47%]
tests/test_transformaciones.py::test_cabeceras_reales_cumplen_contrato PASSED [ 52%]
tests/test_transformaciones.py::test_cabecera_con_deriva_se_detecta PASSED [ 58%]
tests/test_transformaciones.py::test_sha256_fichero PASSED               [ 64%]
tests/test_transformaciones.py::test_parsear_anios PASSED                [ 70%]
tests/test_transformaciones.py::test_generador_muestra_determinista PASSED [ 76%]
tests/test_transformaciones.py::test_expected_counts_estructura PASSED   [ 82%]
tests/test_transformaciones.py::test_expected_counts_coincide_con_raw PASSED [ 88%]
tests/test_transformaciones.py::test_sentencias_sql_catalogo_sustituye_variables PASSED [ 94%]
tests/test_transformaciones.py::test_bronze_ingesta_texto_literal_e_idempotente PASSED [100%]
============================= 17 passed in 27.42s ==============================
```
