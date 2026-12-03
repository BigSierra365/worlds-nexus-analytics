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


# --- R1-R7 con Spark ----------------------------------------------------------------------------

def _tipados(spark, cfg, anio=2020, extra_t=None, extra_c=None, cambio_t=None):
    from worlds_nexus import bronze, silver

    ft = _fichero(MUESTRA / "teams" / f"teams_{anio}_main_event.csv")
    fc = _fichero(MUESTRA / "champions" / f"champions_{anio}_main_event.csv")
    bt = bronze._leer_csv(spark, "teams", [ft], "sample", "t")
    bc = bronze._leer_csv(spark, "champions", [fc], "sample", "t")
    if cambio_t:
        bt = cambio_t(bt)
    if extra_t:
        bt = bt.unionByName(extra_t(bt))
    if extra_c:
        bc = bc.unionByName(extra_c(bc))
    return (silver.tipar_equipos(bt, silver.regiones_df(spark, cfg)),
            silver.tipar_campeones(bc))


def _fila(df, **cambios):
    from pyspark.sql import functions as F

    fila = df.limit(1)
    for col, valor in cambios.items():
        fila = fila.withColumn(col, F.lit(valor))
    return fila


def _evaluar(spark, cfg, **kw):
    from worlds_nexus import calidad

    te, tc = _tipados(spark, cfg, **kw)
    return calidad.evaluar(te, tc, cfg, "sample", "test")


@pytest.fixture(scope="module")
def cfg():
    return wio.cargar_config()


@pytest.mark.spark
def test_muestra_limpia_pasa_todas_las_reglas(spark, cfg):
    res = _evaluar(spark, cfg)
    assert res.cuarentena.count() == 0
    assert res.validos["equipo_anio"] == res.revisados["equipo_anio"] == 8
    # las filas solo baneadas (posicion 'ninguna', GP 0) son válidas
    assert res.validos_campeones.where("posicion = 'ninguna'").count() >= 1


def _reglas(res, entidad):
    return {r.regla for r in res.cuarentena.where(f"entidad = '{entidad}'").collect()}


@pytest.mark.spark
def test_r1_clave_repetida(spark, cfg):
    res = _evaluar(spark, cfg, extra_t=lambda bt: bt.limit(1))
    assert "R1" in _reglas(res, "equipo_anio")
    assert res.rechazos_por_regla["equipo_anio"]["R1"] == 2


@pytest.mark.spark
def test_r2_valor_no_convertible(spark, cfg):
    res = _evaluar(spark, cfg, extra_t=lambda bt: _fila(bt, team="Prueba R2", gp="abc"))
    fila = res.cuarentena.where("regla = 'R2'").first()
    assert "partidas" in fila.motivo
    assert res.validos["equipo_anio"] == 8  # las 8 filas reales siguen siendo válidas


@pytest.mark.spark
def test_r3_victorias_mas_derrotas_distinto_de_partidas(spark, cfg):
    res = _evaluar(spark, cfg, extra_t=lambda bt: _fila(bt, team="Muestra Equipo 01 B",
                                                         gp="5", w="1", l="1"))
    motivos = [r.motivo for r in res.cuarentena.where("regla = 'R3'").collect()]
    assert any("W+L (2) distinto de GP (5)" in m for m in motivos)


@pytest.mark.spark
def test_r3_campeon_con_posicion_y_sin_partidas(spark, cfg):
    res = _evaluar(spark, cfg, extra_c=lambda bc: _fila(bc, champion="Campeon Muestra 01",
                                                         pos="Support", gp="0"))
    assert "R3" in _reglas(res, "campeon_anio")


@pytest.mark.spark
def test_r3_porcentaje_fuera_de_rango(spark, cfg):
    res = _evaluar(spark, cfg, extra_t=lambda bt: _fila(bt, team="Muestra Equipo 02 B",
                                                         fb_pct="150%"))
    assert any("pct_primera_sangre" in r.motivo
               for r in res.cuarentena.where("regla = 'R3'").collect())


@pytest.mark.spark
def test_r4_partidas_no_cuadran_rechaza_el_anio(spark, cfg):
    from pyspark.sql import functions as F

    def mas_una(bt):  # un equipo con una partida (y victoria) de más: GP total impar
        cond = F.col("team") == "Muestra Equipo 01"
        return (bt.withColumn("gp", F.when(cond, (F.col("gp") + 1).cast("string"))
                              .otherwise(F.col("gp")))
                .withColumn("w", F.when(cond, (F.col("w") + 1).cast("string"))
                            .otherwise(F.col("w"))))

    res = _evaluar(spark, cfg, cambio_t=mas_una)
    assert res.validos["equipo_anio"] == 0 and res.validos["campeon_anio"] == 0
    assert "R4" in _reglas(res, "equipo_anio") and "R4" in _reglas(res, "campeon_anio")


@pytest.mark.spark
def test_r5_campeon_fuera_de_la_lista(spark, cfg):
    import copy

    c = copy.deepcopy(cfg)
    c["calidad"]["validar_campeones"] = True
    res = _evaluar(spark, c, extra_c=lambda bc: _fila(bc, champion="Campeon Inventado",
                                                       pos="Top"))
    assert "R5" in _reglas(res, "campeon_anio")


@pytest.mark.spark
def test_r6_equipos_fuera_de_rango(spark, cfg):
    import copy

    c = copy.deepcopy(cfg)
    c["calidad"]["rangos_por_anio"]["sample"]["equipos"] = {"min": 9, "max": 20}
    res = _evaluar(spark, c)
    assert "R6" in _reglas(res, "equipo_anio")
    assert res.validos["equipo_anio"] == 0


@pytest.mark.spark
def test_r7_equipo_sin_region(spark, cfg):
    res = _evaluar(spark, cfg, extra_t=lambda bt: _fila(bt, team="Equipo Sin Region"))
    fila = res.cuarentena.where("regla = 'R7'").first()
    assert fila.clave == "2020|Equipo Sin Region"
    m = {x["regla"]: x for x in res.metricas if x["entidad"] == "equipo_anio"}
    assert m["R7"]["rechazados"] == 1 and m["R7"]["resultado"] == "con_rechazos"
