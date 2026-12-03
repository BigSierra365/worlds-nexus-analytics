Estado: Acreditado — exportación ejecutada por el agente en el clúster (Observado)

# F12 — Exportación de Gold a CSV para el dashboard y Power BI

- Comando: `docker exec -w /opt/proyecto -e PYTHONPATH=/opt/proyecto/src nexus-jupyter python3 scripts/exportar_gold.py --dataset real`
- Fecha y hora: 2026-12-03 08:08–08:09 (Europe/Madrid); `fecha_exportacion_utc` del manifiesto: 2026-12-03T07:08:10+00:00
- Commit base: `4073d02` (rama `001-f12-dashboard`; el script aún no estaba confirmado en Git)
- Código de salida: 0
- Categoría: Observado

Antes de lanzarlo se comprobó que no había ninguna aplicación activa en el master (`activeapps []` en http://localhost:8080/json/); después de la ejecución, también `activeapps []`. El script abre una sola sesión Spark y la cierra con `spark.stop()` en un bloque `finally`.

Se omiten las dos líneas `NOTE: Picked up JDK_JAVA_OPTIONS ...` de la JVM ([...]). La salida es literal:

```text
Thu Dec  3 08:08:01     2026
EXPORTADA wn_gold.dim_anio: 7 filas en Spark, 7 en CSV
EXPORTADA wn_gold.dim_equipo: 43 filas en Spark, 43 en CSV
EXPORTADA wn_gold.dim_campeon: 156 filas en Spark, 156 en CSV
EXPORTADA wn_gold.dim_rol: 6 filas en Spark, 6 en CSV
EXPORTADA wn_gold.fact_equipo_anio: 112 filas en Spark, 112 en CSV
EXPORTADA wn_gold.fact_campeon_anio: 708 filas en Spark, 708 en CSV
EXPORTADA wn_gold.mart_equipo_anio: 112 filas en Spark, 112 en CSV
EXPORTADA wn_gold.mart_campeon_anio: 708 filas en Spark, 708 en CSV
EXPORTADA wn_gold.mart_rol_anio: 35 filas en Spark, 35 en CSV
EXPORTADA wn_gold.mart_region_anio: 43 filas en Spark, 43 en CSV
Sesión Spark cerrada (spark.stop()).
EXPORTACION GOLD: OK (10 tablas)
exit=0
Thu Dec  3 08:09:23     2026
```

Recuentos y huella de cada CSV (de `dashboard/data/manifiesto.json`; SHA-256 recortado):

| Tabla | Filas en Spark | Filas en CSV | SHA-256 |
|---|---|---|---|
| `dim_anio` | 7 | 7 | `2bc76eff0f06ae6c…` |
| `dim_equipo` | 43 | 43 | `710d06f1bdd40ee3…` |
| `dim_campeon` | 156 | 156 | `3564f138ae2dd326…` |
| `dim_rol` | 6 | 6 | `a6adbabafb9cc5bd…` |
| `fact_equipo_anio` | 112 | 112 | `a29d0b551ef4a3b9…` |
| `fact_campeon_anio` | 708 | 708 | `729a7820a711c555…` |
| `mart_equipo_anio` | 112 | 112 | `690e85acbcb6bfb3…` |
| `mart_campeon_anio` | 708 | 708 | `fec261fc0e782477…` |
| `mart_rol_anio` | 35 | 35 | `0358a5cb4022c384…` |
| `mart_region_anio` | 43 | 43 | `077b52b114c84e65…` |

Las copias de `dashboard/data/` y `powerbi/datos/` son idénticas: se compararon con `sha256sum` y `diff` no mostró diferencias.

Nota: después de esta ejecución se aplicó `ruff format` a `scripts/exportar_gold.py`. Solo cambió el formato (saltos de línea), no la lógica; la exportación no se ha vuelto a ejecutar con la versión formateada.

Esto demuestra que las 10 tablas Gold del catálogo `wn_gold` se exportaron con el mismo número de filas que tienen en Spark. No demuestra que los valores sean correctos: eso lo acreditan F05 (Gold y marts) y `scripts/verify.py`. Los CSV son una instantánea; si el pipeline se vuelve a ejecutar, hay que repetir la exportación.
