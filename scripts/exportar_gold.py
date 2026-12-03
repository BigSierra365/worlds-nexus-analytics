"""Exporta las tablas Gold (dimensiones, hechos y marts) a CSV para el dashboard y Power BI.

Lee las tablas Delta del catálogo (spark_catalog.wn_gold.*) con UNA sesión Spark, que se cierra
con spark.stop() al terminar. Las tablas Gold ya están agregadas (pocas filas): se pasan a
pandas solo para escribir el CSV (no se transforma nada con pandas).

Salida (UTF-8, separador coma, cabecera):
  dashboard/data/<tabla>.csv     -> lo lee la app Streamlit (sin Spark)
  powerbi/datos/<tabla>.csv      -> origen del modelo de Power BI
  <dir>/manifiesto.json          -> filas, columnas y SHA-256 de cada CSV + fecha de exportación

Uso (dentro del clúster, desde la raíz del repo):
  docker exec -w /opt/proyecto -e PYTHONPATH=/opt/proyecto/src nexus-jupyter \
      python3 scripts/exportar_gold.py --dataset real
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))

from worlds_nexus import io as wio  # noqa: E402
from worlds_nexus import ops  # noqa: E402

TABLAS = [
    "dim_anio",
    "dim_equipo",
    "dim_campeon",
    "dim_rol",
    "fact_equipo_anio",
    "fact_campeon_anio",
    "mart_equipo_anio",
    "mart_campeon_anio",
    "mart_rol_anio",
    "mart_region_anio",
]
DESTINOS = [RAIZ / "dashboard" / "data", RAIZ / "powerbi" / "datos"]


def _sha256(ruta: Path) -> str:
    return hashlib.sha256(ruta.read_bytes()).hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--config", default="config/pipeline.yaml")
    ap.add_argument("--dataset", choices=["real", "sample"], default="real")
    args = ap.parse_args()

    cfg = wio.cargar_config(args.config)
    gold = ops.nombres(cfg, args.dataset)["gold"]
    for d in DESTINOS:
        d.mkdir(parents=True, exist_ok=True)

    spark = ops.crear_sesion(cfg, "exportar_gold")
    manifiesto = {
        "origen": f"spark_catalog.{gold}",
        "dataset": args.dataset,
        "fecha_exportacion_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "tablas": {},
    }
    try:
        for tabla in TABLAS:
            df = spark.table(f"{gold}.{tabla}")
            n_spark = df.count()
            orden = [
                c
                for c in ("anio", "region", "equipo", "campeon", "rol", "posicion")
                if c in df.columns
            ]
            pdf = (df.orderBy(*orden) if orden else df).toPandas()
            for d in DESTINOS:
                ruta = d / f"{tabla}.csv"
                pdf.to_csv(ruta, index=False, encoding="utf-8")
            ruta0 = DESTINOS[0] / f"{tabla}.csv"
            manifiesto["tablas"][tabla] = {
                "filas_spark": n_spark,
                "filas_csv": len(pdf),
                "columnas": list(pdf.columns),
                "sha256": _sha256(ruta0),
            }
            print(f"EXPORTADA {gold}.{tabla}: {n_spark} filas en Spark, {len(pdf)} en CSV")
    finally:
        spark.stop()
        print("Sesión Spark cerrada (spark.stop()).")

    for d in DESTINOS:
        (d / "manifiesto.json").write_text(
            json.dumps(manifiesto, indent=2, ensure_ascii=False), encoding="utf-8"
        )
    descuadres = [t for t, v in manifiesto["tablas"].items() if v["filas_spark"] != v["filas_csv"]]
    if descuadres:
        print(f"ERROR: recuentos distintos en {descuadres}")
        return 3
    print(f"EXPORTACION GOLD: OK ({len(TABLAS)} tablas)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
