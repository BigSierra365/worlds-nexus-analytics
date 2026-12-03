Estado: Acreditado — salida literal de un comando ejecutado por el agente (Observado)

# F00 — Ficheros versionados

Ficheros que entran en el repositorio en F00 (git ls-files tras git add). Esto demuestra la estructura base; data/lake/ no aparece salvo sus .gitkeep.

Fecha: 2026-12-03 03:42:14 +0100 · Código de salida: 0

```bash
git ls-files | grep -v '^raw/' ; echo; echo "raw/: $(git ls-files raw | wc -l) ficheros"
```

```text
.gitattributes
.githooks/commit-msg
.github/workflows/ci.yml
.gitignore
DATA_NOTICE.md
README.md
config/campeones.csv
config/equipos_region.csv
config/pipeline.yaml
data/lake/checkpoints/.gitkeep
data/lake/cuarentena/.gitkeep
data/lake/figuras/.gitkeep
data/lake/warehouse/.gitkeep
data/sample/champions/champions_2020_main_event.csv
data/sample/champions/champions_2021_main_event.csv
data/sample/champions/champions_2022_main_event.csv
data/sample/champions/champions_2023_main_event.csv
data/sample/champions/champions_2024_main_event.csv
data/sample/champions/champions_2025_main_event.csv
data/sample/champions/champions_2026_main_event.csv
data/sample/teams/teams_2020_main_event.csv
data/sample/teams/teams_2021_main_event.csv
data/sample/teams/teams_2022_main_event.csv
data/sample/teams/teams_2023_main_event.csv
data/sample/teams/teams_2024_main_event.csv
data/sample/teams/teams_2025_main_event.csv
data/sample/teams/teams_2026_main_event.csv
docker/.env.example
docker/Dockerfile
docker/conf/spark-defaults.conf
docker/docker-compose.yml
docker/smoke_test_delta.py
docs/ARQUITECTURA.md
docs/CALIDAD_Y_SEGURIDAD.md
docs/COMPARATIVA.md
docs/DECISIONES.md
docs/DECISIONES_ENTORNO.md
docs/DEMOSTRACION.md
docs/DICCIONARIO_DATOS.md
docs/EVIDENCIAS_ROADMAP.md
docs/INCIDENCIAS.md
docs/INDICE_EVIDENCIAS.md
docs/OPERACION.md
docs/PRUEBA_REPRODUCIBLE.md
docs/RESUMEN_EJECUCION.md
docs/RESUMEN_ESPECIFICACION.md
docs/evidencias/F00/compose_ps.md
docs/evidencias/F00/conteos_referencia.md
docs/evidencias/F00/muestra.md
docs/evidencias/F00/perfil_columnas.md
docs/evidencias/F00/pytest_no_spark.md
docs/evidencias/F00/ruff.md
docs/expected_counts.json
jobs/.gitkeep
notebooks/.gitkeep
pyproject.toml
requirements.txt
scripts/generar_muestra.py
scripts/verify.py
sql/.gitkeep
src/worlds_nexus/__init__.py
src/worlds_nexus/bronze.py
src/worlds_nexus/calidad.py
src/worlds_nexus/gold.py
src/worlds_nexus/io.py
src/worlds_nexus/ops.py
src/worlds_nexus/run_pipeline.py
src/worlds_nexus/silver.py
tests/conftest.py
tests/test_transformaciones.py

raw/: 14 ficheros
```
