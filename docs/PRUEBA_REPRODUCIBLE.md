Estado: Acreditado — protocolo ejecutado desde una copia limpia el 2026-12-03 (docs/fases/F10/VALIDATION.md)

# Prueba reproducible

## Objetivo

Que un revisor reproduzca una parte significativa del proyecto (pipeline completo con la muestra)
desde el repositorio y obtenga una verificación sin diferencias.

## Requisitos

Docker Desktop, Git, unos 8 GB de RAM libres; puertos 8080–8083, 4040–4041 y 8888 libres.

## Configuración manual

1. `cp docker/.env.example docker/.env` (solo el token local de JupyterLab).
2. Nada más: `config/pipeline.yaml` funciona tal cual dentro del contenedor.

## Pasos

```bash
git clone https://github.com/BigSierra365/worlds-nexus-analytics.git && cd worlds-nexus-analytics
cd docker && docker compose up -d --build && cd ..
docker exec nexus-jupyter python3 /opt/proyecto/docker/smoke_test_delta.py
docker exec -w /opt/proyecto nexus-jupyter python3 scripts/verify.py --generar-referencia --dataset todos
docker exec -w /opt/proyecto -e PYTHONPATH=/opt/proyecto/src nexus-jupyter python3 -m pytest -q
docker exec -w /opt/proyecto -e PYTHONPATH=/opt/proyecto/src nexus-jupyter python3 -m worlds_nexus.run_pipeline --dataset sample
docker exec -w /opt/proyecto -e PYTHONPATH=/opt/proyecto/src nexus-jupyter python3 -m worlds_nexus.run_pipeline --dataset real
```

## Resultado esperado

- `SMOKE TEST DELTA: OK`.
- `generar-referencia`: 14 ficheros reales con los SHA-256 de `DATA_NOTICE.md`; R4 cuadra en los 7
  años (la referencia ya versionada no cambia salvo la fecha de generación).
- `pytest`: 39 tests pasados.
- Pipeline con `sample`: código de salida 0 y la línea `Verificación: 25 OK, 0 KO`.
- Pipeline con `real` (2020–2026 desde cero): código de salida 0 y `Verificación: 37 OK, 0 KO`.

## Criterio de aceptación

Las dos ejecuciones del pipeline terminan con código 0 y sin comprobaciones KO.

## Lo que está acreditado y lo que no

- **Acreditado (F10):** todos los pasos anteriores, más los 8 notebooks en orden, desde una copia
  limpia con lago y metastore vacíos (proyecto Compose aparte, `wn-repro`). Resultados y salidas
  literales en `docs/fases/F10/VALIDATION.md` y `docs/evidencias/F10/reproduccion_limpia.md`.
- **No demostrado:** la ejecución en otro equipo o sistema operativo, la construcción de la imagen
  sin caché y el job Spark opcional del CI.
