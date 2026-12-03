"""Configuración común de pytest.

El fixture `spark` crea una sesión local (local[2], sin Hive, Delta activado) para los tests
marcados con `spark`. Debe ejecutarse dentro de nexus-jupyter y nunca a la vez que otra
aplicación Spark (el metastore Derby admite una sola conexión).
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))
sys.path.insert(0, str(RAIZ / "scripts"))


@pytest.fixture(scope="session")
def spark(tmp_path_factory):
    pyspark = pytest.importorskip("pyspark")  # noqa: F841 - solo comprueba que existe
    from pyspark.sql import SparkSession

    almacen = tmp_path_factory.mktemp("warehouse")
    sesion = (
        SparkSession.builder.master("local[2]")
        .appName("worlds-nexus-tests")
        .config("spark.sql.extensions", "io.delta.sql.DeltaSparkSessionExtension")
        .config("spark.sql.catalog.spark_catalog",
                "org.apache.spark.sql.delta.catalog.DeltaCatalog")
        .config("spark.sql.warehouse.dir", str(almacen))
        .config("spark.sql.shuffle.partitions", "2")
        .config("spark.ui.enabled", "false")
        .config("spark.driver.host", "localhost")
        .getOrCreate()
    )
    yield sesion
    sesion.stop()


@pytest.fixture()
def tmp_delta(tmp_path):
    """Ruta temporal para tablas Delta por ruta."""
    return tmp_path / "delta"
