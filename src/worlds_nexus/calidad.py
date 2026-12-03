"""Calidad: reglas R1-R7 como expresiones nativas, cuarentena y métricas.

Orden de evaluación (R8 ya se comprobó en bronze antes de escribir):
1. Reglas por fila: R1 (clave única), R2 (tipos), R3 (consistencia), R5 (campeón válido,
   opcional) y R7 (región).
2. Reglas por año, solo sobre las filas que pasan las reglas por fila: R4 (partidas de
   campeones / 10 = partidas de equipos / 2) y R6 (equipos y partidas dentro del rango).
Una fila que incumple varias reglas aparece una vez por regla en la cuarentena.
"""

from __future__ import annotations

import csv
from dataclasses import dataclass, field

from worlds_nexus import io as wio

REGLAS = {
    "equipo_anio": ["R1", "R2", "R3", "R4", "R6", "R7"],
    "campeon_anio": ["R1", "R2", "R3", "R4", "R5", "R6"],
}
PCT_CON_SIGNO = {"dif_oro_gastado_pct"}  # diferencia porcentual: puede ser negativa


@dataclass
class ResultadoCalidad:
    validos_equipos: object
    validos_campeones: object
    cuarentena: object
    metricas: list[dict] = field(default_factory=list)
    revisados: dict = field(default_factory=dict)
    validos: dict = field(default_factory=dict)
    rechazos_por_regla: dict = field(default_factory=dict)


def _fallo(regla: str, cond, motivo):
    from pyspark.sql import functions as F

    return F.when(cond, F.struct(F.lit(regla).alias("regla"), motivo.alias("motivo")))


def _sin_nulos(*fallos):
    from pyspark.sql import functions as F

    return F.filter(F.array(*fallos), lambda x: x.isNotNull())


def _pct_fuera_de_rango(columnas: list[str]):
    from pyspark.sql import functions as F

    fuera = [F.when((F.col(c) < 0) | (F.col(c) > 1), F.lit(c)) for c in columnas]
    return F.array_join(F.filter(F.array(*fuera), lambda x: x.isNotNull()), ", ")


def fallos_fila_equipos(df):
    from pyspark.sql import Window
    from pyspark.sql import functions as F

    from worlds_nexus.silver import COLS_EQUIPOS

    pcts = [s for _, s, t in COLS_EQUIPOS if t == "pct" and s not in PCT_CON_SIGNO]
    n_clave = F.count(F.lit(1)).over(Window.partitionBy("anio", "equipo"))
    fuera = _pct_fuera_de_rango(pcts)
    return df.withColumn("_fallos", _sin_nulos(
        _fallo("R1", n_clave > 1, F.format_string("clave (anio, equipo) repetida en %d filas",
                                                    n_clave)),
        _fallo("R2", F.size("_errores_r2") > 0,
               F.concat(F.lit("valor no convertible en: "), F.array_join("_errores_r2", ", "))),
        _fallo("R3", F.col("partidas") <= 0,
               F.format_string("GP (%s) no es mayor que 0", F.col("partidas"))),
        _fallo("R3", (F.col("victorias") + F.col("derrotas")) != F.col("partidas"),
               F.format_string("W+L (%s) distinto de GP (%s)",
                               F.col("victorias") + F.col("derrotas"), F.col("partidas"))),
        _fallo("R3", fuera != "", F.concat(F.lit("porcentaje fuera de 0-100 en: "), fuera)),
        _fallo("R7", F.col("region").isNull() & F.col("equipo").isNotNull(),
               F.concat(F.lit("equipo sin mapeo de región: "), F.col("equipo"))),
    ))


