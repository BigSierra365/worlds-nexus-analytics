"""Silver: tipado, normalización de porcentajes, año y región, y MERGE por clave de negocio.

Todo con funciones nativas de Spark (sin UDF): las funciones de este módulo devuelven
expresiones `Column` que se construyen en el driver.
"""

from __future__ import annotations

import csv

from worlds_nexus import io as wio
from worlds_nexus import ops

# (columna bronze, columna silver, tipo): tipo en {texto, int, dec, pct}
COLS_EQUIPOS = [
    ("team", "equipo", "texto"), ("gp", "partidas", "int"), ("w", "victorias", "int"),
    ("l", "derrotas", "int"), ("agt", "duracion_media_min", "dec"), ("k", "kills", "int"),
    ("d", "muertes", "int"), ("kd", "ratio_kd", "dec"), ("ckpm", "kills_combinadas_min", "dec"),
    ("gpr", "gpr", "dec"), ("gspd", "dif_oro_gastado_pct", "pct"),
    ("egr", "rating_juego_temprano", "dec"), ("mlr", "rating_juego_medio_tardio", "dec"),
    ("gd15", "dif_oro_15", "int"), ("fb_pct", "pct_primera_sangre", "pct"),
    ("ft_pct", "pct_primera_torre", "pct"), ("f3t_pct", "pct_primeras_tres_torres", "pct"),
    ("ppg", "placas_por_partida", "dec"), ("hld_pct", "pct_heraldo", "pct"),
    ("grb_pct", "pct_larvas", "pct"), ("fd_pct", "pct_primer_dragon", "pct"),
    ("drg_pct", "pct_dragones", "pct"), ("eld_pct", "pct_dragon_ancestral", "pct"),
    ("fbn_pct", "pct_primer_baron", "pct"), ("bn_pct", "pct_barones", "pct"),
    ("lne_pct", "pct_control_linea", "pct"), ("jng_pct", "pct_control_jungla", "pct"),
    ("wpm", "wards_min", "dec"), ("cwpm", "wards_control_min", "dec"),
    ("wcpm", "wards_limpiados_min", "dec"),
]
COLS_CAMPEONES = [
    ("champion", "campeon", "texto"), ("pos", "posicion", "posicion"), ("gp", "partidas", "int"),
    ("p_pct", "pct_pick", "pct"), ("b_pct", "pct_ban", "pct"), ("pb_pct", "pct_presencia", "pct"),
    ("w_pct", "pct_victorias", "pct"), ("ctr_pct", "pct_counter_pick", "pct"),
    ("k", "kills", "int"), ("d", "muertes", "int"), ("a", "asistencias", "int"),
    ("kda", "kda", "dec"), ("kp", "pct_participacion_kills", "pct"),
    ("dth_pct", "pct_muertes_equipo", "pct"), ("fb_pct", "pct_primera_sangre", "pct"),
    ("gd10", "dif_oro_10", "int"), ("xpd10", "dif_xp_10", "int"), ("csd10", "dif_cs_10", "dec"),
    ("cspm", "cs_min", "dec"), ("cs_pct_p15", "pct_cs_post15", "pct"), ("dpm", "dano_min", "int"),
    ("dmg_pct", "pct_dano", "pct"), ("gold_pct", "pct_oro", "pct"), ("wpm", "wards_min", "dec"),
    ("wcpm", "wards_limpiados_min", "dec"),
]
POSICIONES = {"Top": "top", "Jungle": "jungla", "Middle": "medio", "ADC": "tirador",
              "Support": "soporte", "-": "ninguna"}
TIPOS_SQL = {"int": "int", "dec": "decimal(8,2)", "pct": "decimal(9,4)"}
TECNICAS = ["_dataset", "_fichero_origen", "_hash_fichero", "_fecha_ingesta", "_id_ejecucion"]
CLAVES = {"equipo_anio": ["anio", "equipo"], "campeon_anio": ["anio", "campeon", "posicion"]}


