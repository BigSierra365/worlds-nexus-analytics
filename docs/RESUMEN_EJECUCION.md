Estado: Acreditado — registro de la ejecución del prompt 2 (una línea por fase); F10 y F12 no ejecutadas

# Resumen de la ejecución (F00–F11)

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
| F10 Reproducción limpia y CI | No ejecutada | — | H.3 (parcial), H.4 (No demostrado) | Condición de parada: a las 07:30 se congeló el código; queda el protocolo en docs/PRUEBA_REPRODUCIBLE.md |
| F11 Documentación final | Acreditado | #12 | #2, #3, #11–#19 | Maquetación del PPTX no revisada en render |
| F12 Extra Streamlit | No ejecutada | — | — | Opcional; sin tiempo |

## Motivo de parada

Se aplicó la condición «son las 07:30: congela el código y pasa solo a documentación». F09 se
fusionó a las 07:42 (el código estaba terminado antes de las 07:30; el retraso fue el commit, que
el hook rechazó por superar 72 caracteres). Después solo se hizo F11. Pendiente para el autor:
ejecutar la prueba de `docs/PRUEBA_REPRODUCIBLE.md` en un clon limpio, verificar la región de `LYON`
y `LØS` y registrar la fecha de descarga de `raw/`.
