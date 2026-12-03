# F08 — Validación: seguridad y gobierno

Estado: Parcialmente acreditado — 5 medidas de gobierno demostradas; el control de acceso efectivo no es posible sin Unity Catalog (LIM-03)

## Alcance

Bloque B: al menos dos medidas de seguridad o gobierno con demostración verificable (**B.1**).

## Entorno

2026-12-03; clúster `worlds-nexus`; Spark 4.1.4, Delta 4.3.0; dataset `real` (2020–2026); usuario de
Spark `spark`; pre-flight: 0 aplicaciones activas.

## Comandos ejecutados

```bash
docker exec -w /opt/proyecto/notebooks nexus-jupyter jupyter nbconvert --to notebook --execute --inplace 06_seguridad_gobierno.ipynb
```

(ejecuta las 17 sentencias de `sql/03_seguridad.sql` con `prefijo = wn_`)

## Resultados observados

```text
Ocultas al caster: ['dif_oro_15', 'duracion_media_min', 'kills_por_partida', 'muertes_por_partida', 'ranking_winrate_anio']
Filas base: 112 | filas vista caster: 32
Campeones base: 708 | vista analista (>= 5 partidas, sin solo baneados): 338 | mínimo de partidas en la vista: 5
GRANT rechazado: ParseException
[INVALID_STATEMENT_OR_CLAUSE] The statement or clause: GRANT is not valid. SQLSTATE: 42601
```

## Comprobaciones

| Comprobación | Esperado | Obtenido | Resultado |
|---|---|---|---|
| Comentarios de tabla y columna | visibles en `DESCRIBE` | visibles | OK |
| Propiedades de gobierno | 4 claves `gobierno.*` | 4 claves en 3 tablas | OK |
| Vista caster | menos columnas y solo 2 años | 8 columnas, 32 filas (2025–2026) | OK |
| Vista analista | solo ≥ 5 partidas | 338 filas, mínimo 5 | OK |
| Vista ingeniería | sin procedencia de fichero | sin `_fichero_origen` ni `_hash_fichero` | OK |
| Linaje | filas por tarea | 12 filas en la última ejecución | OK |
| GRANT | error real capturado | `ParseException` (42601) | OK |

## Incidencias

Ninguna nueva. LIM-03 actualizada con el error literal del GRANT.

## Límites

- **Una sola identidad (`spark`)**: las vistas limitan lo que se muestra, pero nada impide leer la
  tabla base. No hay permisos efectivos sin Unity Catalog (LIM-03).
- Las propiedades de gobierno son metadatos: no hay un motor que las haga cumplir.
- El linaje es a nivel de tabla, no de columna.

## Evidencias

`notebooks/06_seguridad_gobierno.ipynb`, `docs/evidencias/F08/seguridad_gobierno.md`,
`sql/03_seguridad.sql`, `docs/CALIDAD_Y_SEGURIDAD.md`, `docs/INCIDENCIAS.md` (LIM-03).
