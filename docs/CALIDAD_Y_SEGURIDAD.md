Estado: Acreditado — calidad comprobada en F04 y F06; gobierno en F08 (con la limitación LIM-03)

# Calidad y seguridad

## Reglas de calidad

| Regla | Qué comprueba | Alcance | Si se incumple | Comprobado en |
|---|---|---|---|---|
| R1 | Clave de negocio única: (`anio`, `equipo`) o (`anio`, `campeon`, `posicion`) | fila | todas las filas repetidas a cuarentena | test `test_r1_clave_repetida` |
| R2 | Cada valor no vacío se convierte a su tipo (`%` → decimal, números); posición conocida | fila | cuarentena, con la columna en el motivo | test `test_r2_*` y prueba de fallo F04 (`GP = "doce"`) |
| R3 | `W + L = GP`, `GP > 0` (equipos y campeones con posición) y porcentajes entre 0 y 100 | fila | cuarentena | tests `test_r3_*` y prueba de fallo F04 |
| R4 | Partidas del año según equipos (ΣGP/2) = según campeones (ΣGP/10) | año | todas las filas del año a cuarentena | test `test_r4_*` |
| R5 | Campeón en `config/campeones.csv` (opcional, `calidad.validar_campeones`) | fila | cuarentena | test `test_r5_*` |
| R6 | Nº de equipos y de partidas del año dentro de `calidad.rangos_por_anio` | año | todas las filas del año a cuarentena | test `test_r6_*` |
| R7 | Equipo con región en `config/equipos_region.csv` | fila | cuarentena | test `test_r7_*` y prueba de fallo F04 |
| R8 | Fichero con el mismo SHA-256 que otro de distinto nombre, o cabecera distinta del contrato | fichero | **la carga se detiene** sin escribir (`ParadaR8`) | tests `test_r8_*` y prueba de fallo F04 |

Orden: R8 antes de escribir en bronze; reglas por fila; reglas por año solo sobre filas válidas (D-11).

### Separación de válidos y rechazados

- Válidos → `MERGE` en `<prefijo>silver.equipo_anio` / `campeon_anio`.
- Rechazados → `<prefijo>silver.cuarentena` con `regla`, `motivo` (en español), `clave`,
  `registro` (fila original de bronze en JSON), fichero y hash.
- Métricas por ejecución, entidad y regla → `<prefijo>silver.calidad_metricas`
  (`revisados`, `validos`, `rechazados`, `resultado` = `ok` / `con_rechazos` / `parada`).

### Comprobado frente a pendiente o limitado

- **Comprobado (F04):** ver `docs/fases/F04/VALIDATION.md`.
- **Limitado:** las pruebas de fallo cubren los casos construidos (filas sucias y fichero
  duplicado), no cualquier error posible. R5 está desactivada por defecto.

## Seguridad y gobierno

Aplicado con `sql/03_seguridad.sql` y comprobado en `notebooks/06_seguridad_gobierno.ipynb`
(`docs/evidencias/F08/seguridad_gobierno.md`).

| # | Medida | Qué se ve | Qué acredita | Qué no acredita |
|---|---|---|---|---|
| 1 | Comentarios de tabla y columna (`COMMENT ON TABLE`, `ALTER COLUMN ... COMMENT`) | `DESCRIBE TABLE EXTENDED` muestra el significado de `winrate`, `wilson_*`, `region` | Catálogo autodocumentado | — |
| 2 | Propiedades de gobierno (`gobierno.propietario`, `clasificacion`, `capa`, `datos_personales`) | `SHOW TBLPROPERTIES` en marts, silver y cuarentena (`restringida`) | Clasificación y propiedad consultables | Que alguien las haga cumplir |
| 3 | Vistas restringidas por rol | `vw_caster_equipo_anio`: 8 de 13 columnas y 32 de 112 filas (últimos 2 años); `vw_analista_campeon_anio`: 338 de 708 filas (≥ 5 partidas); `vw_ingenieria_equipo_anio`: sin `_fichero_origen` ni `_hash_fichero` | Restricción de columnas y filas | Que un usuario no pueda leer la tabla base (una sola identidad, `spark`) |
| 4 | Linaje (`wn_ops.linaje`) | origen → destino, operación y filas por tarea | Trazabilidad de cada carga | Linaje a nivel de columna |
| 5 | Intento de `GRANT` | `ParseException: [INVALID_STATEMENT_OR_CLAUSE] The statement or clause: GRANT is not valid. SQLSTATE: 42601` | Que Spark OSS no tiene permisos SQL (LIM-03) | — |

Sin secretos: el proyecto no usa credenciales; `.env` está en `.gitignore` y cada PR pasa la
comprobación de privacidad (`docs/evidencias/F00/privacidad.md` a `docs/evidencias/F11/privacidad.md`, una por fase).
