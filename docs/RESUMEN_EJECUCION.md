Estado: Acreditado — resumen de las fases del proyecto (una línea por fase)

# Resumen de la ejecución (F00–F12)

| Fase | Estado | PR | Requisitos cubiertos | Límites |
|---|---|---|---|---|
| F00 Base | Acreditado | #2 | #12, #16, H.1, H.2, H.3 (parciales) | Recuentos con csv, no con Spark; 2 regiones por verificar |
| F01 Entorno y cómputo | Acreditado | #3 | A.1, #2 (parcial) | Workers en contenedores, no máquinas físicas |
| F02 Catálogo | Acreditado | #4 | A.2, A.3 | Hive ≠ Unity Catalog |
| F03 Bronze 2020–2025 | Acreditado | #5 | C.1; C.4, D.1 (parciales) | Bronze no acredita calidad |
| F04 Silver + calidad | Acreditado | #6 | C.2, C.6, E.1, E.2; C.3, H.3 (parciales) | Reglas probadas con casos construidos |
| F05 Gold + marts | Acreditado | #7 | #1, C.3, C.4, C.5; D.2 (parcial) | Victorias de campeones estimadas |
| F07 Orquestación | Acreditado | #8 | F.1–F.4, H.2; F.5 (parcial) | No es Lakeflow Jobs; programación documentada |
| F06 Carga incremental | Acreditado | #9 | D.1, D.2, D.3, E.1 | Segunda carga preparada; INC-05 recuperada con RESTORE |
| F08 Seguridad y gobierno | Parcialmente acreditado | #10 | B.1 | LIM-03: sin permisos efectivos, una identidad |
| F09 Optimización | Acreditado | #11 | G.1, G.2, G.3 | Volumen pequeño: mejora 0,82× observada, no benchmark |
| F10 Reproducción limpia | Acreditado | — | H.4, #17, #18 | Mismo equipo; imagen en caché; job Spark del CI no activado |
| F11 Documentación final | Acreditado | #12 | #2, #3, #11–#19 | Maquetación del PPTX no revisada en render |
| F12 Dashboards (Streamlit y Power BI) | Acreditado | #13, #14 | #1 (consumo), #16, #18 | Instantánea CSV, no Delta en vivo; capturas de Power BI pendientes |

## Pendiente

- Verificar la región de `LYON` y `LØS` (2026) en `config/equipos_region.csv`.
- Registrar la fecha de descarga de `raw/` en `DATA_NOTICE.md`.
- Capturas de las 6 páginas del informe Power BI.
