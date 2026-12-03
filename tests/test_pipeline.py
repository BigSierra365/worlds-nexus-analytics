"""Tests del orquestador: CLI (sin Spark) y extremo a extremo con la muestra (Spark)."""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from worlds_nexus import io as wio
from worlds_nexus import run_pipeline as rp


def test_orden_de_tareas():
    assert rp.TAREAS == ["ingesta_bronze", "validar_silver", "construir_gold",
                         "publicar_marts", "verificar"]


def test_parseo_de_argumentos():
    a = rp.parsear_args(["--dataset", "real", "--anios", "2020-2022", "--reintentos", "2",
                         "--fallo-forzado", "construir_gold"])
    assert a.dataset == "real" and a.lista_anios == [2020, 2021, 2022]
    assert a.reintentos == 2 and a.fallo_forzado == "construir_gold"
    assert rp.parsear_args(["--anios", "2020,2026"]).lista_anios == [2020, 2026]


@pytest.mark.parametrize("argv", [["--fallo-forzado", "tarea_inexistente"],
                                  ["--dataset", "otro"], ["--anios", "2025-2020"],
                                  ["--reintentos", "-1"]])
def test_argumentos_invalidos_devuelven_4(argv):
    assert rp.main(argv) == 4


def _config_test(tmp_path: Path, prefijo: str) -> Path:
    cfg = wio.cargar_config()
    cfg["catalogo"]["prefijo"] = {"sample": prefijo, "real": prefijo + "real_"}
    cfg["rutas"]["bronze"] = str(tmp_path / "bronze")
    cfg["rutas"]["logs"] = str(tmp_path / "logs")
    cfg["rutas"]["entrada"] = str(tmp_path / "entrada")
    ruta = tmp_path / "pipeline_test.yaml"
    ruta.write_text(yaml.safe_dump(cfg, allow_unicode=True), encoding="utf-8")
    return ruta


@pytest.mark.spark
def test_pipeline_extremo_a_extremo_con_la_muestra(spark, tmp_path):
    conf = _config_test(tmp_path, "wn_test_e2e_")
    codigo = rp.main(["--config", str(conf), "--dataset", "sample", "--anios", "2020-2022"],
                     spark=spark)
    assert codigo == 0
    tareas = spark.table("wn_test_e2e_ops.pipeline_tareas").collect()
    assert [t.tarea for t in sorted(tareas, key=lambda t: t.orden)] == rp.TAREAS
    assert all(t.estado == "ok" for t in tareas)
    ej = spark.table("wn_test_e2e_ops.pipeline_ejecuciones").first()
    assert ej.estado == "ok" and ej.codigo_salida == 0
    assert spark.table("wn_test_e2e_gold.mart_equipo_anio").count() == 24
    assert spark.table("wn_test_e2e_ops.linaje").count() > 0
    assert list((tmp_path / "logs").glob("*.log"))
    # fallo forzado con un reintento: intento 1 fallido, intento 2 ok, salida 0
    codigo = rp.main(["--config", str(conf), "--dataset", "sample", "--anios", "2020-2022",
                      "--fallo-forzado", "construir_gold", "--reintentos", "1"], spark=spark)
    assert codigo == 0
    intentos = (spark.table("wn_test_e2e_ops.pipeline_tareas")
                .where("tarea = 'construir_gold'").orderBy("inicio").collect())
    assert [(t.intento, t.estado) for t in intentos][-2:] == [(1, "fallida"), (2, "ok")]
    # sin reintentos: salida 1 y tareas posteriores omitidas
    codigo = rp.main(["--config", str(conf), "--dataset", "sample", "--anios", "2020-2022",
                      "--fallo-forzado", "publicar_marts"], spark=spark)
    assert codigo == 1
    ultima = spark.sql("SELECT * FROM wn_test_e2e_ops.pipeline_ejecuciones "
                       "ORDER BY inicio DESC LIMIT 1").first()
    assert ultima.estado == "fallida" and ultima.codigo_salida == 1
    omitidas = spark.table("wn_test_e2e_ops.pipeline_tareas").where(
        f"id_ejecucion = '{ultima.id_ejecucion}' AND estado = 'omitida'").collect()
    assert [t.tarea for t in omitidas] == ["verificar"]
