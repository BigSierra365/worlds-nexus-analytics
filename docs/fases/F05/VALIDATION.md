# F05 — Validación: gold, marts y consultas origen-resultado

Estado: Acreditado — modelo dimensional y 4 marts construidos con datos reales 2020–2025; conciliación entre capas sin diferencias

## Alcance

Data mart con ≥ 3 marts (**#1**); transformaciones significativas: joins con dimensiones,
agregaciones por rol y región, Wilson (**C.3**); escritura Delta en todas las capas (**C.4**);
consultas origen frente a resultado (**C.5**); modelado dimensional, medallion e historial (**D.2**,
parcial: el historial de la segunda carga en F06).

## Entorno

2026-12-03; clúster `worlds-nexus`; Spark 4.1.4, Delta 4.3.0; dataset `real`, años 2020–2025;
pre-flight: 0 aplicaciones activas.

## Comandos ejecutados

```bash
docker exec -w /opt/proyecto/notebooks nexus-jupyter jupyter nbconvert --to notebook --execute --inplace 03_gold_marts.ipynb
docker exec -w /opt/proyecto/notebooks nexus-jupyter jupyter nbconvert --to notebook --execute --inplace 04_consultas_origen_resultado.ipynb
docker exec -w /opt/proyecto -e PYTHONPATH=/opt/proyecto/src nexus-jupyter python3 -m pytest -v
```

## Resultados observados

| Tabla | Filas |
|---|---|
| `dim_anio` / `dim_equipo` / `dim_campeon` / `dim_rol` | 6 / 39 / 152 / 6 |
| `fact_equipo_anio` / `fact_campeon_anio` | 96 / 600 |
| `mart_equipo_anio` / `mart_campeon_anio` / `mart_rol_anio` / `mart_region_anio` | 96 / 600 / 30 / 37 |

```text
12/12 ficheros cuadran                       (CSV = bronze)
[C1] ... Comprobaciones KO: 0                (bronze vigente = silver + cuarentena, 12 entidad-año)
[C2] ... Comprobaciones KO: 0                (partidas por año: 76, 83, 80, 79, 82, 80)
[C3] equipos 96 = 96 = 96; campeones 600 = 600 = 600; kills 12627 = 12627 = 12627; partidas 4800 = 4800 = 4800
```

Ejemplo de Wilson con poca muestra (`mart_campeon_anio`, 2025): Ahri, 1 partida ganada →
winrate 1,0, intervalo [0,2065; 1,0].

## Comprobaciones

| Comprobación | Esperado | Obtenido | Resultado |
|---|---|---|---|
| CSV ↔ bronze por fichero | 12/12 | 12/12 | OK |
| Bronze vigente ↔ silver + cuarentena | 0 KO | 0 KO | OK |
| Partidas por año (dim, equipos/2, campeones/10) | iguales | iguales los 6 años | OK |
| Filas silver = hechos = marts | iguales | 96 y 600 | OK |
| Sumas (kills, partidas) | iguales | 12627 y 4800 | OK |
| Marts con winrate + Wilson + GP | 4 marts | 4 marts (rol: campeón más jugado, D-14) | OK |
| Wilson: columna Spark = referencia Python | < 1e-9 | test pasa | OK |
| Tests | todos pasan | 32 pasados | OK |

## Incidencias

Ninguna observada.

## Límites

- Las **victorias de campeones son estimadas** (`round(W% × GP)`, el W% de origen está redondeado):
  winrate e intervalo de campeones son aproximados.
- La región es la liga de origen (D-05); dos equipos de 2026 están por verificar (no afectan a
  2020–2025).
- El historial y el time travel de la segunda carga se demuestran en F06.

## Evidencias

`notebooks/03_gold_marts.ipynb`, `notebooks/04_consultas_origen_resultado.ipynb`,
`docs/evidencias/F05/{gold_marts,reconciliacion,pytest}.md`, `sql/02_consultas.sql`,
`docs/assets/figuras/f05_winrate_region.png`, `docs/expected_counts.json` (`esperado_pipeline.real`).
