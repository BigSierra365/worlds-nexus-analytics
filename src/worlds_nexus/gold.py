"""Gold: dimensiones, hechos, marts e intervalo de Wilson (funciones nativas, sin UDF)."""

from __future__ import annotations

import math

from worlds_nexus import ops

ROLES = [("top", "Top", 1), ("jungla", "Jungla", 2), ("medio", "Medio", 3),
         ("tirador", "Tirador", 4), ("soporte", "Soporte", 5),
         ("ninguna", "Ninguna (solo baneado)", 6)]


def wilson_referencia(victorias: int, partidas: int, z: float = 1.96) -> tuple[float, float] | None:
    """Intervalo de Wilson en Python puro (referencia para los tests)."""
    if not partidas:
        return None
    p = victorias / partidas
    den = 1 + z * z / partidas
    centro = (p + z * z / (2 * partidas)) / den
    margen = z * math.sqrt(p * (1 - p) / partidas + z * z / (4 * partidas * partidas)) / den
    return centro - margen, centro + margen


def wilson(victorias, partidas, z: float):
    """Columnas (wilson_inf, wilson_sup) del intervalo de Wilson; nulas si partidas = 0."""
    from pyspark.sql import functions as F

    n = partidas.cast("double")
    p = victorias.cast("double") / n
    z2 = F.lit(z * z)
    den = F.lit(1.0) + z2 / n
    centro = (p + z2 / (F.lit(2.0) * n)) / den
    margen = F.lit(z) * F.sqrt(p * (F.lit(1.0) - p) / n + z2 / (F.lit(4.0) * n * n)) / den
    valido = partidas > 0
    return (F.when(valido, F.round(centro - margen, 4)).alias("wilson_inf"),
            F.when(valido, F.round(centro + margen, 4)).alias("wilson_sup"))


def _escribir(df, tabla: str) -> int:
    """Crea la tabla la primera vez; después sobrescribe solo los datos (INSERT OVERWRITE) para no
    alterar el esquema en el metastore Hive (INC-04)."""
    spark = df.sparkSession
    if spark.catalog.tableExists(tabla) and spark.table(tabla).columns == df.columns:
        df.write.insertInto(tabla, overwrite=True)
    else:
        spark.sql(f"DROP TABLE IF EXISTS {tabla}")
        df.write.format("delta").saveAsTable(tabla)
    return spark.table(tabla).count()


