"""Tests de transformaciones y utilidades.

Sin marcador: no necesitan Spark (se ejecutan también en el CI).
Con @pytest.mark.spark: se ejecutan dentro de nexus-jupyter.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from worlds_nexus import io as wio

RAIZ = Path(__file__).resolve().parents[1]


# --- utilidades de ficheros (sin Spark) -------------------------------------------------------

def test_anio_desde_nombre_valido():
    assert wio.anio_desde_nombre("teams_2024_main_event.csv") == ("teams", 2024)
    assert wio.anio_desde_nombre("/x/y/champions_2020_main_event.csv") == ("champions", 2020)


@pytest.mark.parametrize("nombre", ["teams_24_main_event.csv", "equipos_2024.csv",
                                    "teams_2024_main_event.txt"])
def test_anio_desde_nombre_invalido(nombre):
    with pytest.raises(wio.ErrorNombreFichero):
        wio.anio_desde_nombre(nombre)


def test_cabeceras_reales_cumplen_contrato():
    for entidad in ("teams", "champions"):
        for ruta in sorted((RAIZ / "raw" / entidad).glob("*.csv")):
            assert wio.comparar_cabecera(entidad, wio.leer_cabecera(ruta)) == [], ruta.name


def test_cabecera_con_deriva_se_detecta():
    cab = [c for c, _ in wio.COLUMNAS_TEAMS]
    assert wio.comparar_cabecera("teams", cab[:-1]) == ["faltan columnas: ['WCPM']"]
    assert wio.comparar_cabecera("teams", cab + ["NUEVA"]) == ["columnas inesperadas: ['NUEVA']"]
    invertida = [cab[1], cab[0]] + cab[2:]
    assert wio.comparar_cabecera("teams", invertida) == ["mismas columnas en distinto orden"]


def test_sha256_fichero(tmp_path):
    f = tmp_path / "a.csv"
    f.write_bytes(b"abc")
    assert wio.sha256_fichero(f) == (
        "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
    )


def test_parsear_anios():
    assert wio.parsear_anios("2020-2022") == [2020, 2021, 2022]
    assert wio.parsear_anios("2020,2026") == [2020, 2026]
    assert wio.parsear_anios(None) is None
    with pytest.raises(ValueError):
        wio.parsear_anios("2025-2020")


def test_generador_muestra_determinista(tmp_path):
    import generar_muestra

    a = generar_muestra.generar(750, tmp_path / "a")
    b = generar_muestra.generar(750, tmp_path / "b")
    assert [p.read_bytes() for p in a] == [p.read_bytes() for p in b]
    # La muestra del repositorio es la que produce la semilla 750
    for p in a:
        rel = p.relative_to(tmp_path / "a")
        assert (RAIZ / "data" / "sample" / rel).read_bytes() == p.read_bytes(), rel


def test_expected_counts_estructura():
    ref = json.loads((RAIZ / "docs" / "expected_counts.json").read_text(encoding="utf-8"))
    for ds in ("real", "sample"):
        d = ref["datasets"][ds]
        assert len(d["ficheros"]) == 14
        for f in d["ficheros"].values():
            assert {"entidad", "anio", "filas", "sha256"} <= f.keys()
            assert len(f["sha256"]) == 64
        for a in d["anios"].values():
            assert a["r4_cuadra"] is True


def test_expected_counts_coincide_con_raw():
    ref = json.loads((RAIZ / "docs" / "expected_counts.json").read_text(encoding="utf-8"))
    for nombre, f in ref["datasets"]["real"]["ficheros"].items():
        ruta = RAIZ / "raw" / f["entidad"] / nombre
        assert wio.sha256_fichero(ruta) == f["sha256"], nombre


def test_sentencias_sql_catalogo_sustituye_variables():
    from worlds_nexus import ops

    texto = (RAIZ / "sql" / "01_catalogo_y_tablas.sql").read_text(encoding="utf-8")
    sentencias = ops.sentencias_sql(texto, {"prefijo": "wn_x_", "ruta_bronze": "/b"})
    assert len(sentencias) == 12
    assert all("${" not in s for s in sentencias)
    assert any("LOCATION '/b/wn_x_bronze/teams_raw'" in s for s in sentencias)
    assert sum(s.startswith("CREATE DATABASE") for s in sentencias) == 4


# --- bronze (Spark) ---------------------------------------------------------------------------

def _cfg_test(tmp_path):
    cfg = wio.cargar_config()
    cfg["catalogo"]["prefijo"] = {"sample": "wn_test_", "real": "wn_test_real_"}
    cfg["rutas"]["bronze"] = str(tmp_path / "bronze")
    return cfg


@pytest.mark.spark
def test_bronze_ingesta_texto_literal_e_idempotente(spark, tmp_path):
    from pyspark.sql import functions as F

    from worlds_nexus import bronze, ops

    cfg = _cfg_test(tmp_path)
    ops.asegurar_catalogo(spark, cfg, "sample")
    ficheros = wio.descubrir_ficheros(cfg, "sample", [2020, 2021])
    res = bronze.ingerir(spark, cfg, "sample", ficheros, "test-1")
    assert len(res.cargados) == 4
    teams = spark.table("wn_test_bronze.teams_raw")
    assert teams.count() == 16
    # Texto literal: porcentajes con '%' y columnas técnicas presentes
    fila = teams.where(F.col("_fichero_origen") == "teams_2020_main_event.csv").first()
    assert fila["fb_pct"].endswith("%")
    assert fila["_hash_fichero"] == next(f.sha256 for f in ficheros if f.nombre == fila[
        "_fichero_origen"])
    assert fila["_id_ejecucion"] == "test-1" and fila["_dataset"] == "sample"
    camp = spark.table("wn_test_bronze.champions_raw")
    assert camp.where(F.col("pos") == "-").count() > 0  # filas solo baneadas conservadas
    # Segunda ingesta de los mismos ficheros: 0 filas nuevas
    res2 = bronze.ingerir(spark, cfg, "sample", ficheros, "test-2")
    assert res2.filas_escritas == 0 and len(res2.omitidos) == 4
    assert spark.table("wn_test_bronze.teams_raw").count() == 16


# --- silver: parseo (Spark) -------------------------------------------------------------------

@pytest.mark.spark
def test_parseo_porcentajes_nulos_y_negativos(spark):
    from decimal import Decimal

    from pyspark.sql import functions as F

    from worlds_nexus import silver

    df = spark.createDataFrame([("45%",), ("2.9%",), ("",), ("-",), (None,), ("-4.1%",), ("abc",)],
                               "v string")
    filas = df.select(silver.pct_a_decimal(F.col("v")).alias("p")).collect()
    assert [r.p for r in filas] == [Decimal("0.4500"), Decimal("0.0290"), None, None, None,
                                    Decimal("-0.0410"), None]
    n = spark.createDataFrame([("-1175",), ("12",), ("x",)], "v string").select(
        silver.num_o_nulo(F.col("v"), "int").alias("n")).collect()
    assert [r.n for r in n] == [-1175, 12, None]


@pytest.mark.spark
def test_mapeo_posicion_y_anio(spark):
    from pyspark.sql import functions as F

    from worlds_nexus import silver

    df = spark.createDataFrame([("Top", "champions_2024_main_event.csv"),
                                ("ADC", "champions_2020_main_event.csv"),
                                ("-", "champions_2026_main_event.csv"),
                                ("Mid", "champions_2021_main_event.csv")], "p string, f string")
    filas = df.select(silver.mapear_posicion(F.col("p")).alias("pos"),
                      silver.anio_de_fichero(F.col("f")).alias("anio")).collect()
    assert [(r.pos, r.anio) for r in filas] == [("top", 2024), ("tirador", 2020),
                                                ("ninguna", 2026), (None, 2021)]


@pytest.mark.spark
def test_silver_merge_idempotente_y_correccion(spark, tmp_path):
    from worlds_nexus import bronze, ops, silver

    cfg = _cfg_test(tmp_path)
    cfg["catalogo"]["prefijo"]["sample"] = "wn_test_s_"
    ops.asegurar_catalogo(spark, cfg, "sample")
    ficheros = wio.descubrir_ficheros(cfg, "sample", [2020])
    bronze.ingerir(spark, cfg, "sample", ficheros, "e1")
    r1 = silver.construir_silver(spark, cfg, "sample", "e1", [2020])
    assert r1["equipo_anio"]["insertadas"] == 8
    r2 = silver.construir_silver(spark, cfg, "sample", "e2", [2020])
    assert r2["equipo_anio"] == {"operacion": "merge", "insertadas": 0, "actualizadas": 0}
    assert spark.table("wn_test_s_silver.equipo_anio").count() == 8
    version_antes = spark.sql("DESCRIBE HISTORY wn_test_s_silver.equipo_anio").first()["version"]
    # fichero corregido: mismo nombre, un valor distinto -> 1 fila actualizada, 0 insertadas
    import shutil
    origen = next(f.ruta for f in ficheros if f.entidad == "teams")
    lineas = origen.read_bytes().decode("utf-8").split("\n")
    campos = lineas[1].split(",")
    campos[5] = str(int(campos[5]) + 1)  # K + 1
    lineas[1] = ",".join(campos)
    corr = tmp_path / "entrada" / "teams" / origen.name
    corr.parent.mkdir(parents=True)
    corr.write_bytes("\n".join(lineas).encode("utf-8"))
    shutil.copyfile(next(f.ruta for f in ficheros if f.entidad == "champions"),
                    tmp_path / "entrada" / "champions_2020_main_event.csv")
    nuevos = wio.descubrir_ficheros(cfg, "sample", None, entrada=tmp_path / "entrada")
    b = bronze.ingerir(spark, cfg, "sample", nuevos, "e3")
    assert len(b.cargados) == 1 and len(b.omitidos) == 1  # solo el corregido es nuevo
    r3 = silver.construir_silver(spark, cfg, "sample", "e3", [2020])
    assert r3["equipo_anio"] == {"operacion": "merge", "insertadas": 0, "actualizadas": 1}
    # time travel: la versión anterior conserva el valor original
    t = "wn_test_s_silver.equipo_anio"
    k_ahora = spark.sql(f"SELECT sum(kills) s FROM {t}").first()["s"]
    k_antes = spark.sql(f"SELECT sum(kills) s FROM {t} VERSION AS OF {version_antes}").first()["s"]
    assert k_ahora == k_antes + 1


# --- gold: Wilson -------------------------------------------------------------------------------

def test_wilson_referencia_valores_conocidos():
    from worlds_nexus.gold import wilson_referencia

    assert wilson_referencia(0, 0) is None
    inf, sup = wilson_referencia(1, 1)
    assert round(inf, 4) == 0.2065 and sup == pytest.approx(1.0)
    inf, sup = wilson_referencia(10, 20)
    assert round(inf, 4) == 0.2993 and round(sup, 4) == 0.7007
    inf, sup = wilson_referencia(0, 5)
    assert inf == pytest.approx(0.0, abs=1e-12) and round(sup, 4) == 0.4345
    # siempre dentro de [0, 1] y más estrecho con más partidas
    a = wilson_referencia(6, 10)
    b = wilson_referencia(60, 100)
    assert 0 <= a[0] < b[0] < b[1] < a[1] <= 1


@pytest.mark.spark
def test_wilson_columna_igual_a_referencia(spark):
    from pyspark.sql import functions as F

    from worlds_nexus.gold import wilson, wilson_referencia

    casos = [(1, 1), (10, 20), (0, 5), (13, 20), (0, 0)]
    df = spark.createDataFrame(casos, "v int, n int")
    filas = df.select("v", "n", *wilson(F.col("v"), F.col("n"), 1.96)).collect()
    for r in filas:
        ref = wilson_referencia(r.v, r.n)
        if ref is None:
            assert r.wilson_inf is None and r.wilson_sup is None
        else:
            assert abs(r.wilson_inf - round(ref[0], 4)) < 1e-9
            assert abs(r.wilson_sup - round(ref[1], 4)) < 1e-9