def fallos_fila_campeones(df, campeones_validos: list[str] | None = None):
    from pyspark.sql import Window
    from pyspark.sql import functions as F

    from worlds_nexus.silver import COLS_CAMPEONES

    pcts = [s for _, s, t in COLS_CAMPEONES if t == "pct"]
    n_clave = F.count(F.lit(1)).over(Window.partitionBy("anio", "campeon", "posicion"))
    fuera = _pct_fuera_de_rango(pcts)
    fallos = [
        _fallo("R1", n_clave > 1,
               F.format_string("clave (anio, campeon, posicion) repetida en %d filas", n_clave)),
        _fallo("R2", F.size("_errores_r2") > 0,
               F.concat(F.lit("valor no convertible en: "), F.array_join("_errores_r2", ", "))),
        _fallo("R2", F.col("posicion").isNull(), F.lit("posición vacía o desconocida")),
        _fallo("R3", (F.col("posicion") != "ninguna") & (F.col("partidas") <= 0),
               F.format_string("GP (%s) no es mayor que 0", F.col("partidas"))),
        _fallo("R3", fuera != "", F.concat(F.lit("porcentaje fuera de 0-100 en: "), fuera)),
    ]
    if campeones_validos is not None:
        fallos.append(_fallo("R5", ~F.col("campeon").isin(campeones_validos),
                             F.concat(F.lit("campeón no está en la lista: "), F.col("campeon"))))
    return df.withColumn("_fallos", _sin_nulos(*fallos))


def fallos_anio(te, tc, rangos: dict | None) -> dict[int, list[tuple[str, str]]]:
    """R4 y R6 por año sobre filas válidas por fila. Devuelve {anio: [(regla, motivo)]}."""
    from pyspark.sql import functions as F

    ok_t = te.where(F.size("_fallos") == 0)
    ok_c = tc.where(F.size("_fallos") == 0)
    eq = {r["anio"]: (r["equipos"], r["gp"]) for r in ok_t.groupBy("anio").agg(
        F.count(F.lit(1)).alias("equipos"), F.sum("partidas").alias("gp")).collect()}
    ca = {r["anio"]: r["gp"] for r in ok_c.groupBy("anio").agg(
        F.sum("partidas").alias("gp")).collect()}
    fallos: dict[int, list[tuple[str, str]]] = {}
    for anio in sorted(set(eq) | set(ca)):
        if anio in eq and anio in ca:
            p_eq, p_ca = eq[anio][1] / 2, ca[anio] / 10
            if p_eq != p_ca:
                fallos.setdefault(anio, []).append(
                    ("R4", f"partidas {anio}: {p_eq:g} según equipos y {p_ca:g} según campeones"))
        if rangos and anio in eq:
            n_eq, partidas = eq[anio][0], eq[anio][1] / 2
            r_eq, r_pa = rangos["equipos"], rangos["partidas"]
            if not r_eq["min"] <= n_eq <= r_eq["max"]:
                fallos.setdefault(anio, []).append(
                    ("R6", f"{n_eq} equipos en {anio}, fuera de [{r_eq['min']}, {r_eq['max']}]"))
            if not r_pa["min"] <= partidas <= r_pa["max"]:
                fallos.setdefault(anio, []).append(
                    ("R6", f"{partidas:g} partidas en {anio}, fuera de "
                           f"[{r_pa['min']}, {r_pa['max']}]"))
    return fallos


def _aniadir_fallos_anio(df, fallos: dict):
    from pyspark.sql import functions as F

    if not fallos:
        return df
    extra = []
    for anio, lista in fallos.items():
        for regla, motivo in lista:
            extra.append(_fallo(regla, F.col("anio") == anio, F.lit(motivo)))
    return df.withColumn("_fallos", F.concat("_fallos", _sin_nulos(*extra)))


def _cuarentena(df, entidad: str, claves: list[str], id_ejecucion: str):
    from pyspark.sql import functions as F

    return (df.where(F.size("_fallos") > 0)
            .select(F.explode("_fallos").alias("f"), "_registro", "_fichero_origen",
                    "_hash_fichero", *claves)
            .select(F.lit(id_ejecucion).alias("id_ejecucion"), F.lit(entidad).alias("entidad"),
                    F.col("f.regla").alias("regla"), F.col("f.motivo").alias("motivo"),
                    F.concat_ws("|", *[F.coalesce(F.col(c).cast("string"), F.lit("∅"))
                                       for c in claves]).alias("clave"),
                    F.col("_registro").alias("registro"), "_fichero_origen", "_hash_fichero",
                    F.current_timestamp().alias("fecha")))


