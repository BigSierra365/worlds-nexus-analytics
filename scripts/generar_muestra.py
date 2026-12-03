"""Genera la muestra sintética data/sample/ con el mismo formato que los CSV de Oracle's Elixir.

Determinista: misma semilla -> mismos bytes. No usa Spark ni pandas.
Garantiza la identidad de R4: suma de GP de campeones = 5 x suma de GP de equipos (10 elecciones
por partida frente a 2 equipos por partida).

Uso: python3 scripts/generar_muestra.py --seed 750 --salida data/sample
"""

from __future__ import annotations

import argparse
import random
import sys
from collections import defaultdict
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))

from worlds_nexus.io import COLUMNAS_CHAMPIONS, COLUMNAS_TEAMS  # noqa: E402

ANIOS = list(range(2020, 2027))
EQUIPOS = [f"Muestra Equipo {i:02d}" for i in range(1, 9)]
POSICIONES = ["Top", "Jungle", "Middle", "ADC", "Support"]
# 4 campeones por posición + 3 solo baneados
POOL = {pos: [f"Campeon Muestra {i * 4 + j + 1:02d}" for j in range(4)] for i, pos in
        enumerate(POSICIONES)}
SOLO_BANEADOS = ["Campeon Muestra 21", "Campeon Muestra 22", "Campeon Muestra 23"]


def _q(texto: str) -> str:
    return '"' + texto.replace('"', '""') + '"'


def _pct(valor: float, decimales: int = 0) -> str:
    return _q(f"{valor * 100:.{decimales}f}%")


def _num(valor: float, decimales: int = 2) -> str:
    texto = f"{valor:.{decimales}f}"
    return texto.rstrip("0").rstrip(".") if "." in texto else texto


def _escribir(ruta: Path, cabecera: list[str], filas: list[list[str]]) -> None:
    lineas = [",".join(_q(c) for c in cabecera)] + [",".join(f) for f in filas]
    ruta.parent.mkdir(parents=True, exist_ok=True)
    # Sin salto de línea final, como los ficheros de origen.
    ruta.write_bytes("\n".join(lineas).encode("utf-8"))


def generar_anio(anio: int, seed: int) -> tuple[list[list[str]], list[list[str]]]:
    rnd = random.Random(seed * 10000 + anio)
    partidas = 12 + (anio - 2020) * 2  # 12..24 partidas por año
    gp = defaultdict(int)
    victorias = defaultdict(int)
    camp_gp = defaultdict(int)
    camp_w = defaultdict(int)
    orden = EQUIPOS[:]
    rnd.shuffle(orden)
    # Las 4 primeras partidas emparejan a los 8 equipos: todos tienen GP > 0 (R3).
    emparejamientos = [(orden[i], orden[i + 1]) for i in range(0, 8, 2)]
    emparejamientos += [tuple(rnd.sample(EQUIPOS, 2)) for _ in range(partidas - 4)]
    for a, b in emparejamientos:
        ganador = a if rnd.random() < 0.5 else b
        for eq in (a, b):
            gp[eq] += 1
        victorias[ganador] += 1
        for pos in POSICIONES:
            c1, c2 = rnd.sample(POOL[pos], 2)
            camp_gp[(c1, pos)] += 1
            camp_gp[(c2, pos)] += 1
            camp_w[(c1 if rnd.random() < 0.5 else c2, pos)] += 1

    filas_teams = []
    for eq in EQUIPOS:
        n = gp[eq]
        w = victorias[eq]
        k = rnd.randint(8, 18) * n
        d = rnd.randint(8, 18) * n
        fila = [
            _q(eq), str(n), str(w), str(n - w), _num(rnd.uniform(29, 36)), str(k), str(d),
            _num(k / max(d, 1)), _num(rnd.uniform(0.7, 1.0)), _num(rnd.uniform(-1.5, 1.5)),
            _pct(rnd.uniform(-0.08, 0.08), 1), _num(rnd.uniform(-20, 40), 1),
            _num(rnd.uniform(-10, 15), 1), str(rnd.randint(-2500, 2500)),
            _pct(rnd.random()), _pct(rnd.random()), _pct(rnd.random()),
            "" if anio == 2020 else _num(rnd.uniform(3, 7), 1),
            _pct(rnd.random()), "" if anio < 2024 else _pct(rnd.random()),
            _pct(rnd.random()), _pct(rnd.random()),
            "" if rnd.random() < 0.4 else _pct(rnd.random()),
            _pct(rnd.random()), _pct(rnd.random()), _pct(rnd.uniform(0.4, 0.6), 1),
            _pct(rnd.uniform(0.4, 0.6), 1), _num(rnd.uniform(3, 4.2)), _num(rnd.uniform(1, 1.8)),
            _num(rnd.uniform(1.4, 2.2)),
        ]
        filas_teams.append(fila)

    filas_camp = []
    for (camp, pos), n in sorted(camp_gp.items()):
        w = camp_w[(camp, pos)]
        k, d, a = rnd.randint(1, 6) * n, rnd.randint(1, 5) * n, rnd.randint(2, 10) * n
        filas_camp.append([
            _q(camp), _q(pos), str(n), _pct(n / partidas, 1), _pct(rnd.uniform(0, 0.3), 1),
            _pct(min(1.0, n / partidas + 0.1), 1), _pct(w / n), _pct(rnd.random()),
            str(k), str(d), str(a), _num((k + a) / max(d, 1), 1), _pct(rnd.uniform(0.4, 0.8), 1),
            _pct(rnd.uniform(0.1, 0.3), 1), _pct(rnd.random()), str(rnd.randint(-300, 300)),
            str(rnd.randint(-250, 250)), _num(rnd.uniform(-8, 8), 1), _num(rnd.uniform(1, 9), 1),
            _pct(rnd.uniform(0.05, 0.3), 1), str(rnd.randint(150, 800)),
            _pct(rnd.uniform(0.08, 0.35), 1), _pct(rnd.uniform(0.1, 0.27), 1),
            _num(rnd.uniform(0.3, 2.5)), _num(rnd.uniform(0.2, 1.2)),
        ])
    for camp in SOLO_BANEADOS[: 1 + anio % 3]:
        ban = rnd.uniform(0.01, 0.2)
        filas_camp.append(
            [_q(camp), _q("-"), "0", _q("0%"), _pct(ban, 1), _pct(ban, 1)] + [_q("-")] * 19
        )
    return filas_teams, filas_camp


def generar(seed: int, salida: Path) -> list[Path]:
    escritos = []
    for anio in ANIOS:
        teams, camps = generar_anio(anio, seed)
        rt = salida / "teams" / f"teams_{anio}_main_event.csv"
        rc = salida / "champions" / f"champions_{anio}_main_event.csv"
        _escribir(rt, [c for c, _ in COLUMNAS_TEAMS], teams)
        _escribir(rc, [c for c, _ in COLUMNAS_CHAMPIONS], camps)
        escritos += [rt, rc]
    return escritos


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Genera la muestra sintética de Worlds Nexus")
    ap.add_argument("--seed", type=int, default=750)
    ap.add_argument("--salida", default=str(RAIZ / "data" / "sample"))
    args = ap.parse_args(argv)
    for ruta in generar(args.seed, Path(args.salida)):
        lineas = ruta.read_bytes().count(b"\n")  # sin salto final: filas de datos = saltos
        print(f"escrito {ruta.relative_to(Path(args.salida))}: {lineas} filas de datos")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