# --- expresiones de parseo (Column) ------------------------------------------------------------

def es_vacio(c):
    """Nulo, cadena vacía o '-' (sin dato en origen)."""
    from pyspark.sql import functions as F

    return c.isNull() | (F.trim(c) == "") | (F.trim(c) == "-")


def pct_a_decimal(c):
    """'45%' -> 0.4500; '-4.1%' -> -0.0410; vacío o '-' -> null; no numérico -> null (R2)."""
    from pyspark.sql import functions as F

    numero = F.regexp_replace(F.trim(c), "%$", "").try_cast("decimal(9,4)")
    return F.when(es_vacio(c), F.lit(None)).otherwise(numero / F.lit(100)).cast("decimal(9,4)")


def num_o_nulo(c, tipo: str):
    from pyspark.sql import functions as F

    return F.when(es_vacio(c), F.lit(None)).otherwise(F.trim(c).try_cast(TIPOS_SQL[tipo]))


def mapear_posicion(c):
    from pyspark.sql import functions as F

    mapa = F.create_map(*[x for k, v in POSICIONES.items() for x in (F.lit(k), F.lit(v))])
    return F.element_at(mapa, F.trim(c))


def anio_de_fichero(c):
    from pyspark.sql import functions as F

    return F.regexp_extract(c, r"_(\d{4})_main_event\.csv$", 1).cast("int")


def _tipar(df, columnas):
    """Proyección tipada + array `_errores_r2` con las columnas no convertibles + `_registro`."""
    from pyspark.sql import functions as F

    exprs, errores = [], []
    for b, s, tipo in columnas:
        origen = F.col(b)
        if tipo == "texto":
            e = F.trim(origen)
        elif tipo == "posicion":
            e = mapear_posicion(origen)
        elif tipo == "pct":
            e = pct_a_decimal(origen)
        else:
            e = num_o_nulo(origen, tipo)
        exprs.append(e.alias(s))
        if tipo == "texto":
            errores.append(F.when(es_vacio(origen), F.lit(s)))
        else:
            errores.append(F.when(~es_vacio(origen) & e.isNull(), F.lit(s)))
    bronze_cols = [b for b, _, _ in columnas]
    return df.select(
        anio_de_fichero(F.col("_fichero_origen")).alias("anio"),
        *exprs,
        F.filter(F.array(*errores), lambda x: x.isNotNull()).alias("_errores_r2"),
        F.to_json(F.struct(*bronze_cols)).alias("_registro"),
        *TECNICAS,
    )


def tipar_equipos(df_bronze, df_regiones):
    """df_regiones: columnas (equipo, region)."""
    from pyspark.sql import functions as F

    t = _tipar(df_bronze, COLS_EQUIPOS)
    return t.join(F.broadcast(df_regiones), "equipo", "left")


def tipar_campeones(df_bronze):
    from pyspark.sql import functions as F

    t = _tipar(df_bronze, COLS_CAMPEONES)
    victorias = F.when(F.col("partidas") > 0,
                       F.round(F.col("pct_victorias") * F.col("partidas")).cast("int"))
    return t.withColumn("victorias_estimadas", victorias)


def columnas_negocio(entidad: str) -> list[str]:
    cols = COLS_EQUIPOS if entidad == "equipo_anio" else COLS_CAMPEONES
    extra = ["region"] if entidad == "equipo_anio" else ["victorias_estimadas"]
    return ["anio"] + [s for _, s, _ in cols] + extra


def con_hash_registro(df, entidad: str):
    from pyspark.sql import functions as F

    cols = [F.coalesce(F.col(c).cast("string"), F.lit("∅")) for c in columnas_negocio(entidad)]
    return df.withColumn("_hash_registro", F.sha2(F.concat_ws("|", *cols), 256))


# --- lectura -------------------------------------------------------------------------------------

