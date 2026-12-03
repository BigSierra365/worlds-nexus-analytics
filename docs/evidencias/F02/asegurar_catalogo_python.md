Estado: Acreditado — salida literal de un comando ejecutado por el agente (Observado)

# F02 — asegurar_catalogo() desde Python (muestra y reales)

Ejecuta worlds_nexus.ops.asegurar_catalogo para los prefijos wn_muestra_ (muestra) y wn_ (reales, segunda vez). Esto demuestra que el pipeline crea el catálogo por sí mismo y que el DDL es idempotente (repetirlo no falla ni duplica).

Fecha: 2026-12-03 03:55:21 +0100 · Código de salida: 0

```bash
docker exec -w /opt/proyecto -e PYTHONPATH=/opt/proyecto/src nexus-jupyter python3 -c "
from worlds_nexus import io, ops
cfg = io.cargar_config()
spark = ops.crear_sesion(cfg, 'f02_catalogo')
try:
    for ds in ('sample', 'real'):
        n = ops.asegurar_catalogo(spark, cfg, ds)
        print(ds, ops.nombres(cfg, ds)['bronze'], 'sentencias ejecutadas:', n)
    print([r.namespace for r in spark.sql('SHOW DATABASES').collect()])
finally:
    spark.stop()
" 2>&1 | grep -v -E 'NOTE: Picked up|WARN|incubator|chgrp'
```

```text
sample wn_muestra_bronze sentencias ejecutadas: 12
real wn_bronze sentencias ejecutadas: 12
['default', 'wn_bronze', 'wn_gold', 'wn_muestra_bronze', 'wn_muestra_gold', 'wn_muestra_ops', 'wn_muestra_silver', 'wn_ops', 'wn_silver']
```
