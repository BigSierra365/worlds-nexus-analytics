Estado: Acreditado — salida literal de un comando ejecutado por el agente (Observado)

# F01 — Smoke test de Delta en el clúster

Prueba de humo del entorno (escritura, MERGE, historial, time travel y lectura en los workers). El filtro del comando quita avisos WARN, la línea NOTE de opciones de la JVM y las barras de progreso de las etapas. Esto demuestra que Delta 4.3.0 funciona sobre Spark 4.1.4 en el clúster; no demuestra rendimiento.

Fecha: 2026-12-03 03:47:12 +0100 · Código de salida: 0

```bash
docker exec nexus-jupyter python3 /opt/proyecto/docker/smoke_test_delta.py 2>&1 | tr '\r' '\n' | grep -v -E 'WARN|NOTE: Picked up|^\[Stage|^\s*$'
```

```text
SMOKE TEST DELTA: OK | spark 4.1.4 | versiones: [1, 0]
```
