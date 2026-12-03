Estado: Parcialmente acreditado — se añaden decisiones al cerrar cada fase

# Decisiones (ADR breves)

Formato: contexto → decisión → consecuencias.

## D-01 — Publicar los datos de origen en `raw/`

- Contexto: el plan inicial era no redistribuir los CSV de Oracle's Elixir y ofrecer solo una
  muestra sintética.
- Decisión (autor, 3/12/2026): los 14 CSV se suben sin modificar, con atribución y SHA-256 en
  `DATA_NOTICE.md`. `.gitattributes` (`*.csv -text`) impide que git cambie sus bytes.
- Consecuencias: el revisor puede reproducir con los datos reales; queda la limitación LIM-05.

## D-02 — Constitución del proyecto v1.0.0

- Contexto: desarrollo agéntico (Claude Code + Spec Kit) con revisión del autor.
- Decisión: se adopta una constitución de 9 principios (evidencia antes que afirmación,
  trazabilidad, stack cerrado, idempotencia, calidad explícita, seguridad, operación segura del
  clúster, entrega incremental y simplicidad proporcional).
- Consecuencias: cada fase cierra con ruff, tests, comprobación de privacidad, VALIDATION.md e
  índice de evidencias actualizado.

## D-03 — Ruta de las tablas bronze externas: `/opt/datos/bronze`

- Contexto: el compose monta `data/lake/` en `/opt/datos`; la ruta prevista inicialmente,
  `/opt/datos/lake/bronze`, acabaría en `data/lake/lake/bronze`.
- Decisión: `rutas.bronze: /opt/datos/bronze` en `config/pipeline.yaml` (host: `data/lake/bronze/`).
- Consecuencias: ninguna en la arquitectura; solo cambia la ruta física.

## D-04 — Muestra sintética con prefijo de catálogo propio

- Contexto: `data/sample/` (ficticio, generado con semilla 750) y los datos reales usarían las
  mismas tablas; mezclarlos contaminaría los marts.
- Decisión: la muestra escribe en `wn_muestra_bronze/silver/gold/ops` y los datos reales en
  `wn_bronze/silver/gold/ops` (`catalogo.prefijo` por dataset en `config/pipeline.yaml`).
- Consecuencias: el CI y la reproducción rápida no tocan el catálogo de los datos reales.

## D-05 — Región = liga de origen del equipo

- Contexto: no hay columna de región; desde 2025 PCS, VCS, LJL y LCO compiten unificadas en LCP, y
  LCS y CBLOL formaron la LTA en 2025.
- Decisión: `config/equipos_region.csv` asigna a cada equipo su liga de origen (LCK, LPL, LEC,
  LCS, PCS, VCS, LJL, CBLOL, LCL), con columnas `verificado` y `nota`. Dos equipos de 2026 (`LYON`,
  `LØS`) quedan marcados como `verificado = no`.
- Consecuencias: las comparaciones por región son por liga de origen. Un equipo sin mapeo va a
  cuarentena por R7.
