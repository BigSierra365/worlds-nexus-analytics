Estado: Acreditado — salida literal de un comando ejecutado por el agente (Observado)

# F02 — Tests sin Spark

Incluye el test del parser del DDL del catálogo.

Fecha: 2026-12-03 03:55:56 +0100 · Código de salida: 0

```bash
docker exec -w /opt/proyecto -e PYTHONPATH=/opt/proyecto/src nexus-jupyter python3 -m pytest -m "not spark" -q
```

```text
............                                                             [100%]
12 passed in 0.51s
```
