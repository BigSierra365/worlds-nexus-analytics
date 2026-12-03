# F11 — Validación: documentación final, capturas, PDF y PPTX

Estado: Acreditado — entregables generados y revisados fila a fila; maquetación del PPTX no revisada en render

## Alcance

Puntos 2, 3, 11–19 del enunciado: README, PDF, PPTX, diagrama, capturas inventariadas, índice de
evidencias, correspondencia DP-750 y guion de demostración.

## Entorno

2026-12-03, después de la congelación del código (07:30): solo documentación. Generación en el
host con `uv run --with matplotlib | xhtml2pdf | python-pptx` (las librerías no están en la imagen
del clúster). Capturas con Playwright.

## Comandos ejecutados

```bash
uv run --with matplotlib python arq.py         # docs/arquitectura.png
uv run --with xhtml2pdf --with markdown python pdf.py   # docs/proyecto.pdf desde docs/proyecto.md
uv run --with python-pptx python ppt.py        # presentation/worlds-nexus-dp750.pptx
uv run --with pymupdf python -c "..."          # comprobación del PDF: 6 páginas, Arial incrustada
```

(Los scripts de generación son herramientas locales de documentación, fuera del repositorio.)

## Resultados observados

| Entregable | Comprobación | Resultado |
|---|---|---|
| `README.md` | 7 secciones exactas en orden + Resultados acreditados + Documentación + nota de desarrollo agéntico | OK |
| `docs/proyecto.pdf` | 11 secciones de `docs/proyecto.md`; 6 páginas; fuentes Arial y Consolas incrustadas; imágenes visibles (revisadas las páginas 1 y 4) | OK |
| `presentation/worlds-nexus-dp750.pptx` | 8 diapositivas con los temas del punto 15 y notas del ponente | OK (estructura) |
| `docs/arquitectura.png` / `.mmd` | coherente con las tablas y tareas implementadas | OK |
| Capturas | 7 en `INVENTARIO.md` con «qué no acredita» y SHA-256 en `manifest-sha256.json`; sin tokens ni rutas personales | OK |
| Índice de evidencias | ninguna fila `Pendiente`; rutas comprobadas (`docs/evidencias/F11/revision_final.md`) | OK |
| Idioma | entregables en español; inglés solo en salidas literales de herramientas | OK |

## Incidencias

Ninguna nueva. Nota: xhtml2pdf no cargó las fuentes con `@font-face`; se registraron con reportlab
(no afecta al proyecto).

## Límites

- La presentación no se ha renderizado para revisar la maquetación (no hay LibreOffice en el
  equipo); se comprobó su estructura (8 diapositivas, textos, tablas e imágenes).
- F10 (reproducción limpia y job Spark del CI) no se ejecutó: H.4 queda **No demostrado** y H.3
  parcial.
- La fecha de descarga de los datos sigue sin registrar.

## Evidencias

`README.md`, `docs/proyecto.md`, `docs/proyecto.pdf`, `presentation/worlds-nexus-dp750.pptx`,
`docs/arquitectura.png`, `docs/assets/screenshots/`, `docs/INDICE_EVIDENCIAS.md`,
`docs/evidencias/F11/revision_final.md`, `docs/DEMOSTRACION.md`, `docs/OPERACION.md`,
`docs/PRUEBA_REPRODUCIBLE.md`, `docs/EVIDENCIAS_ROADMAP.md`.
