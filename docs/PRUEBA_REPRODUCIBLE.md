Estado: Pendiente — protocolo escrito; la ejecución desde una copia limpia (F10) no se hizo antes de la congelación del código (07:30)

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
- Pipeline con `sample`: código de salida 0 y la línea `Verificación: 26 OK, 0 KO` (o el número
  equivalente de comprobaciones, todas OK).
- Pipeline con `real` (2020–2026 desde cero): código de salida 0 y todas las comprobaciones OK.

## Criterio de aceptación

Las dos ejecuciones del pipeline terminan con código 0 y sin comprobaciones KO.

## Lo que está acreditado y lo que no

- **Observado en el equipo del autor:** todos los pasos anteriores por separado durante F01–F09.
- **No demostrado:** la ejecución completa desde un clon limpio y en otro equipo, y el job Spark
  opcional del CI (F10 no se ejecutó antes de la congelación del código).
