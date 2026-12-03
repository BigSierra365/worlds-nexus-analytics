# F04 — Validación: silver, calidad y tests

Estado: Acreditado — silver tipado, R1–R8 implementadas y demostradas con entradas incorrectas, tests en verde

## Alcance

Tipos, nulos y duplicados (**C.2**); transformaciones (**C.3**, parcial: gold en F05); explicación de
los 5 puntos (**C.6**); reglas documentadas y qué ocurre al incumplirlas (**E.1**); separación de
válidos y rechazados, métricas, pruebas automáticas y *schema drift* (**E.2**); pruebas (**H.3**,
parcial).

## Entorno

2026-12-03; clúster `worlds-nexus`; Spark 4.1.4, Delta 4.3.0; datasets `real` (2020–2025) y
`sample` (2020–2026 + entradas de prueba). Pre-flight: 0 aplicaciones activas. Ejecuciones
`20261203T030909-5cb25e` (reales) y siguientes (muestra; ids en el notebook).

## Comandos ejecutados

```bash
docker exec -w /opt/proyecto/notebooks nexus-jupyter jupyter nbconvert --to notebook --execute --inplace 02_silver_calidad.ipynb
docker exec -w /opt/proyecto -e PYTHONPATH=/opt/proyecto/src nexus-jupyter python3 -m pytest -v
uvx ruff check src scripts tests
```

## Resultados observados

```text
leidas: {'equipo_anio': 96, 'campeon_anio': 600}
validas: {'equipo_anio': 96, 'campeon_anio': 600}
Cuarentena por regla (muestra + filas sucias): {'equipo_anio': {'R1': 0, 'R2': 1, 'R3': 1, 'R4': 0, 'R6': 0, 'R7': 1}, ...}
|equipo_anio|R2   |2026|Equipo Prueba R2|valor no convertible en: partidas           |
|equipo_anio|R3   |2026|Equipo Prueba R3|W+L (9) distinto de GP (8)                  |
|equipo_anio|R7   |2026|Equipo Prueba R7|equipo sin mapeo de región: Equipo Prueba R7|
ParadaR8: R8 fichero duplicado: ['teams_2024_main_event.csv', 'teams_2027_main_event.csv'] tienen el mismo SHA-256 247553e7ae15…
Filas en wn_muestra_bronze.teams_raw antes: 59 | después: 59
```

## Comprobaciones

| Comprobación | Esperado | Obtenido | Resultado |
|---|---|---|---|
| Leídas = válidas + cuarentena (reales, por fichero) | 12/12 | 12/12 `cuadra = true` | OK |
| Porcentaje a decimal | `"70%"` → 0,7000 | 0,7000 | OK |
| Negativos conservados | `GD15 = -1175` | -1175 | OK |
| Vacío → nulo | `ELD%` vacío → NULL | NULL | OK |
| Filas solo baneadas | válidas, `posicion = 'ninguna'` | válidas (tests y datos reales) | OK |
| R2, R3, R7 con fila sucia | 1 rechazo cada una, motivo en español | 1 cada una | OK |
| R8 duplicado | parada sin escribir | `ParadaR8`, 59 → 59 filas, métrica `parada` | OK |
| R1, R4, R5, R6, deriva de esquema | detectadas | tests pasan | OK |
| Tests | todos pasan | 30 pasados (ver `pytest.md`) | OK |

## Incidencias

Ninguna observada.

## Límites

- Las reglas se demuestran con los **casos construidos** (3 filas sucias, 1 duplicado y los tests),
  no con cualquier error posible; los datos reales no tienen rechazos.
- R4, R1, R5 y R6 se demuestran con tests automáticos, no en el notebook.
- R5 está desactivada en la configuración (`validar_campeones: false`).
- Las pruebas de fallo se hacen sobre la muestra (`wn_muestra_*`) para no alterar los datos reales;
  la prueba con datos reales llega en F06.

## Evidencias

`notebooks/02_silver_calidad.ipynb`, `docs/evidencias/F04/silver_calidad.md`,
`docs/evidencias/F04/pytest.md`, `docs/fases/F04/TECNICA.md`, `docs/CALIDAD_Y_SEGURIDAD.md`,
`src/worlds_nexus/silver.py`, `src/worlds_nexus/calidad.py`, `tests/test_calidad.py`.
