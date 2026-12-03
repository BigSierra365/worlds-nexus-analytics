Estado: Acreditado — situación al cierre de la entrega (2026-12-03)

# Evidencias y hoja de ruta

## Acreditado

Bloques A (cómputo y catálogo), C (ingesta y transformaciones), D (Delta, MERGE, segunda carga,
historial), E (calidad), F (orquestación, salvo la programación desatendida) y G (optimización), y
los puntos de entrega del README, PDF y PPTX. Detalle en `docs/INDICE_EVIDENCIAS.md`.

## Parcialmente acreditado o pendiente

| Elemento | Situación | Motivo |
|---|---|---|
| B — permisos efectivos | Parcial | Sin Unity Catalog; una sola identidad (LIM-03) |
| F — programación | Documentada | No se ejecutó de forma desatendida |
| H — reproducción limpia (F10) | Pendiente | No se ejecutó antes de la congelación del código (07:30) |
| H — job Spark del CI | Pendiente | Mismo motivo; el CI ejecuta ruff y los tests sin Spark |
| Extra Streamlit (F12) | No realizado | Opcional; sin tiempo y `streamlit` no está en la imagen |
| Región de `LYON` y `LØS` (2026) | Por verificar | Mapeo manual |

## Evoluciones posibles

- Desplegar el mismo código en **Azure Databricks** con Unity Catalog (permisos reales, linaje
  automático) y Lakeflow Jobs.
- **Unity Catalog OSS** en local para probar `GRANT` sin la nube.
- Datos **partida a partida** de Oracle's Elixir para cruzar equipo × campeón y añadir jugadores
  (LIM-01, LIM-02).
- Ingesta en streaming (Kafka) de resultados en directo.
- Un panel (Streamlit) sobre los marts.
