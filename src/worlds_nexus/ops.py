"""Ops: sesión Spark, catálogo, registro de ejecuciones, tareas, linaje y verificación."""

from __future__ import annotations

import re
import uuid
from datetime import datetime
from pathlib import Path

from worlds_nexus import io as wio

RUTA_SQL_CATALOGO = wio.RAIZ_REPO / "sql" / "01_catalogo_y_tablas.sql"


def nuevo_id_ejecucion() -> str:
    """Identificador de ejecución: AAAAMMDDTHHMMSS-xxxxxx."""
    return f"{datetime.now():%Y%m%dT%H%M%S}-{uuid.uuid4().hex[:6]}"


def prefijo(cfg: dict, dataset: str) -> str:
    return cfg["catalogo"]["prefijo"][dataset]


def nombres(cfg: dict, dataset: str) -> dict[str, str]:
    """Bases de datos del dataset: {'bronze': 'wn_bronze', ...}."""
    p = prefijo(cfg, dataset)
    return {capa: f"{p}{capa}" for capa in ("bronze", "silver", "gold", "ops")}


def crear_sesion(cfg: dict, app_name: str | None = None):
    """SparkSession con Hive (metastore Derby). Solo una a la vez (regla 4 de CLAUDE.md)."""
    from pyspark.sql import SparkSession

    builder = (
        SparkSession.builder.appName(app_name or cfg["spark"]["app_name"])
        .config("spark.ui.showConsoleProgress", "false")
        .enableHiveSupport()
    )
    particiones = cfg.get("spark", {}).get("shuffle_partitions")
    if particiones:
        builder = builder.config("spark.sql.shuffle.partitions", str(particiones))
    spark = builder.getOrCreate()
    spark.sparkContext.setLogLevel("ERROR")
    return spark


def sentencias_sql(texto: str, variables: dict[str, str]) -> list[str]:
    """Sustituye ${var} y separa por ';' al final de línea, ignorando comentarios '--'."""
    for k, v in variables.items():
        texto = texto.replace("${" + k + "}", v)
    lineas = [ln for ln in texto.splitlines() if not ln.strip().startswith("--")]
    bloques = re.split(r";\s*$", "\n".join(lineas), flags=re.M)
    return [b.strip() for b in bloques if b.strip()]


def asegurar_catalogo(spark, cfg: dict, dataset: str, ruta_sql: Path = RUTA_SQL_CATALOGO) -> int:
    """Ejecuta sql/01_catalogo_y_tablas.sql (idempotente). Devuelve nº de sentencias."""
    variables = {"prefijo": prefijo(cfg, dataset), "ruta_bronze": cfg["rutas"]["bronze"]}
    sentencias = sentencias_sql(ruta_sql.read_text(encoding="utf-8"), variables)
    for s in sentencias:
        spark.sql(s)
    return len(sentencias)
