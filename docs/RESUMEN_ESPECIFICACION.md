Estado: Acreditado — especificación, plan y tareas generados y analizados con Spec Kit (3/12/2026)

# Resumen de la especificación

Fase previa a la implementación, ejecutada por el agente (Claude Code) con Spec Kit y revisada por
el autor. Los artefactos de Spec Kit (constitución, spec, plan, tareas) son **herramientas
internas del agente y no se versionan**; este documento resume su contenido.

## 1. Qué se hizo

| Paso | Resultado |
|---|---|
| Constitución | v1.0.0: 9 principios (evidencia antes que afirmación, trazabilidad, stack cerrado, idempotencia, calidad explícita, seguridad, operación segura del clúster, entrega incremental, simplicidad), idioma y puertas de calidad |
| Especificación | 10 historias de usuario (bloques A–H y entregables), 40 requisitos funcionales, 11 criterios de éxito; sin aclaraciones pendientes |
| Plan | Decisiones técnicas (15), modelo de datos, contratos de los CSV, de la CLI y de la configuración, y guía de comandos |
| Tareas | 102 tareas en las fases F00–F12; todas citan su fila del índice de requisitos |
| Análisis | 1.ª pasada: 13 hallazgos (2 críticos: faltaban la comprobación de privacidad y `ruff` en cada cierre de fase); corregidos; 2.ª pasada: 0 críticos |
| Git | Repositorio público y PR #1 (base: `docker/`, `raw/`, hooks) fusionado con squash |

## 2. Decisiones principales

Se registran como `D-NN` en `docs/DECISIONES.md` cuando se implementan.

- Publicar `raw/` sin modificar (D-01).
- Ruta de bronze `/opt/datos/bronze` (D-03).
- Filas de campeón **solo baneadas** (`Pos = "-"`, GP = 0, 2–7 por año): se conservan con
  `posicion = 'ninguna'` y quedan fuera de winrate y Wilson.
- Wilson al 95 %; para campeones, `victorias_estimadas = round(W% × GP)`, porque el origen no da
  victorias exactas.
- `mart_rol_anio`: el winrate agregado por rol es ≈ 50 % por construcción; se muestra el del campeón
  más jugado de cada rol, con Wilson y partidas.
- Idempotencia: mismo nombre y mismo hash → se omite; mismo nombre y hash nuevo → fichero
  corregido (MERGE que solo actualiza filas cuyo hash de negocio cambia); otro nombre con hash
  repetido → R8, la carga se detiene (código 2).
- Orden de reglas: R8 antes de escribir; reglas por fila (R1, R2, R3, R5, R7); reglas por año
  (R4, R6) solo sobre filas válidas.
- `--fallo-forzado` hace fallar solo el primer intento: `--reintentos 0` demuestra el fallo y
  `--reintentos 1` la recuperación.

## 3. Tareas por fase

| Fase | Tema | Tareas |
|---|---|---|
| F00 | Base | 22 |
| F01 | Entorno y cómputo (A) | 6 |
| F02 | Catálogo (A/B) | 5 |
| F03 | Bronze 2020–2025 (C/D) | 6 |
| F04 | Silver + calidad + tests (C/E) | 11 |
| F05 | Gold + marts + origen-resultado (C/D, punto 1) | 10 |
| F06 | Carga incremental (D/E) | 5 |
| F07 | Orquestación (F) | 9 |
| F08 | Seguridad y gobierno (B) | 5 |
| F09 | Optimización (G) | 4 |
| F10 | Reproducción limpia y CI (H) | 6 |
| F11 | Documentación final, capturas, PDF, PPTX | 10 |
| F12 | Extra Streamlit (opcional) | 3 |
| **Total** | | **102** |

## 4. Riesgos identificados

| Riesgo | Mitigación |
|---|---|
| Bloqueo del metastore Derby por una sesión abierta | Comprobar http://localhost:8080 antes de cada tarea Spark; `spark.stop()` siempre |
| Errores en el mapeo equipo → región (manual) | R7 envía a cuarentena lo no mapeado; revisión del autor |
| Conversión CRLF de los CSV en clones de Windows | `.gitattributes` con `*.csv -text` (F00) |
| `ruff` y `streamlit` no están en la imagen | `ruff` en el host con `uvx`; Streamlit opcional |
| Plazo (congelación 07:30, entrega 10:00) | Orden de prioridad F00 → F03 → F04 → F05 → F07 → F06 → F11 → F08 → F09 → F10 → F12 |

Esto demuestra que existía una planificación trazable antes de implementar; no demuestra nada
sobre la implementación, que se acredita fase a fase en `docs/fases/`.