def _es_regla(regla: str):
    return lambda x: x["regla"] == regla


def _conteos(df, entidad: str) -> tuple[int, int, dict]:
    from pyspark.sql import functions as F

    aggs = [F.count(F.lit(1)).alias("total"),
            F.sum(F.when(F.size("_fallos") == 0, 1).otherwise(0)).alias("validos")]
    for r in REGLAS[entidad]:
        aggs.append(F.sum(F.when(F.exists("_fallos", _es_regla(r)), 1).otherwise(0)).alias(r))
    fila = df.agg(*aggs).first()
    return int(fila["total"]), int(fila["validos"] or 0), {
        r: int(fila[r] or 0) for r in REGLAS[entidad]}


def campeones_validos(cfg: dict) -> list[str] | None:
    if not cfg["calidad"].get("validar_campeones"):
        return None
    with open(wio.resolver_ruta(cfg["ficheros"]["campeones"]), encoding="utf-8") as fh:
        return [r["campeon"] for r in csv.DictReader(fh)]


def evaluar(te, tc, cfg: dict, dataset: str, id_ejecucion: str) -> ResultadoCalidad:
    from pyspark.sql import functions as F

    from worlds_nexus.silver import CLAVES

    lista = campeones_validos(cfg)
    te = fallos_fila_equipos(te).cache()
    tc = fallos_fila_campeones(tc, lista).cache()
    rangos = cfg["calidad"].get("rangos_por_anio", {}).get(dataset)
    por_anio = fallos_anio(te, tc, rangos)
    te = _aniadir_fallos_anio(te, por_anio)
    tc = _aniadir_fallos_anio(tc, por_anio)
    res = ResultadoCalidad(
        validos_equipos=te.where(F.size("_fallos") == 0),
        validos_campeones=tc.where(F.size("_fallos") == 0),
        cuarentena=_cuarentena(te, "equipo_anio", CLAVES["equipo_anio"], id_ejecucion).unionByName(
            _cuarentena(tc, "campeon_anio", CLAVES["campeon_anio"], id_ejecucion)),
    )
    for entidad, df in (("equipo_anio", te), ("campeon_anio", tc)):
        total, validos, por_regla = _conteos(df, entidad)
        res.revisados[entidad] = total
        res.validos[entidad] = validos
        res.rechazos_por_regla[entidad] = por_regla
        for regla, n in por_regla.items():
            if regla == "R5" and lista is None:
                continue
            res.metricas.append({"entidad": entidad, "regla": regla, "revisados": total,
                                 "validos": total - n, "rechazados": n,
                                 "resultado": "ok" if n == 0 else "con_rechazos"})
    return res


def escribir_cuarentena(spark, tabla: str, df) -> None:
    from delta.tables import DeltaTable

    (DeltaTable.forName(spark, tabla).alias("t")
     .merge(df.alias("s"), "t.id_ejecucion = s.id_ejecucion AND t.entidad = s.entidad "
                           "AND t.regla = s.regla AND t.clave = s.clave")
     .whenNotMatchedInsertAll().execute())


def escribir_metricas(spark, tabla: str, metricas: list[dict], id_ejecucion: str,
                      resultado_forzado: str | None = None) -> None:
    from pyspark.sql import functions as F

    if not metricas:
        return
    filas = [(id_ejecucion, m["entidad"], m["regla"], m["revisados"], m["validos"],
              m["rechazados"], m.get("umbral"), resultado_forzado or m["resultado"])
             for m in metricas]
    df = spark.createDataFrame(
        filas, "id_ejecucion string, entidad string, regla string, revisados long, validos long, "
               "rechazados long, umbral string, resultado string")
    df.withColumn("fecha", F.current_timestamp()).write.format("delta").mode(
        "append").saveAsTable(tabla)
