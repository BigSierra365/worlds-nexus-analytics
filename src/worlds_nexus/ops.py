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


# --- registro de ejecuciones, tareas y linaje --------------------------------------------

def _sql_texto(valor) -> str:
    if valor is None:
        return "NULL"
    return "'" + str(valor).replace("\\", "\\\\").replace("'", "\\'") + "'"


def registrar_inicio(spark, cfg: dict, dataset: str, id_ejecucion: str, anios: str,
                     parametros: str) -> None:
    bd = nombres(cfg, dataset)["ops"]
    spark.sql(f"""INSERT INTO {bd}.pipeline_ejecuciones VALUES (
        {_sql_texto(id_ejecucion)}, current_timestamp(), NULL, NULL, 'en_curso',
        {_sql_texto(dataset)}, {_sql_texto(anios)}, {_sql_texto(parametros)}, NULL, NULL)""")


def registrar_fin(spark, cfg: dict, dataset: str, id_ejecucion: str, estado: str,
                  codigo: int, error: str | None) -> None:
    bd = nombres(cfg, dataset)["ops"]
    spark.sql(f"""UPDATE {bd}.pipeline_ejecuciones
        SET fin = current_timestamp(),
            duracion_s = (unix_millis(current_timestamp()) - unix_millis(inicio)) / 1000.0,
            estado = {_sql_texto(estado)}, codigo_salida = {codigo},
            mensaje_error = {_sql_texto(error)}
        WHERE id_ejecucion = {_sql_texto(id_ejecucion)}""")


def registrar_tarea(spark, cfg: dict, dataset: str, fila: dict) -> None:
    bd = nombres(cfg, dataset)["ops"]
    df = spark.createDataFrame(
        [(fila["id_ejecucion"], fila["tarea"], fila["orden"], fila["intento"], fila["inicio"],
          fila["fin"], fila["duracion_s"], fila["estado"], fila.get("filas_leidas"),
          fila.get("filas_escritas"), fila.get("mensaje_error"))],
        "id_ejecucion string, tarea string, orden int, intento int, inicio timestamp, "
        "fin timestamp, duracion_s double, estado string, filas_leidas long, "
        "filas_escritas long, mensaje_error string")
    df.write.format("delta").mode("append").saveAsTable(f"{bd}.pipeline_tareas")


def registrar_linaje(spark, cfg: dict, dataset: str, id_ejecucion: str, tarea: str,
                     entradas: list[tuple[str, str, str, int | None]]) -> None:
    from pyspark.sql import functions as F

    if not entradas:
        return
    bd = nombres(cfg, dataset)["ops"]
    filas = [(id_ejecucion, tarea, o, d, op, n) for o, d, op, n in entradas]
    (spark.createDataFrame(filas, "id_ejecucion string, tarea string, origen string, "
                                  "destino string, operacion string, filas long")
     .withColumn("fecha", F.current_timestamp())
     .write.format("delta").mode("append").saveAsTable(f"{bd}.linaje"))


# --- verificación ---------------------------------------------------------------------------

def _referencias_por_hash(cfg: dict) -> dict[str, int]:
    """sha256 -> filas, desde docs/expected_counts.json y los manifiestos de data/lake/entrada."""
    import json

    ref = json.loads(wio.resolver_ruta(cfg["referencia"]).read_text(encoding="utf-8"))
    por_hash = {f["sha256"]: f["filas"] for d in ref["datasets"].values()
                for f in d["ficheros"].values()}
    base = Path(cfg["rutas"]["entrada"])
    if base.is_dir():
        for m in base.glob("*/manifiesto.json"):
            for f in json.loads(m.read_text(encoding="utf-8"))["ficheros"].values():
                por_hash[f["sha256"]] = f["filas"]
    return por_hash