def construir_gold(spark, cfg: dict, dataset: str) -> dict:
    """Dimensiones (overwrite) y hechos (MERGE por grano) desde silver."""
    from pyspark.sql import functions as F

    from worlds_nexus.silver import merge_entidad

    bd = ops.nombres(cfg, dataset)
    eq = spark.table(f"{bd['silver']}.equipo_anio")
    ca = spark.table(f"{bd['silver']}.campeon_anio")
    g = bd["gold"]
    salida: dict[str, dict | int] = {}

    dim_anio = (eq.groupBy("anio").agg(F.count(F.lit(1)).alias("num_equipos"),
                                       (F.sum("partidas") / 2).cast("int").alias("num_partidas"))
                .join(ca.groupBy("anio").agg(F.countDistinct("campeon")
                                              .alias("num_campeones_distintos")), "anio", "left"))
    salida["dim_anio"] = _escribir(dim_anio, f"{g}.dim_anio")
    dim_equipo = (eq.groupBy("equipo").agg(F.first("region").alias("region"),
                                           F.min("anio").alias("primer_anio"),
                                           F.max("anio").alias("ultimo_anio"),
                                           F.count(F.lit(1)).alias("num_participaciones"))
                  .select(F.xxhash64("equipo").alias("sk_equipo"), "*"))
    salida["dim_equipo"] = _escribir(dim_equipo, f"{g}.dim_equipo")
    dim_campeon = (ca.groupBy("campeon").agg(F.min("anio").alias("primer_anio"),
                                             F.max("anio").alias("ultimo_anio"))
                   .select(F.xxhash64("campeon").alias("sk_campeon"), "*"))
    salida["dim_campeon"] = _escribir(dim_campeon, f"{g}.dim_campeon")
    dim_rol = spark.createDataFrame(ROLES, "rol string, nombre_rol string, orden int")
    salida["dim_rol"] = _escribir(dim_rol, f"{g}.dim_rol")

    excluir = {"equipo", "region", "_hash_registro", "_dataset", "_fichero_origen",
               "_hash_fichero", "_fecha_ingesta", "_id_ejecucion"}
    medidas_eq = [c for c in eq.columns if c not in excluir and c != "anio"]
    fact_eq = (eq.join(F.broadcast(spark.table(f"{g}.dim_equipo").select("sk_equipo", "equipo")),
                       "equipo")
               .select("anio", "sk_equipo", *medidas_eq))
    excluir_c = excluir | {"campeon", "posicion"}
    medidas_ca = [c for c in ca.columns if c not in excluir_c and c != "anio"]
    fact_ca = (ca.join(F.broadcast(spark.table(f"{g}.dim_campeon").select("sk_campeon", "campeon")),
                       "campeon")
               .select("anio", "sk_campeon", F.col("posicion").alias("rol"), *medidas_ca))
    for nombre, df, claves in (("fact_equipo_anio", fact_eq, ["anio", "sk_equipo"]),
                               ("fact_campeon_anio", fact_ca, ["anio", "sk_campeon", "rol"])):
        df = df.withColumn("_hash_registro", F.sha2(F.to_json(F.struct(*df.columns)), 256))
        salida[nombre] = merge_entidad(spark, f"{g}.{nombre}", df, claves)
    return salida


