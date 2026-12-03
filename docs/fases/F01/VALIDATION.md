# F01 — Validación: entorno y cómputo

Estado: Acreditado — clúster, recursos por aplicación y Delta comprobados en ejecución real

## Alcance

Justificación y evidencia del cómputo (bloque A, fila **A.1**) y restricciones de entorno, costes y
parada (punto **#2**).

## Entorno

2026-12-03; `nexus-master`, `nexus-worker-1..3`, `nexus-jupyter` en marcha
(`docs/evidencias/F00/compose_ps.md`); Spark 4.1.4, Delta 4.3.0, Python 3.10.12. Sin dataset.

## Comandos ejecutados

```bash
curl -s http://localhost:8080/json/                       # pre-flight: 0 apps activas
docker exec nexus-jupyter python3 /opt/proyecto/docker/smoke_test_delta.py
docker exec -w /opt/proyecto/notebooks nexus-jupyter jupyter nbconvert --to notebook --execute --inplace 00_entorno.ipynb
```

Captura con Playwright de http://localhost:8080.

## Resultados observados

```text
SMOKE TEST DELTA: OK | spark 4.1.4 | versiones: [1, 0]
status: ALIVE | workers vivos: 3 | cores: 6 | memoria MB: 6144
```

Del notebook `00_entorno.ipynb`: `spark.executor.cores 1`, `spark.executor.memory 1g`,
`spark.cores.max 3`; con la aplicación en marcha, cada worker tenía 1 núcleo usado y la aplicación
3 núcleos con 1024 MB por executor; `getExecutorInfos()` devolvió 4 entradas (driver `jupyter` y
3 executors en 172.19.0.3, .4 y .5); escritura y lectura Delta en `/opt/datos/tmp/f01_delta`:
1000 filas, suma 999000, historial con la versión 0 (`WRITE`).

## Comprobaciones

| Comprobación | Esperado | Obtenido | Resultado |
|---|---|---|---|
| Workers vivos | 3 | 3 | OK |
| Executors de la app | 3 × 1 núcleo × 1 GB | 3 executors en 3 IP distintas, 1 núcleo usado por worker | OK |
| Delta en el clúster | smoke test OK | `SMOKE TEST DELTA: OK` | OK |
| Lectura/escritura en `/opt/datos` | 1000 filas | 1000 filas | OK |

## Incidencias

Ninguna nueva. Nota de operación: con `MSYS_NO_PATHCONV=1` (necesario para `docker exec -w` desde
Git Bash) las rutas de scripts del host deben pasarse en formato Windows; no afecta al proyecto.

## Límites

- Tres executors en tres IP distintas **no acreditan tres máquinas físicas**: son contenedores en
  el mismo equipo.
- La comparativa con Databricks es documental: no se ha ejecutado nada en Azure (LIM-04).

## Evidencias

`docs/evidencias/F01/smoke_test.md`, `docs/evidencias/F01/master_json.md`,
`notebooks/00_entorno.ipynb`, `docs/assets/screenshots/f01-01-master-ui.png`,
`docs/DECISIONES_ENTORNO.md`, `docs/COMPARATIVA.md`.
