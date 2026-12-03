Estado: Acreditado — procedimientos usados durante el proyecto (F01–F09)

# Operación

## Arrancar

```bash
cd docker
docker compose up -d          # o "start" si los contenedores ya existen
docker compose ps             # 5 contenedores nexus-* en estado Up
```

## Antes de lanzar cualquier proceso Spark

- Abrir http://localhost:8080 y comprobar que **Running Applications** está a 0 (o
  `curl -s http://localhost:8080/json/`). El metastore Derby solo admite una conexión: dos
  aplicaciones con Hive a la vez fallan.
- Cerrar los kernels de JupyterLab que tengan una sesión Spark abierta.

## Ejecutar

| Qué | Comando (desde la raíz del repo) |
|---|---|
| Pipeline | `docker exec -w /opt/proyecto -e PYTHONPATH=/opt/proyecto/src nexus-jupyter python3 -m worlds_nexus.run_pipeline --dataset sample` |
| Un notebook guardando salidas | `docker exec -w /opt/proyecto/notebooks nexus-jupyter jupyter nbconvert --to notebook --execute --inplace 03_gold_marts.ipynb` |
| Tests | `docker exec -w /opt/proyecto -e PYTHONPATH=/opt/proyecto/src nexus-jupyter python3 -m pytest -q` |
| Verificación | `docker exec -w /opt/proyecto -e PYTHONPATH=/opt/proyecto/src nexus-jupyter python3 scripts/verify.py --dataset real` |
| SQL interactivo | `docker exec -it nexus-jupyter /opt/spark/bin/spark-sql` |

Desde Git Bash en Windows, anteponer `MSYS_NO_PATHCONV=1` a los `docker exec -w /opt/...`.

## Consultar el estado

`SELECT * FROM wn_ops.vw_ultima_ejecucion`, `wn_ops.pipeline_tareas`, logs en
`data/lake/logs/<id_ejecucion>.log` y la Spark UI (http://localhost:4040) mientras hay una
aplicación activa (`--pausa-ui S`).

## Recuperar

- **Una tarea falló:** revisar `mensaje_error` en `pipeline_tareas` y el log; volver a ejecutar (la
  carga es idempotente) o usar `--reintentos N`.
- **Parada R8 (código 2):** retirar el fichero duplicado o corregir su cabecera y repetir.
- **Datos equivocados en una tabla Delta:** `DESCRIBE HISTORY <tabla>` y
  `RESTORE TABLE <tabla> TO VERSION AS OF <n>` (usado en INC-05).
- **Reconstruir silver y gold:** `--full-refresh` (bronze se conserva).

## Parar

```bash
cd docker && docker compose stop
```

## Qué NO hacer

- `docker compose down -v` o borrar el volumen `metastore` (se pierde el catálogo).
- `VACUUM` con retención inferior a 168 h.
- Modificar o borrar ficheros de `raw/` (los derivados van a `data/lake/entrada/`).
- Lanzar dos aplicaciones Spark a la vez.
- Subir `data/lake/` o un `.env` al repositorio.
