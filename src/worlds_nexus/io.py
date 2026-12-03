"""Utilidades de E/S sin Spark: configuración, ficheros de origen y contratos de cabecera.

Este módulo no importa pyspark a nivel de módulo para que los tests sin Spark y el CI lo usen.
"""

from __future__ import annotations

import csv
import hashlib
import re
from dataclasses import dataclass
from pathlib import Path

import yaml

RAIZ_REPO = Path(__file__).resolve().parents[2]
PREFIJO_CONTENEDOR = "/opt/proyecto/"

# Contratos de cabecera (specs: contracts/csv_teams.md y contracts/csv_champions.md).
# Pares (columna de origen, columna en bronze). El orden importa: R8 compara la lista exacta.
COLUMNAS_TEAMS: list[tuple[str, str]] = [
    ("Team", "team"), ("GP", "gp"), ("W", "w"), ("L", "l"), ("AGT", "agt"), ("K", "k"),
    ("D", "d"), ("KD", "kd"), ("CKPM", "ckpm"), ("GPR", "gpr"), ("GSPD", "gspd"),
    ("EGR", "egr"), ("MLR", "mlr"), ("GD15", "gd15"), ("FB%", "fb_pct"), ("FT%", "ft_pct"),
    ("F3T%", "f3t_pct"), ("PPG", "ppg"), ("HLD%", "hld_pct"), ("GRB%", "grb_pct"),
    ("FD%", "fd_pct"), ("DRG%", "drg_pct"), ("ELD%", "eld_pct"), ("FBN%", "fbn_pct"),
    ("BN%", "bn_pct"), ("LNE%", "lne_pct"), ("JNG%", "jng_pct"), ("WPM", "wpm"),
    ("CWPM", "cwpm"), ("WCPM", "wcpm"),
]
COLUMNAS_CHAMPIONS: list[tuple[str, str]] = [
    ("Champion", "champion"), ("Pos", "pos"), ("GP", "gp"), ("P%", "p_pct"), ("B%", "b_pct"),
    ("P+B%", "pb_pct"), ("W%", "w_pct"), ("CTR%", "ctr_pct"), ("K", "k"), ("D", "d"),
    ("A", "a"), ("KDA", "kda"), ("KP", "kp"), ("DTH%", "dth_pct"), ("FB%", "fb_pct"),
    ("GD10", "gd10"), ("XPD10", "xpd10"), ("CSD10", "csd10"), ("CSPM", "cspm"),
    ("CS%P15", "cs_pct_p15"), ("DPM", "dpm"), ("DMG%", "dmg_pct"), ("GOLD%", "gold_pct"),
    ("WPM", "wpm"), ("WCPM", "wcpm"),
]
CONTRATOS = {"teams": COLUMNAS_TEAMS, "champions": COLUMNAS_CHAMPIONS}
PATRON_FICHERO = re.compile(r"^(teams|champions)_(\d{4})_main_event\.csv$")


class ErrorNombreFichero(ValueError):
    """El nombre del fichero no sigue el patrón <entidad>_<AAAA>_main_event.csv."""


@dataclass(frozen=True)
class FicheroOrigen:
    nombre: str
    ruta: Path
    entidad: str
    anio: int
    sha256: str


def resolver_ruta(ruta: str | Path) -> Path:
    """Devuelve la ruta tal cual si existe; si es una ruta del contenedor (/opt/proyecto/...)
    y no existe (p. ej. en el host o en el CI), la traduce a la raíz del repositorio."""
    p = Path(ruta)
    if p.exists():
        return p
    texto = str(ruta).replace("\\", "/")
    if texto.startswith(PREFIJO_CONTENEDOR):
        return RAIZ_REPO / texto[len(PREFIJO_CONTENEDOR):]
    if not p.is_absolute():
        return RAIZ_REPO / p
    return p


def cargar_config(ruta: str | Path = "config/pipeline.yaml") -> dict:
    with open(resolver_ruta(ruta), encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def anio_desde_nombre(nombre: str) -> tuple[str, int]:
    """'teams_2024_main_event.csv' -> ('teams', 2024)."""
    m = PATRON_FICHERO.match(Path(nombre).name)
    if not m:
        raise ErrorNombreFichero(f"Nombre de fichero no válido: {nombre}")
    return m.group(1), int(m.group(2))


def sha256_fichero(ruta: str | Path) -> str:
    h = hashlib.sha256()
    with open(ruta, "rb") as fh:
        for bloque in iter(lambda: fh.read(65536), b""):
            h.update(bloque)
    return h.hexdigest()


def leer_cabecera(ruta: str | Path) -> list[str]:
    with open(ruta, encoding="utf-8", newline="") as fh:
        return next(csv.reader(fh))


def comparar_cabecera(entidad: str, cabecera: list[str]) -> list[str]:
    """Lista de diferencias respecto al contrato (vacía = cabecera correcta)."""
    esperado = [c for c, _ in CONTRATOS[entidad]]
    difs: list[str] = []
    faltan = [c for c in esperado if c not in cabecera]
    sobran = [c for c in cabecera if c not in esperado]
    if faltan:
        difs.append(f"faltan columnas: {faltan}")
    if sobran:
        difs.append(f"columnas inesperadas: {sobran}")
    if not difs and cabecera != esperado:
        difs.append("mismas columnas en distinto orden")
    return difs


def leer_filas(ruta: str | Path) -> list[list[str]]:
    """Filas de datos (sin cabecera) con el módulo csv: referencia independiente de Spark."""
    with open(ruta, encoding="utf-8", newline="") as fh:
        filas = list(csv.reader(fh))
    return filas[1:]


def rutas_dataset(cfg: dict, dataset: str) -> dict[str, Path]:
    ds = cfg["datasets"][dataset]
    return {"teams": resolver_ruta(ds["teams"]), "champions": resolver_ruta(ds["champions"])}


def descubrir_ficheros(
    cfg: dict,
    dataset: str,
    anios: list[int] | None = None,
    entrada: str | Path | None = None,
) -> list[FicheroOrigen]:
    """Ficheros de origen del dataset (o de una carpeta de entrada extra), filtrados por años."""
    carpetas: list[Path]
    if entrada is not None:
        base = resolver_ruta(entrada)
        carpetas = [base / "teams", base / "champions", base]
    else:
        carpetas = list(rutas_dataset(cfg, dataset).values())
    vistos: dict[str, FicheroOrigen] = {}
    for carpeta in carpetas:
        if not carpeta.is_dir():
            continue
        for ruta in sorted(carpeta.glob("*.csv")):
            try:
                entidad, anio = anio_desde_nombre(ruta.name)
            except ErrorNombreFichero:
                continue
            if anios and anio not in anios:
                continue
            vistos[str(ruta)] = FicheroOrigen(ruta.name, ruta, entidad, anio, sha256_fichero(ruta))
    return sorted(vistos.values(), key=lambda f: (f.entidad, f.anio, f.nombre))


def parsear_anios(texto: str | None) -> list[int] | None:
    """'2020-2025' o '2020,2021' -> lista de años; None -> None."""
    if not texto:
        return None
    texto = texto.strip()
    if re.fullmatch(r"\d{4}-\d{4}", texto):
        ini, fin = (int(x) for x in texto.split("-"))
        if ini > fin:
            raise ValueError(f"Rango de años no válido: {texto}")
        return list(range(ini, fin + 1))
    if re.fullmatch(r"\d{4}(,\d{4})*", texto):
        return [int(x) for x in texto.split(",")]
    raise ValueError(f"Formato de años no válido: {texto} (usa 2020-2025 o 2020,2021)")
