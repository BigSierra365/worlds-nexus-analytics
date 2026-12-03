Estado: Parcialmente acreditado — reglas de calidad comprobadas en F04 (tests y pruebas de fallo); seguridad y gobierno pendientes (F08)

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

*Pendiente (F08).*
