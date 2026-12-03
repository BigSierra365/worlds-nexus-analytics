"""Bronze: ingesta de los CSV como texto con columnas técnicas y comprobaciones R8.

- R8 se comprueba ANTES de escribir nada: cabecera distinta del contrato (schema drift) o un
  fichero cuyo SHA-256 coincide con el de otro fichero con distinto nombre (en el lote o ya
  cargado) detienen la carga con `ParadaR8`.
- Un fichero con el mismo nombre y el mismo hash que uno ya cargado se omite (idempotencia).
- Un fichero con el mismo nombre y hash distinto se trata como fichero corregido y se añade.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from worlds_nexus import io as wio
from worlds_nexus import ops

TABLAS = {"teams": "teams_raw", "champions": "champions_raw"}


class ParadaR8(RuntimeError):
    """Fichero duplicado o con deriva de esquema: la carga se detiene sin escribir."""


@dataclass
class ResultadoBronze:
    cargados: list[wio.FicheroOrigen] = field(default_factory=list)
    omitidos: list[wio.FicheroOrigen] = field(default_factory=list)
    filas_por_fichero: dict[str, int] = field(default_factory=dict)

    @property
    def filas_escritas(self) -> int:
        return sum(self.filas_por_fichero.values())


def tabla_bronze(cfg: dict, dataset: str, entidad: str) -> str:
    return f"{ops.nombres(cfg, dataset)['bronze']}.{TABLAS[entidad]}"


def ya_cargados(spark, cfg: dict, dataset: str) -> dict[str, set[str]]:
    """{entidad: {(nombre, hash), ...}} de lo que ya hay en bronze para este dataset."""
    from pyspark.sql import functions as F

    salida: dict[str, set] = {}
    for entidad in TABLAS:
        filas = (
            spark.table(tabla_bronze(cfg, dataset, entidad))
            .where(F.col("_dataset") == dataset)
            .select("_fichero_origen", "_hash_fichero").distinct().collect()
        )
        salida[entidad] = {(r[0], r[1]) for r in filas}
    return salida


def comprobar_r8(ficheros: list[wio.FicheroOrigen], cargados: dict[str, set]) -> None:
    """Lanza ParadaR8 si hay deriva de esquema o hash duplicado bajo otro nombre."""
    errores: list[str] = []
    for f in ficheros:
        difs = wio.comparar_cabecera(f.entidad, wio.leer_cabecera(f.ruta))
        if difs:
            errores.append(f"R8 deriva de esquema en {f.nombre}: {'; '.join(difs)}")
    por_hash: dict[str, set[str]] = {}
    for f in ficheros:
        por_hash.setdefault(f.sha256, set()).add(f.nombre)
    for conjunto in cargados.values():
        for nombre, h in conjunto:
            por_hash.setdefault(h, set()).add(nombre)
    for h, nombres_h in por_hash.items():
        if len(nombres_h) > 1 and any(f.sha256 == h for f in ficheros):
            errores.append(
                f"R8 fichero duplicado: {sorted(nombres_h)} tienen el mismo SHA-256 {h[:12]}…"
            )
    if errores:
        raise ParadaR8(" | ".join(errores))


def _leer_csv(spark, entidad: str, ficheros: list[wio.FicheroOrigen], dataset: str, id_ejec: str):
    from pyspark.sql import functions as F
    from pyspark.sql.types import StringType, StructField, StructType

    esquema = StructType([StructField(b, StringType(), True) for _, b in wio.CONTRATOS[entidad]])
    hashes = F.create_map(*[x for f in ficheros for x in (F.lit(f.nombre), F.lit(f.sha256))])
    df = (
        spark.read.option("header", True).option("quote", '"').option("escape", '"')
        .option("mode", "FAILFAST").schema(esquema)
        .csv([str(f.ruta) for f in ficheros])
        .withColumn("_fichero_origen", F.col("_metadata.file_name"))
    )
    return df.select(
        *[b for _, b in wio.CONTRATOS[entidad]],
        F.lit(dataset).alias("_dataset"),
        F.col("_fichero_origen"),
        F.element_at(hashes, F.col("_fichero_origen")).alias("_hash_fichero"),
        F.current_timestamp().alias("_fecha_ingesta"),
        F.lit(id_ejec).alias("_id_ejecucion"),
    )


def ingerir(
    spark,
    cfg: dict,
    dataset: str,
    ficheros: list[wio.FicheroOrigen],
    id_ejecucion: str,
) -> ResultadoBronze:
    """Comprueba R8 y añade a bronze los ficheros nuevos o corregidos."""
    cargados = ya_cargados(spark, cfg, dataset)
    res = ResultadoBronze()
    nuevos: list[wio.FicheroOrigen] = []
    for f in ficheros:
        if (f.nombre, f.sha256) in cargados[f.entidad]:
            res.omitidos.append(f)
        else:
            nuevos.append(f)
    comprobar_r8(nuevos, cargados)
    for entidad in TABLAS:
        lote = [f for f in nuevos if f.entidad == entidad]
        if not lote:
            continue
        df = _leer_csv(spark, entidad, lote, dataset, id_ejecucion).cache()
        conteos = {r[0]: r[1] for r in df.groupBy("_fichero_origen").count().collect()}
        df.write.format("delta").mode("append").saveAsTable(tabla_bronze(cfg, dataset, entidad))
        df.unpersist()
        res.filas_por_fichero.update(conteos)
        res.cargados.extend(lote)
    return res
