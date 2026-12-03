Estado: Acreditado — situación al cierre de la entrega (2026-12-03)

# Evidencias y hoja de ruta

## Acreditado

Bloques A (cómputo y catálogo), C (ingesta y transformaciones), D (Delta, MERGE, segunda carga,
historial), E (calidad), F (orquestación, salvo la programación desatendida) y G (optimización),
los puntos de entrega del README, PDF y PPTX, y el dashboard Streamlit + Plotly de 5 pestañas sobre
los marts (F12, verificado con Playwright). Detalle en `docs/INDICE_EVIDENCIAS.md`.

## Parcialmente acreditado o pendiente

| Elemento | Situación | Motivo |
|---|---|---|
| B — permisos efectivos | Parcial | Sin Unity Catalog; una sola identidad (LIM-03) |
| F — programación | Documentada | No se ejecutó de forma desatendida |
| H — reproducción limpia (F10) | Pendiente | No se ejecutó antes de la congelación del código (07:30) |
| H — job Spark del CI | Pendiente | Mismo motivo; el CI ejecuta ruff y los tests sin Spark |
| Dashboard Streamlit (F12) | Acreditado | Exportación de Gold a CSV y 5 pestañas verificadas; se ejecuta en el host porque `streamlit` no está en la imagen; lee una instantánea, no Delta en vivo |
| Informe Power BI (F12) | Pendiente | Paquete preparado en `powerbi/` (datos, Power Query, DAX, tema, guía); el `.pbix` y sus capturas los añade el autor |
| Región de `LYON` y `LØS` (2026) | Por verificar | Mapeo manual |

## Evoluciones posibles

- Desplegar el mismo código en **Azure Databricks** con Unity Catalog (permisos reales, linaje
  automático) y Lakeflow Jobs.
- **Unity Catalog OSS** en local para probar `GRANT` sin la nube.
- Datos **partida a partida** de Oracle's Elixir para cruzar equipo × campeón y añadir jugadores
  (LIM-01, LIM-02).
- Ingesta en streaming (Kafka) de resultados en directo.
- Conectar el dashboard y Power BI a Delta en vivo: en Databricks, mediante el SQL warehouse; en
  local, con un Spark Thrift Server, que hoy no está configurado.
