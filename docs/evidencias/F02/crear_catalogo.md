Estado: Acreditado — salida literal de un comando ejecutado por el agente (Observado)

# F02 — Creación del catálogo con spark-sql

Ejecuta sql/01_catalogo_y_tablas.sql con el prefijo de los datos reales (wn_). El filtro quita la línea NOTE de opciones de la JVM, avisos WARN y la cabecera de arranque. Esto demuestra que el DDL es válido y se ejecuta en el clúster; los objetos creados se listan en show_*.md.

Fecha: 2026-12-03 03:53:59 +0100 · Código de salida: 0

```bash
docker exec -w /opt/proyecto nexus-jupyter /opt/spark/bin/spark-sql --conf spark.ui.showConsoleProgress=false --hivevar prefijo=wn_ --hivevar ruta_bronze=/opt/datos/bronze -f sql/01_catalogo_y_tablas.sql 2>&1 | grep -v -E 'NOTE: Picked up|WARN|^Spark Web UI|^Spark master|incubator modules'
```

```text
chgrp: changing ownership of 'file:///opt/datos/warehouse/wn_bronze.db': chown: changing group of '/opt/datos/warehouse/wn_bronze.db': Operation not permitted
Time taken: 1.377 seconds
chgrp: changing ownership of 'file:///opt/datos/warehouse/wn_silver.db': chown: changing group of '/opt/datos/warehouse/wn_silver.db': Operation not permitted
Time taken: 0.129 seconds
chgrp: changing ownership of 'file:///opt/datos/warehouse/wn_gold.db': chown: changing group of '/opt/datos/warehouse/wn_gold.db': Operation not permitted
Time taken: 0.117 seconds
chgrp: changing ownership of 'file:///opt/datos/warehouse/wn_ops.db': chown: changing group of '/opt/datos/warehouse/wn_ops.db': Operation not permitted
Time taken: 0.12 seconds
Time taken: 4.193 seconds
Time taken: 1.273 seconds
Time taken: 1.41 seconds
Time taken: 1.148 seconds
Time taken: 1.083 seconds
Time taken: 1.927 seconds
Time taken: 1.045 seconds
Time taken: 0.369 seconds
```