def verificar(spark, cfg: dict, dataset: str) -> list[tuple[str, str, str, bool]]:
    """Comprobaciones de conciliación. Devuelve (comprobación, esperado, obtenido, ok)."""
    import json

    from pyspark.sql import functions as F

    bd = nombres(cfg, dataset)
    res: list[tuple[str, str, str, bool]] = []
    por_hash = _referencias_por_hash(cfg)
    # 1. CSV (referencia independiente) = bronze, por fichero y hash
    for tabla in ("teams_raw", "champions_raw"):
        for r in (spark.table(f"{bd['bronze']}.{tabla}").where(F.col("_dataset") == dataset)
                  .groupBy("_fichero_origen", "_hash_fichero").count().collect()):
            esperado = por_hash.get(r["_hash_fichero"])
            res.append((f"filas CSV = bronze: {r['_fichero_origen']} ({r['_hash_fichero'][:8]})",
                        str(esperado), str(r["count"]), esperado == r["count"]))
    # 2. bronze vigente = silver + claves en cuarentena (última validación)
    ultima = spark.sql(f"SELECT max(id_ejecucion) AS id FROM {bd['silver']}.calidad_metricas "
                       f"WHERE regla = 'R1'").first()["id"]
    from worlds_nexus.silver import leer_bronze_vigente

    for tabla, entidad in (("teams_raw", "equipo_anio"), ("champions_raw", "campeon_anio")):
        b = leer_bronze_vigente(spark, cfg, dataset, tabla, None).count()
        s = spark.table(f"{bd['silver']}.{entidad}").count()
        q = (spark.table(f"{bd['silver']}.cuarentena")
             .where((F.col("id_ejecucion") == ultima) & (F.col("entidad") == entidad))
             .select("clave").distinct().count())
        res.append((f"bronze vigente = silver + cuarentena: {entidad}", str(b), f"{s} + {q}",
                    b == s + q))
    # 3. partidas por año en gold
    g = bd["gold"]
    for r in spark.sql(f"""SELECT a.anio, a.num_partidas, e.gp / 2 AS pe, c.gp / 10 AS pc
            FROM {g}.dim_anio a
            JOIN (SELECT anio, sum(partidas) gp FROM {g}.fact_equipo_anio GROUP BY anio) e
              ON e.anio = a.anio
            JOIN (SELECT anio, sum(partidas) gp FROM {g}.fact_campeon_anio GROUP BY anio) c
              ON c.anio = a.anio ORDER BY a.anio""").collect():
        res.append((f"partidas {r['anio']}: dim = equipos/2 = campeones/10",
                    str(r["num_partidas"]), f"{r['pe']:g} / {r['pc']:g}",
                    r["num_partidas"] == r["pe"] == r["pc"]))
    # 4. filas silver = hechos = marts
    for ent, fact, mart in (("equipo_anio", "fact_equipo_anio", "mart_equipo_anio"),
                            ("campeon_anio", "fact_campeon_anio", "mart_campeon_anio")):
        n = [spark.table(t).count() for t in (f"{bd['silver']}.{ent}", f"{g}.{fact}",
                                               f"{g}.{mart}")]
        res.append((f"filas silver = hecho = mart: {ent}", str(n[0]), f"{n[1]} / {n[2]}",
                    n[0] == n[1] == n[2]))
    # 5. recuentos esperados aprobados (si existen para el dataset y los mismos años)
    ref = json.loads(wio.resolver_ruta(cfg["referencia"]).read_text(encoding="utf-8"))
    esp = ref.get("esperado_pipeline", {}).get(dataset)
    anios = sorted(r[0] for r in spark.table(f"{g}.dim_anio").select("anio").collect())
    if esp and esp.get("anios") == anios:
        prefijo_real = "wn_"
        for tabla, n_esp in esp["tablas"].items():
            nombre = tabla.replace(prefijo_real, prefijo(cfg, dataset), 1)
            n = spark.table(nombre).count()
            res.append((f"recuento esperado: {tabla}", str(n_esp), str(n), n == n_esp))
    return res


def imprimir_verificacion(resultados: list[tuple[str, str, str, bool]], log=print) -> bool:
    ancho = max(len(r[0]) for r in resultados)
    log(f"{'comprobación':<{ancho}} | {'esperado':>10} | {'obtenido':>14} | resultado")
    for c, e, o, ok in resultados:
        log(f"{c:<{ancho}} | {e:>10} | {o:>14} | {'OK' if ok else 'KO'}")
    n_ko = sum(not r[3] for r in resultados)
    log(f"Verificación: {len(resultados) - n_ko} OK, {n_ko} KO")
    return n_ko == 0


def verificar_cli(config: str, dataset: str) -> int:
    cfg = wio.cargar_config(config)
    spark = crear_sesion(cfg, f"verify_{dataset}")
    try:
        return 0 if imprimir_verificacion(verificar(spark, cfg, dataset)) else 3
    finally:
        spark.stop()
