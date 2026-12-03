# F10 — Validación: reproducción desde una copia limpia

Estado: Acreditado — el protocolo de `docs/PRUEBA_REPRODUCIBLE.md` se ejecutó completo, con lago y metastore vacíos, sin ninguna comprobación KO

## Alcance

Bloque H (reproducir una parte significativa de la solución desde el repositorio) y punto 18 del
enunciado (demostrar que funciona). Se reproduce el proyecto entero, no solo una parte: entorno,
pruebas, pipeline con la muestra, pipeline con los datos reales y los 8 notebooks.

## Entorno

- Fecha: 2026-12-03, de 11:28 a 12:05 (Europe/Madrid).
- Copia: los ficheros que se entregan (`git ls-files -co --exclude-standard`), copiados a una carpeta nueva, sin datos en `data/lake`.
- Clúster: proyecto Compose aparte, `wn-repro`, para que el metastore Derby empiece vacío (volumen `wn-repro_metastore`). Mismos contenedores (`nexus-master`, `nexus-worker-1..3`, `nexus-jupyter`), Spark 4.1.4 y Delta 4.3.0.
- Configuración manual: solo `cp docker/.env.example docker/.env`.

## Comandos ejecutados

```bash
cd docker && docker compose -p wn-repro up -d --build
docker exec nexus-jupyter python3 /opt/proyecto/docker/smoke_test_delta.py
docker exec -w /opt/proyecto nexus-jupyter python3 scripts/verify.py --generar-referencia --dataset todos
docker exec -w /opt/proyecto -e PYTHONPATH=/opt/proyecto/src nexus-jupyter python3 -m pytest -q
docker exec -w /opt/proyecto -e PYTHONPATH=/opt/proyecto/src nexus-jupyter python3 -m worlds_nexus.run_pipeline --config config/pipeline.yaml --dataset sample
docker exec -w /opt/proyecto -e PYTHONPATH=/opt/proyecto/src nexus-jupyter python3 -m worlds_nexus.run_pipeline --config config/pipeline.yaml --dataset real --full-refresh --pausa-ui 150
# notebooks 00 a 07, en orden
docker exec -w /opt/proyecto/notebooks nexus-jupyter jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=1800 <notebook>.ipynb
```

## Comprobaciones

| Comprobación | Esperado | Obtenido | Resultado |
|---|---|---|---|
| Smoke test de Delta | `SMOKE TEST DELTA: OK` | `SMOKE TEST DELTA: OK \| spark 4.1.4` | OK |
| Recuentos de referencia | Iguales a `docs/expected_counts.json` | Idénticos salvo la fecha de generación; R4 cuadra en los 7 años | OK |
| Tests | 39 pasados | `39 passed in 200.33s` | OK |
| Pipeline con la muestra | Código 0, sin KO | `Verificación: 25 OK, 0 KO`, código 0 | OK |
| Pipeline con datos reales desde cero | Código 0, sin KO | `Verificación: 37 OK, 0 KO`, código 0 | OK |
| Notebooks 00–07 en orden | Sin errores | 8 de 8 con código 0 (de 35 s a 468 s) | OK |

El protocolo anterior citaba «26 OK» para la muestra; la ejecución limpia da 25 comprobaciones, todas
OK. El criterio de aceptación (código 0 y ninguna KO) se cumple.

## Capturas

Durante la pausa del pipeline con datos reales se tomaron `f01-01-master-ui.png`,
`f07-01-spark-ui-jobs.png`, `f07-02-spark-ui-executors.png` y `f07-03-spark-ui-sql.png`
(`docs/assets/screenshots/INVENTARIO.md`).

## Incidencias

Ninguna en la ejecución. Nota de método: el primer intento reutilizaba el volumen de metastore del
proyecto original (`worlds-nexus_metastore`); se descartó antes de lanzar Spark y se repitió con un
proyecto Compose aparte para que el entorno fuera realmente limpio.

## Límites

- Se ejecutó en el mismo equipo y con la imagen Docker ya en la caché local: no demuestra una
  descarga de la imagen desde cero ni otro sistema operativo.
- El job Spark del CI sigue sin activarse; el CI ejecuta ruff y los tests sin Spark.

## Evidencias

- `docs/evidencias/F10/reproduccion_limpia.md` — salidas literales de cada paso.
