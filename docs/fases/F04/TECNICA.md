Estado: Acreditado — explicación técnica de silver con las cifras de docs/evidencias/F04/silver_calidad.md

# F04 — Explicación técnica: de bronze a silver

Los cinco puntos que pide el bloque C.

## 1. Procedencia

14 CSV de Oracle's Elixir (Team Stats y Champion Stats del Main Event 2020–2026) en `raw/`,
identificados por nombre y SHA-256 (`DATA_NOTICE.md`). Bronze guarda cada fila como texto con
`_fichero_origen`, `_hash_fichero`, `_fecha_ingesta`, `_id_ejecucion` y `_dataset` (F03). Silver lee
de bronze la versión más reciente de cada fichero.

## 2. Errores y particularidades encontrados

- Porcentajes como texto (`"45%"`, `"-4.1%"`), métricas vacías (`ELD%`, `GRB%`, `PPG`) y `"-"` en
  los campeones solo baneados (2–7 por año, GP = 0).
- Valores negativos legítimos (`GD15`, `GD10`, `GPR`, `MLR`, `GSPD`).
- Sin columna de año ni de región.
- En la descarga inicial había ficheros duplicados (INC-01); los actuales no los tienen.
- En los datos reales 2020–2025 **ninguna fila incumple R1–R7** (0 en cuarentena). Las reglas se
  han demostrado con filas sucias construidas a propósito sobre la muestra.

## 3. Transformaciones

1. **Normalización de porcentajes:** quitar `%`, `try_cast` y dividir entre 100 (`"45%"` → 0,4500).
2. **Nulos:** `""` y `"-"` → nulo; un valor no convertible → fallo R2 (no rompe la carga).
3. **Derivación del año** desde el nombre del fichero (`regexp_extract`).
4. **Enriquecimiento con región** mediante un join con `config/equipos_region.csv` (broadcast).
5. **Posición** normalizada (`top`, `jungla`, `medio`, `tirador`, `soporte`, `ninguna`).
6. **Victorias estimadas** de campeones: `round(pct_victorias × partidas)`.
7. **Reglas de calidad** R1–R7 como expresiones nativas y `MERGE` por clave de negocio con
   `_hash_registro`.

## 4. Estructura final

| Tabla | Clave | Filas (reales 2020–2025) |
|---|---|---|
| `wn_silver.equipo_anio` | (`anio`, `equipo`) | 96 |
| `wn_silver.campeon_anio` | (`anio`, `campeon`, `posicion`) | 600 |
| `wn_silver.cuarentena` | (`id_ejecucion`, `entidad`, `regla`, `clave`) | 0 de los datos reales |
| `wn_silver.calidad_metricas` | (`id_ejecucion`, `entidad`, `regla`) | 11 filas por ejecución |

Columnas y tipos: `docs/DICCIONARIO_DATOS.md`.

## 5. Cómo se comprobó

- **Conciliación por fichero:** leídas en bronze = válidas en silver + claves en cuarentena; se
  cumple en los 12 ficheros (columna `cuadra = true`).
- **Métricas:** 11 reglas evaluadas, todas `ok` con los datos reales.
- **Pruebas de fallo (muestra):** `Equipo Prueba R2` (GP = "doce") → R2; `Equipo Prueba R3`
  (W + L = 9, GP = 8) → R3; `Equipo Prueba R7` → R7; los 8 equipos reales de 2026 siguen siendo
  válidos. Un duplicado de `teams_2024` con el nombre `teams_2027` → `ParadaR8` y bronze no cambia
  (59 → 59 filas).
- **Tests automáticos:** un caso que pasa y otro que falla por regla, parseo y MERGE idempotente.
