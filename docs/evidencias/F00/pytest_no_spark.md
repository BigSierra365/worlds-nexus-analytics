Estado: Acreditado — salida literal de un comando ejecutado por el agente (Observado)

# F00 — Tests sin Spark

Tests de utilidades, generador de muestra y referencia de recuentos. Esto demuestra la lógica sin Spark; no demuestra nada de las tablas Delta.

Fecha: 2026-12-03 03:42:13 +0100 · Código de salida: 0

```bash
docker exec -w /opt/proyecto -e PYTHONPATH=/opt/proyecto/src nexus-jupyter python3 -m pytest -m "not spark" -v
```

```text
============================= test session starts ==============================
platform linux -- Python 3.10.12, pytest-8.4.2, pluggy-1.7.0 -- /usr/bin/python3
cachedir: .pytest_cache
rootdir: /opt/proyecto
configfile: pyproject.toml
testpaths: tests
plugins: platformdirs-4.12.4, anyio-4.16.0
collecting ... collected 11 items

tests/test_transformaciones.py::test_anio_desde_nombre_valido PASSED     [  9%]
tests/test_transformaciones.py::test_anio_desde_nombre_invalido[teams_24_main_event.csv] PASSED [ 18%]
tests/test_transformaciones.py::test_anio_desde_nombre_invalido[equipos_2024.csv] PASSED [ 27%]
tests/test_transformaciones.py::test_anio_desde_nombre_invalido[teams_2024_main_event.txt] PASSED [ 36%]
tests/test_transformaciones.py::test_cabeceras_reales_cumplen_contrato PASSED [ 45%]
tests/test_transformaciones.py::test_cabecera_con_deriva_se_detecta PASSED [ 54%]
tests/test_transformaciones.py::test_sha256_fichero PASSED               [ 63%]
tests/test_transformaciones.py::test_parsear_anios PASSED                [ 72%]
tests/test_transformaciones.py::test_generador_muestra_determinista PASSED [ 81%]
tests/test_transformaciones.py::test_expected_counts_estructura PASSED   [ 90%]
tests/test_transformaciones.py::test_expected_counts_coincide_con_raw PASSED [100%]

============================== 11 passed in 0.61s ==============================
```
