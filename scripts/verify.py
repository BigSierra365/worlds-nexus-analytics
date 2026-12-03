"""Recuentos de referencia y verificación del pipeline.

Modos:
  --generar-referencia   Lee los CSV con el módulo csv de Python (sin Spark) y escribe
                         docs/expected_counts.json: referencia independiente de Spark.
  (por defecto)          Compara las tablas del catálogo con la referencia (usa Spark; la lógica
                         está en worlds_nexus.ops.verificar). Código de salida 3 si hay diferencias.

Uso:
  python3 scripts/verify.py --generar-referencia [--dataset real|sample|todos]
  python3 scripts/verify.py --dataset real|sample
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))

from worlds_nexus import io as wio  # noqa: E402

REFERENCIA = RAIZ / "docs" / "expected_counts.json"


def referencia_dataset(cfg: dict, dataset: str) -> dict:
    ficheros: dict[str, dict] = {}
    anios: dict[str, dict] = {}
    for f in wio.descubrir_ficheros(cfg, dataset):
        filas = wio.leer_filas(f.ruta)
        ficheros[f.nombre] = {
            "entidad": f.entidad,
            "anio": f.anio,
            "filas": len(filas),
            "sha256": f.sha256,
        }
        a = anios.setdefault(str(f.anio), {})
        if f.entidad == "teams":
            gp = sum(int(r[1]) for r in filas)
            a["equipos"] = len(filas)
            a["gp_equipos"] = gp
            a["partidas_desde_equipos"] = gp / 2
        else:
            gp = sum(int(r[2]) for r in filas)
            a["filas_campeones"] = len(filas)
            a["filas_campeones_solo_baneados"] = sum(1 for r in filas if r[1] == "-")
            a["gp_campeones"] = gp
            a["partidas_desde_campeones"] = gp / 10
    for a in anios.values():
        a["r4_cuadra"] = a.get("partidas_desde_equipos") == a.get("partidas_desde_campeones")
    return {"ficheros": ficheros, "anios": dict(sorted(anios.items()))}


def generar_referencia(datasets: list[str]) -> dict:
    cfg = wio.cargar_config()
    previo = json.loads(REFERENCIA.read_text(encoding="utf-8")) if REFERENCIA.exists() else {}
    salida = {
        "descripcion": (
            "Recuentos de referencia calculados con el módulo csv de Python (sin Spark). "
            "Los usa scripts/verify.py y la tarea verificar del pipeline."
        ),
        "generado": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "datasets": previo.get("datasets", {}),
        "esperado_pipeline": previo.get("esperado_pipeline", {}),
    }
    for ds in datasets:
        salida["datasets"][ds] = referencia_dataset(cfg, ds)
    REFERENCIA.write_text(json.dumps(salida, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return salida


def imprimir_resumen(ref: dict, datasets: list[str]) -> None:
    for ds in datasets:
        d = ref["datasets"][ds]
        print(f"== dataset {ds}: {len(d['ficheros'])} ficheros")
        print(f"{'fichero':<36} {'filas':>5}  sha256")
        for nombre, f in d["ficheros"].items():
            print(f"{nombre:<36} {f['filas']:>5}  {f['sha256']}")
        print(f"{'año':<6}{'equipos':>8}{'camp.':>7}{'baneados':>9}{'part.(eq)':>10}"
              f"{'part.(camp)':>12}  R4")
        for anio, a in d["anios"].items():
            print(f"{anio:<6}{a.get('equipos', 0):>8}{a.get('filas_campeones', 0):>7}"
                  f"{a.get('filas_campeones_solo_baneados', 0):>9}"
                  f"{a.get('partidas_desde_equipos', 0):>10}"
                  f"{a.get('partidas_desde_campeones', 0):>12}  "
                  f"{'cuadra' if a['r4_cuadra'] else 'NO CUADRA'}")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Referencia y verificación de Worlds Nexus")
    ap.add_argument("--generar-referencia", action="store_true")
    ap.add_argument("--dataset", default="todos", choices=["real", "sample", "todos"])
    ap.add_argument("--config", default="config/pipeline.yaml")
    args = ap.parse_args(argv)
    datasets = ["real", "sample"] if args.dataset == "todos" else [args.dataset]
    if args.generar_referencia:
        ref = generar_referencia(datasets)
        imprimir_resumen(ref, datasets)
        print(f"Referencia escrita en {REFERENCIA.relative_to(RAIZ)}")
        return 0
    from worlds_nexus import ops  # import diferido: necesita pyspark

    codigo = 0
    for ds in datasets:
        codigo = max(codigo, ops.verificar_cli(args.config, ds))
    return codigo


if __name__ == "__main__":
    raise SystemExit(main())
