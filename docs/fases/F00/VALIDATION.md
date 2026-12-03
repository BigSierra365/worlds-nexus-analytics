# F00 — Validación: base del repositorio

Estado: Acreditado — estructura, configuración, muestra, referencia de recuentos, tests sin Spark y CI creados y comprobados

## Alcance

Estructura del repositorio, configuración (`config/`), aviso de datos, diccionario, muestra
sintética, recuentos de referencia, tests sin Spark, CI y esqueleto de `docs/`.
Filas del índice: **#12**, **#16**, **H.1**, **H.2** y **H.3** (todas parcialmente).

## Entorno

- Fecha: 2026-12-03.
- Contenedores: `nexus-master`, `nexus-worker-1..3`, `nexus-jupyter` en marcha
  (`docs/evidencias/F00/compose_ps.md`).
- Esta fase **no usa Spark**: los scripts se ejecutan con Python 3.10 del contenedor
  `nexus-jupyter` y `ruff` en el host (`uvx`).
- Datasets: `real` (`raw/`, 14 CSV) y `sample` (`data/sample/`, 14 CSV ficticios).

## Comandos ejecutados

```bash
docker exec -w /opt/proyecto nexus-jupyter python3 scripts/generar_muestra.py --seed 750 --salida data/sample
docker exec -w /opt/proyecto nexus-jupyter python3 scripts/verify.py --generar-referencia --dataset todos
docker exec nexus-jupyter python3 /tmp/perfil.py          # perfil de tipos de valor (script en la evidencia)
uvx ruff check src scripts tests
docker exec -w /opt/proyecto -e PYTHONPATH=/opt/proyecto/src nexus-jupyter python3 -m pytest -m "not spark" -v
git grep -n -i -E "token=|password|secret|api[_-]?key|C:\\Users"
```

## Resultados observados

| Cifra | Valor | Evidencia |
|---|---|---|
| Ficheros reales | 14 (16 equipos/año; campeones 92, 94, 103, 98, 104, 109, 108) | `conteos_referencia.md` |
| Partidas por año (2020→2026) | 76, 83, 80, 79, 82, 80, 76; iguales desde equipos y desde campeones | `conteos_referencia.md` |
| Filas solo baneadas (campeones) | 3, 2, 3, 4, 2, 7, 5 | `conteos_referencia.md` |
| Ficheros de muestra | 14 (8 equipos/año; 12–24 partidas/año; R4 cuadra) | `muestra.md`, `conteos_referencia.md` |
| Tests sin Spark | 11 pasados | `pytest_no_spark.md` |
| Ruff | `All checks passed!` | `ruff.md` |
| Equipos distintos (reales) | 43, todos con región; 2 marcados `verificado = no` | `config/equipos_region.csv` |

## Comprobaciones

| Comprobación | Esperado | Obtenido | Resultado |
|---|---|---|---|
| Cabeceras de los 14 CSV = contrato | sin diferencias | test `test_cabeceras_reales_cumplen_contrato` pasa | OK |
| SHA-256 de `raw/` = referencia | iguales | test `test_expected_counts_coincide_con_raw` pasa | OK |
| R4 en datos reales | cuadra los 7 años | cuadra los 7 años | OK |
| Muestra determinista | mismos bytes con semilla 750 | test `test_generador_muestra_determinista` pasa | OK |
| Privacidad | sin secretos ni rutas personales | solo coincidencias benignas explicadas | OK |
| `data/lake/` fuera del repo | solo `.gitkeep` | solo `.gitkeep` | OK |

## Incidencias

Ninguna nueva observada. Se registran en `docs/INCIDENCIAS.md` las incidencias INC-01 a INC-03
comunicadas por el autor y las limitaciones LIM-01 a LIM-05.

## Límites

- Los recuentos se calculan con el módulo `csv` de Python, **no con Spark**: son la referencia
  independiente; que las tablas Delta coincidan se comprueba en F03–F05.
- El mapeo de regiones es manual; `LYON` y `LØS` (2026) están **por verificar**.
- La fecha de descarga de `raw/` no está registrada (*Pendiente* de que el autor la comunique).
- El CI está definido pero su ejecución en GitHub se acredita al abrir el PR (ver `ci_run`
  en F10).

## Evidencias

`docs/evidencias/F00/`: `compose_ps.md`, `muestra.md`, `conteos_referencia.md`,
`perfil_columnas.md`, `ruff.md`, `pytest_no_spark.md`, `arbol.md`, `privacidad.md`.
Ficheros: `docs/expected_counts.json`, `DATA_NOTICE.md`, `docs/DICCIONARIO_DATOS.md`,
`config/pipeline.yaml`, `config/equipos_region.csv`, `config/campeones.csv`, `data/sample/`.
