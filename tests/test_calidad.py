"""Tests de las reglas de calidad. R8 se comprueba sin Spark; R1-R7 con Spark (marker spark)."""

from __future__ import annotations

import shutil
from pathlib import Path

import pytest

from worlds_nexus import io as wio
from worlds_nexus.bronze import ParadaR8, comprobar_r8

RAIZ = Path(__file__).resolve().parents[1]
MUESTRA = RAIZ / "data" / "sample"


def _fichero(ruta: Path) -> wio.FicheroOrigen:
    entidad, anio = wio.anio_desde_nombre(ruta.name)
    return wio.FicheroOrigen(ruta.name, ruta, entidad, anio, wio.sha256_fichero(ruta))


def test_r8_lote_correcto_no_para():
    lote = [_fichero(MUESTRA / "teams" / "teams_2020_main_event.csv"),
            _fichero(MUESTRA / "teams" / "teams_2021_main_event.csv")]
    comprobar_r8(lote, {"teams": set(), "champions": set()})


def test_r8_duplicado_en_el_lote_para(tmp_path):
    orig = MUESTRA / "teams" / "teams_2024_main_event.csv"
    copia = tmp_path / "teams_2027_main_event.csv"
    shutil.copyfile(orig, copia)
    with pytest.raises(ParadaR8, match="fichero duplicado"):
        comprobar_r8([_fichero(orig), _fichero(copia)], {"teams": set(), "champions": set()})


def test_r8_duplicado_de_uno_ya_cargado_para(tmp_path):
    orig = MUESTRA / "teams" / "teams_2024_main_event.csv"
    copia = tmp_path / "teams_2027_main_event.csv"
    shutil.copyfile(orig, copia)
    cargados = {"teams": {(orig.name, wio.sha256_fichero(orig))}, "champions": set()}
    with pytest.raises(ParadaR8, match="fichero duplicado"):
        comprobar_r8([_fichero(copia)], cargados)


def test_r8_deriva_de_esquema_para(tmp_path):
    orig = MUESTRA / "teams" / "teams_2024_main_event.csv"
    lineas = orig.read_text(encoding="utf-8").split("\n")
    lineas[0] = lineas[0].replace('"GD15"', '"GD_15"')
    mala = tmp_path / "teams_2024_main_event.csv"
    mala.write_text("\n".join(lineas), encoding="utf-8")
    with pytest.raises(ParadaR8, match="deriva de esquema"):
        comprobar_r8([_fichero(mala)], {"teams": set(), "champions": set()})
