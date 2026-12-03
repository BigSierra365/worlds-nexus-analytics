Estado: Acreditado — salida literal de un comando ejecutado por el agente (Observado)

# F00 — Generación de la muestra sintética

Genera data/sample/ (7 años × 2 entidades) con semilla 750. Esto demuestra que la muestra se genera de forma reproducible; no demuestra que sus valores sean realistas (son ficticios).

Fecha: 2026-12-03 03:36:34 +0100 · Código de salida: 0

```bash
docker exec -w /opt/proyecto nexus-jupyter python3 scripts/generar_muestra.py --seed 750 --salida data/sample
```

```text
escrito teams/teams_2020_main_event.csv: 8 filas de datos
escrito champions/champions_2020_main_event.csv: 22 filas de datos
escrito teams/teams_2021_main_event.csv: 8 filas de datos
escrito champions/champions_2021_main_event.csv: 23 filas de datos
escrito teams/teams_2022_main_event.csv: 8 filas de datos
escrito champions/champions_2022_main_event.csv: 21 filas de datos
escrito teams/teams_2023_main_event.csv: 8 filas de datos
escrito champions/champions_2023_main_event.csv: 22 filas de datos
escrito teams/teams_2024_main_event.csv: 8 filas de datos
escrito champions/champions_2024_main_event.csv: 23 filas de datos
escrito teams/teams_2025_main_event.csv: 8 filas de datos
escrito champions/champions_2025_main_event.csv: 21 filas de datos
escrito teams/teams_2026_main_event.csv: 8 filas de datos
escrito champions/champions_2026_main_event.csv: 22 filas de datos
```