def publicar_marts(spark, cfg: dict, dataset: str) -> dict[str, int]:
    """Los 4 marts (overwrite) con winrate, intervalo de Wilson y partidas visibles."""
    from pyspark.sql import Window
    from pyspark.sql import functions as F

    g = ops.nombres(cfg, dataset)["gold"]
    z = float(cfg["calidad"]["wilson_z"])
    umbral = int(cfg["calidad"]["umbral_partidas_mart"])
    fe = spark.table(f"{g}.fact_equipo_anio")
    fc = spark.table(f"{g}.fact_campeon_anio")
    de = spark.table(f"{g}.dim_equipo").select("sk_equipo", "equipo", "region")
    dc = spark.table(f"{g}.dim_campeon").select("sk_campeon", "campeon")
    salida = {}

    winrate = F.round(F.col("victorias") / F.col("partidas"), 4)
    w_inf, w_sup = wilson(F.col("victorias"), F.col("partidas"), z)
    rk = Window.partitionBy("anio").orderBy(F.desc("wilson_inf"), F.desc("partidas"))
    mart_eq = (fe.join(F.broadcast(de), "sk_equipo")
               .select("anio", "equipo", "region", "partidas", "victorias",
                       winrate.alias("winrate"), w_inf, w_sup,
                       F.round(F.col("kills") / F.col("partidas"), 2).alias("kills_por_partida"),
                       F.round(F.col("muertes") / F.col("partidas"), 2)
                       .alias("muertes_por_partida"),
                       "dif_oro_15", "duracion_media_min")
               .withColumn("ranking_winrate_anio", F.rank().over(rk)))
    salida["mart_equipo_anio"] = _escribir(mart_eq, f"{g}.mart_equipo_anio")

    ci, cs = wilson(F.col("victorias_estimadas"), F.col("partidas"), z)
    mart_ca = (fc.join(F.broadcast(dc), "sk_campeon")
               .select("anio", "campeon", "rol", "partidas", "victorias_estimadas",
                       F.when(F.col("partidas") > 0, F.round(F.col("victorias_estimadas")
                                                               / F.col("partidas"), 4))
                       .alias("winrate"), ci, cs, "pct_presencia", "pct_ban", "kda", "dano_min"))
    salida["mart_campeon_anio"] = _escribir(mart_ca, f"{g}.mart_campeon_anio")

    jugados = fc.where(F.col("rol") != "ninguna").join(F.broadcast(dc), "sk_campeon")
    orden = Window.partitionBy("anio", "rol").orderBy(F.desc("partidas"), F.asc("campeon"))
    ranking = jugados.withColumn("pos", F.row_number().over(orden))

    def ponderado(c):
        return F.round(F.sum(F.col(c) * F.col("partidas")) / F.sum("partidas"), 2)

    agregado = ranking.groupBy("anio", "rol").agg(
        F.sum("partidas").alias("partidas_rol"),
        F.countDistinct("campeon").alias("campeones_distintos"),
        F.round(F.sum(F.when(F.col("pos") <= 3, F.col("partidas"))) / F.sum("partidas"), 4)
        .alias("concentracion_top3"),
        ponderado("kda").alias("kda_ponderado"),
        ponderado("dano_min").alias("dano_min_ponderado"),
        ponderado("cs_min").alias("cs_min_ponderado"))
    top = ranking.where(F.col("pos") == 1).select(
        "anio", "rol", F.col("campeon").alias("campeon_mas_jugado"),
        F.col("partidas").alias("partidas_campeon_mas_jugado"), "victorias_estimadas")
    ti, ts = wilson(F.col("victorias_estimadas"), F.col("partidas_campeon_mas_jugado"), z)
    mart_rol = (agregado.join(top, ["anio", "rol"])
                .select("anio", "rol", "partidas_rol", "campeones_distintos", "concentracion_top3",
                        "kda_ponderado", "dano_min_ponderado", "cs_min_ponderado",
                        "campeon_mas_jugado", "partidas_campeon_mas_jugado",
                        F.round(F.col("victorias_estimadas") / F.col("partidas_campeon_mas_jugado"),
                                4).alias("winrate_campeon_mas_jugado"), ti, ts))
    salida["mart_rol_anio"] = _escribir(mart_rol, f"{g}.mart_rol_anio")

    por_region = fe.join(F.broadcast(de), "sk_equipo")
    mejor = (por_region.withColumn("wi", wilson(F.col("victorias"), F.col("partidas"), z)[0])
             .withColumn("p", F.row_number().over(
                 Window.partitionBy("anio", "region").orderBy(F.desc("wi"), F.asc("equipo"))))
             .where("p = 1").select("anio", "region", F.col("equipo").alias("mejor_equipo")))
    ri, rs = wilson(F.col("victorias"), F.col("partidas"), z)
    mart_reg = (por_region.groupBy("anio", "region")
                .agg(F.count(F.lit(1)).alias("equipos"), F.sum("partidas").alias("partidas"),
                     F.sum("victorias").alias("victorias"))
                .join(mejor, ["anio", "region"])
                .select("anio", "region", "equipos", "partidas", "victorias",
                        winrate.alias("winrate"), ri, rs, "mejor_equipo"))
    salida["mart_region_anio"] = _escribir(mart_reg, f"{g}.mart_region_anio")

    spark.sql(f"""CREATE OR REPLACE VIEW {g}.vw_resumen_anio
        COMMENT 'Resumen por año: equipos, partidas, campeones y mejor equipo (Wilson)'
        AS SELECT a.anio, a.num_equipos, a.num_partidas, a.num_campeones_distintos,
                  m.equipo AS mejor_equipo, m.winrate, m.wilson_inf, m.partidas
           FROM {g}.dim_anio a
           LEFT JOIN (SELECT *, row_number() OVER (PARTITION BY anio
                                                   ORDER BY wilson_inf DESC, equipo) AS p
                      FROM {g}.mart_equipo_anio WHERE partidas >= {umbral}) m
             ON m.anio = a.anio AND m.p = 1""")
    return salida