def regiones_df(spark, cfg: dict):
    ruta = wio.resolver_ruta(cfg["ficheros"]["equipos_region"])
    with open(ruta, encoding="utf-8", newline="") as fh:
        filas = [(r["equipo"], r["region"]) for r in csv.DictReader(fh)]
    return spark.createDataFrame(filas, "equipo string, region string")


def leer_bronze_vigente(spark, cfg: dict, dataset: str, tabla: str, anios: list[int] | None):
    """Filas de bronze de la versión más reciente de cada fichero (un fichero corregido
    sustituye a su versión anterior)."""
    from pyspark.sql import Window
    from pyspark.sql import functions as F

    df = spark.table(f"{ops.nombres(cfg, dataset)['bronze']}.{tabla}").where(
        F.col("_dataset") == dataset)
    if anios:
        df = df.where(anio_de_fichero(F.col("_fichero_origen")).isin(anios))
    w = Window.partitionBy("_fichero_origen")
    return (df.withColumn("_ultima", F.max("_fecha_ingesta").over(w))
            .where(F.col("_fecha_ingesta") == F.col("_ultima")).drop("_ultima"))


# --- escritura -----------------------------------------------------------------------------------

def merge_entidad(spark, tabla: str, df, claves: list[str]) -> dict:
    """MERGE por clave de negocio: actualiza solo si cambia `_hash_registro`; inserta lo nuevo."""
    from delta.tables import DeltaTable

    if not spark.catalog.tableExists(tabla):
        df.write.format("delta").saveAsTable(tabla)
        n = spark.table(tabla).count()
        return {"operacion": "create", "insertadas": n, "actualizadas": 0}
    cond = " AND ".join(f"t.{c} = s.{c}" for c in claves)
    (DeltaTable.forName(spark, tabla).alias("t").merge(df.alias("s"), cond)
     .whenMatchedUpdateAll(condition="t._hash_registro <> s._hash_registro")
     .whenNotMatchedInsertAll().execute())
    m = (spark.sql(f"DESCRIBE HISTORY {tabla} LIMIT 1").first()["operationMetrics"])
    return {"operacion": "merge", "insertadas": int(m.get("numTargetRowsInserted", 0)),
            "actualizadas": int(m.get("numTargetRowsUpdated", 0))}


def construir_silver(spark, cfg: dict, dataset: str, id_ejecucion: str,
                     anios: list[int] | None = None, full_refresh: bool = False) -> dict:
    """Bronze vigente -> tipado -> reglas R1-R7 -> MERGE en silver + cuarentena + métricas."""
    from worlds_nexus import calidad

    bd = ops.nombres(cfg, dataset)["silver"]
    if full_refresh:
        for t in CLAVES:
            spark.sql(f"DROP TABLE IF EXISTS {bd}.{t}")
    bt = leer_bronze_vigente(spark, cfg, dataset, "teams_raw", anios)
    bc = leer_bronze_vigente(spark, cfg, dataset, "champions_raw", anios)
    te = tipar_equipos(bt, regiones_df(spark, cfg))
    tc = tipar_campeones(bc)
    res = calidad.evaluar(te, tc, cfg, dataset, id_ejecucion)
    salida = {"leidas": {"equipo_anio": res.revisados["equipo_anio"],
                         "campeon_anio": res.revisados["campeon_anio"]}}
    validos = (("equipo_anio", res.validos_equipos), ("campeon_anio", res.validos_campeones))
    for entidad, df in validos:
        df = con_hash_registro(df.select(*columnas_negocio(entidad), *TECNICAS), entidad)
        salida[entidad] = merge_entidad(spark, f"{bd}.{entidad}", df, CLAVES[entidad])
    calidad.escribir_cuarentena(spark, f"{bd}.cuarentena", res.cuarentena)
    calidad.escribir_metricas(spark, f"{bd}.calidad_metricas", res.metricas, id_ejecucion)
    salida["cuarentena"] = res.rechazos_por_regla
    salida["validas"] = res.validos
    return salida
