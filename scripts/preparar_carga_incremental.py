"""Prepara ficheros de entrada para las pruebas de calidad (F04) y la segunda carga (F06).

Nunca modifica raw/ ni data/sample/: copia y deriva ficheros en data/lake/entrada/<carpeta>/.
Sin Spark.

Modos:
  --prueba-fallo   (por defecto dataset sample) <salida>/teams_2026 con 3 filas sucias añadidas
                   (R2, R3, R7) + champions_2026; con --con-duplicado, copia de teams_2024 como
                   teams_2027 (R8).
  (normal)         carga 2: ficheros de 2026 (teams con las 3 filas sucias) + teams_2025
                   corregido (un valor cambiado); con --con-duplicado, copia exacta de teams_2025
                   con el nombre teams_2027 (R8).
Escribe <salida>/manifiesto.json (fichero, filas, SHA-256, origen, cambio aplicado).

Uso:
  python3 scripts/preparar_carga_incremental.py --dataset real
      --salida data/lake/entrada/carga2 [--con-duplicado]
  python3 scripts/preparar_carga_incremental.py --prueba-fallo
      --salida data/lake/entrada/prueba_fallo
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))

from worlds_nexus import io as wio  # noqa: E402


def _filas_sucias(linea_modelo: str) -> list[str]:
    """Tres filas con un único fallo cada una, a partir de una fila real (no hay comas dentro
    de los campos de Team Stats)."""
    base = linea_modelo.split(",")

    def fila(nombre: str, **cambios: str) -> str:
        campos = list(base)
        campos[0] = f'"{nombre}"'
        for idx, valor in cambios.items():
            campos[int(idx[1:])] = valor
        return ",".join(campos)

    gp, w = int(base[1]), int(base[2])
    return [
        fila("Equipo Prueba R2", c1='"doce"'),                    # R2: GP no numérico
        fila("Equipo Prueba R3", c2=str(w + 1)),                  # R3: W+L distinto de GP
        fila("Equipo Prueba R7"),                                 # R7: sin mapeo de región
    ] if gp > 0 else []


def _anadir_sucias(origen: Path, destino: Path) -> str:
    texto = origen.read_bytes().decode("utf-8")
    lineas = texto.split("\n")
    sucias = _filas_sucias(lineas[1])
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_bytes("\n".join(lineas + sucias).encode("utf-8"))
    return f"{len(sucias)} filas sucias añadidas (R2, R3, R7)"


def _corregir(origen: Path, destino: Path) -> str:
    lineas = origen.read_bytes().decode("utf-8").split("\n")
    campos = lineas[1].split(",")
    antes = campos[4]
    campos[4] = f"{float(antes) + 0.1:.1f}"  # AGT (duración media) + 0,1 min
    lineas[1] = ",".join(campos)
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_bytes("\n".join(lineas).encode("utf-8"))
    return f"corregido AGT de {campos[0]}: {antes} -> {campos[4]}"


def preparar(dataset: str, salida: Path, prueba_fallo: bool, con_duplicado: bool) -> dict:
    cfg = wio.cargar_config()
    rutas = wio.rutas_dataset(cfg, dataset)
    if salida.exists():
        shutil.rmtree(salida)
    acciones: list[tuple[Path, Path, str]] = []
    t26 = rutas["teams"] / "teams_2026_main_event.csv"
    c26 = rutas["champions"] / "champions_2026_main_event.csv"
    acciones.append((t26, salida / "teams" / t26.name, "sucias"))
    acciones.append((c26, salida / "champions" / c26.name, "copia"))
    if not prueba_fallo:
        t25 = rutas["teams"] / "teams_2025_main_event.csv"
        acciones.append((t25, salida / "teams" / t25.name, "corregir"))
    if con_duplicado:
        dup = rutas["teams"] / ("teams_2024_main_event.csv" if prueba_fallo
                                else "teams_2025_main_event.csv")
        acciones.append((dup, salida / "teams" / "teams_2027_main_event.csv", "duplicado"))
    manifiesto = {"dataset": dataset, "modo": "prueba_fallo" if prueba_fallo else "carga2",
                  "ficheros": {}}
    for origen, destino, accion in acciones:
        destino.parent.mkdir(parents=True, exist_ok=True)
        if accion == "sucias":
            cambio = _anadir_sucias(origen, destino)
        elif accion == "corregir":
            cambio = _corregir(origen, destino)
        else:
            shutil.copyfile(origen, destino)
            cambio = ("copia exacta con otro nombre (duplicado R8)" if accion == "duplicado"
                      else "copia exacta")
        manifiesto["ficheros"][destino.name] = {
            "entidad": wio.anio_desde_nombre(destino.name)[0],
            "filas": len(wio.leer_filas(destino)),
            "sha256": wio.sha256_fichero(destino),
            "origen": f"{origen.parent.name}/{origen.name}",
            "cambio": cambio,
        }
    (salida / "manifiesto.json").write_text(
        json.dumps(manifiesto, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return manifiesto


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Prepara entradas de prueba y de la carga 2")
    ap.add_argument("--dataset", choices=["real", "sample"])
    ap.add_argument("--salida", required=True)
    ap.add_argument("--prueba-fallo", action="store_true")
    ap.add_argument("--con-duplicado", action="store_true")
    args = ap.parse_args(argv)
    dataset = args.dataset or ("sample" if args.prueba_fallo else "real")
    m = preparar(dataset, wio.resolver_ruta(args.salida), args.prueba_fallo, args.con_duplicado)
    for nombre, f in m["ficheros"].items():
        print(f"{nombre:<34} {f['filas']:>4} filas  {f['sha256'][:12]}…  {f['cambio']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
