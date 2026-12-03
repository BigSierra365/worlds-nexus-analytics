Estado: Acreditado — salida literal de un comando ejecutado por el agente (Observado)

# F00 — Comprobación de privacidad

Busca tokens, contraseñas, secretos, claves de API y rutas personales en los ficheros versionados, y comprueba que data/lake/ no se versiona (salvo .gitkeep). Resultado esperado conocido: docker/.env.example contiene JUPYTER_TOKEN=spark, el token local por defecto de JupyterLab ligado a 127.0.0.1, no un secreto. Las coincidencias dentro de evidencias de privacidad anteriores son el propio comando.

Fecha: 2026-12-03 03:42:22 +0100 · Código de salida: 0

```bash
git grep -n -i -E 'token=|password|secret|api[_-]?key|C:\\Users' -- . ':!docs/evidencias/*/privacidad.md' ; echo '--- data/lake versionado (debe ser solo .gitkeep):'; git ls-files data/lake
```

```text
.gitignore:7:# Secretos y entorno
config/equipos_region.csv:39:Team Secret Whales,VCS,si,liga de origen; desde 2025 compite en LCP
config/pipeline.yaml:2:# Sin secretos: los valores locales van en .env (ignorado).
docker/.env.example:2:JUPYTER_TOKEN=spark
docs/INDICE_EVIDENCIAS.md:13:| 2 | Restricciones: Databricks previsto; sin secretos; costes y parada de recursos | `DECISIONES_ENTORNO.md` + `COMPARATIVA.md`; `.env` ignorado; procedimiento de parada (`docker compose stop`) | F01, F11 | Pendiente | | LIM-04 |
raw/teams/teams_2025_main_event.csv:15:"Team Secret Whales",6,2,4,32.2,78,93,0.84,0.88,0.14,"-4.1%",56.3,-23,458,"50%","67%","50%",2.8,"67%","78%","33%","54%",,"33%","38%","49.6%","50.0%",3.9,1.59,1.4
raw/teams/teams_2026_main_event.csv:16:"Team Secret Whales",4,0,4,33.7,40,79,0.51,0.88,-0.66,"-2.5%",49.6,-49.6,-243,"100%","25%","50%",22.3,"75%","33%","50%","39%",,"25%","29%","48.6%","51.7%",3.93,1.6,1.25
--- data/lake versionado (debe ser solo .gitkeep):
data/lake/checkpoints/.gitkeep
data/lake/cuarentena/.gitkeep
data/lake/figuras/.gitkeep
data/lake/warehouse/.gitkeep
```

## Interpretación

Ninguna coincidencia es un secreto: «Secretos/secretos» aparece en comentarios, «Team Secret
Whales» es el nombre de un equipo (datos de origen y mapeo de región) y `JUPYTER_TOKEN=spark` es el
valor local por defecto documentado. No hay rutas personales (`C:\Users`). `data/lake/` solo
versiona sus `.gitkeep`.
