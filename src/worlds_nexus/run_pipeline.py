"""Orquestación del pipeline (equivalente local a un job de Lakeflow Jobs).

ingesta_bronze -> validar_silver -> construir_gold -> publicar_marts -> verificar

Códigos de salida: 0 ok · 1 tarea fallida tras sus reintentos · 2 parada por R8 ·
3 verificación con diferencias · 4 argumentos o configuración no válidos.

Uso:
  python3 -m worlds_nexus.run_pipeline --config config/pipeline.yaml --dataset sample
      [--anios 2020-2025] [--entrada DIR] [--full-refresh] [--fallo-forzado TAREA]
      [--reintentos N] [--pausa-ui S] [--solo TAREA]
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
import time
from datetime import datetime
from pathlib import Path

from worlds_nexus import io as wio
from worlds_nexus import ops

TAREAS = ["ingesta_bronze", "validar_silver", "construir_gold", "publicar_marts", "verificar"]


class FalloForzado(RuntimeError):
    """Fallo provocado con --fallo-forzado (solo en el primer intento de la tarea)."""


class VerificacionKO(RuntimeError):
    """La verificación encontró diferencias."""


def parsear_args(argv: list[str] | None = None) -> argparse.Namespace:
    ap = argparse.ArgumentParser(prog="worlds_nexus.run_pipeline",
                                 description="Pipeline Worlds Nexus (bronze → silver → gold)")
    ap.add_argument("--config", default="config/pipeline.yaml")
    ap.add_argument("--dataset", default="sample", choices=["sample", "real"])
    ap.add_argument("--anios", default=None, help="2020-2025 o 2020,2021")
    ap.add_argument("--entrada", default=None, help="carpeta extra de ficheros de entrada")
    ap.add_argument("--full-refresh", action="store_true")
    ap.add_argument("--fallo-forzado", default=None, choices=TAREAS)
    ap.add_argument("--reintentos", type=int, default=0)
    ap.add_argument("--pausa-ui", type=int, default=0, help="segundos antes de spark.stop()")
    ap.add_argument("--solo", default=None, choices=TAREAS)
    args = ap.parse_args(argv)
    if args.reintentos < 0:
        ap.error("--reintentos debe ser >= 0")
    args.lista_anios = wio.parsear_anios(args.anios)
    return args


def _logger(cfg: dict, id_ejecucion: str) -> logging.Logger:
    log = logging.getLogger(f"worlds_nexus.{id_ejecucion}")
    log.setLevel(logging.INFO)
    log.propagate = False
    fmt = logging.Formatter("%(asctime)s %(levelname)s %(message)s", "%Y-%m-%d %H:%M:%S")
    consola = logging.StreamHandler(sys.stdout)
    consola.setFormatter(fmt)
    log.addHandler(consola)
    carpeta = Path(cfg["rutas"]["logs"])
    try:
        carpeta.mkdir(parents=True, exist_ok=True)
        fichero = logging.FileHandler(carpeta / f"{id_ejecucion}.log", encoding="utf-8")
        fichero.setFormatter(fmt)
        log.addHandler(fichero)
    except OSError as e:  # p. ej. ejecución fuera del contenedor
        log.warning("No se puede escribir el log en %s: %s", carpeta, e)
    return log


def _tarea(nombre: str, spark, cfg: dict, args, id_ejec: str, log) -> dict:
    """Ejecuta una tarea y devuelve filas leídas/escritas y linaje."""
    from worlds_nexus import bronze, gold, silver

    ds = args.dataset
    bd = ops.nombres(cfg, ds)
    if nombre == "ingesta_bronze":
        ficheros = wio.descubrir_ficheros(cfg, ds, args.lista_anios)
        if args.entrada:
            # La carpeta de entrada sustituye a los ficheros del dataset con el mismo nombre
            # (fichero corregido) y no se filtra por años (puede traer años nuevos).
            extra = wio.descubrir_ficheros(cfg, ds, None, entrada=args.entrada)
            nombres_extra = {f.nombre for f in extra}
            ficheros = [f for f in ficheros if f.nombre not in nombres_extra] + extra
        res = bronze.ingerir(spark, cfg, ds, ficheros, id_ejec)
        log.info("ingesta_bronze: %d ficheros cargados, %d omitidos (ya cargados), %d filas",
                 len(res.cargados), len(res.omitidos), res.filas_escritas)
        linaje = [(str(f.ruta), f"{bd['bronze']}.{bronze.TABLAS[f.entidad]}", "append",
                   res.filas_por_fichero.get(f.nombre)) for f in res.cargados]
        return {"leidas": res.filas_escritas, "escritas": res.filas_escritas, "linaje": linaje}
    if nombre == "validar_silver":
        r = silver.construir_silver(spark, cfg, ds, id_ejec, args.lista_anios, args.full_refresh)
        leidas = sum(r["leidas"].values())
        escritas = sum(r[e]["insertadas"] + r[e]["actualizadas"]
                       for e in ("equipo_anio", "campeon_anio"))
        rechazos = {e: {k: v for k, v in d.items() if v} for e, d in r["cuarentena"].items()}
        log.info("validar_silver: %d leídas, válidas %s, insertadas/actualizadas %d, "
                 "rechazos por regla %s", leidas, r["validas"], escritas, rechazos)
        linaje = [(f"{bd['bronze']}.teams_raw", f"{bd['silver']}.equipo_anio", "merge",
                   r["validas"]["equipo_anio"]),
                  (f"{bd['bronze']}.champions_raw", f"{bd['silver']}.campeon_anio", "merge",
                   r["validas"]["campeon_anio"]),
                  (f"{bd['bronze']}.*_raw", f"{bd['silver']}.cuarentena", "merge",
                   sum(sum(d.values()) for d in r["cuarentena"].values()))]
        return {"leidas": leidas, "escritas": escritas, "linaje": linaje}
    if nombre == "construir_gold":
        r = gold.construir_gold(spark, cfg, ds)
        log.info("construir_gold: %s", r)
        linaje = [(f"{bd['silver']}.equipo_anio", f"{bd['gold']}.{t}",
                   "merge" if t.startswith("fact") else "overwrite", None)
                  for t in ("dim_anio", "dim_equipo", "fact_equipo_anio")]
        linaje += [(f"{bd['silver']}.campeon_anio", f"{bd['gold']}.{t}",
                    "merge" if t.startswith("fact") else "overwrite", None)
                   for t in ("dim_campeon", "fact_campeon_anio")]
        return {"leidas": None, "escritas": None, "linaje": linaje}
    if nombre == "publicar_marts":
        r = gold.publicar_marts(spark, cfg, ds)
        log.info("publicar_marts: %s", r)
        origen = {"mart_equipo_anio": "fact_equipo_anio", "mart_region_anio": "fact_equipo_anio",
                  "mart_campeon_anio": "fact_campeon_anio", "mart_rol_anio": "fact_campeon_anio"}
        linaje = [(f"{bd['gold']}.{origen[t]}", f"{bd['gold']}.{t}", "overwrite", n)
                  for t, n in r.items()]
        return {"leidas": None, "escritas": sum(r.values()), "linaje": linaje}
    if nombre == "verificar":
        resultados = ops.verificar(spark, cfg, ds)
        ok = ops.imprimir_verificacion(resultados, log.info)
        if not ok:
            raise VerificacionKO(f"{sum(not r[3] for r in resultados)} comprobaciones KO")
        return {"leidas": None, "escritas": None, "linaje": []}
    raise ValueError(nombre)


def ejecutar(args, spark=None) -> int:
    from worlds_nexus import bronze, calidad

    try:
        cfg = wio.cargar_config(args.config)
    except (OSError, ValueError) as e:
        print(f"ERROR configuración: {e}", file=sys.stderr)
        return 4
    id_ejec = ops.nuevo_id_ejecucion()
    log = _logger(cfg, id_ejec)
    propia = spark is None
    if propia:
        spark = ops.crear_sesion(cfg, f"pipeline_{args.dataset}_{id_ejec}")
    parametros = {k: v for k, v in vars(args).items() if k != "lista_anios"}
    estado, codigo, error = "ok", 0, None
    try:
        ops.asegurar_catalogo(spark, cfg, args.dataset)
        ops.registrar_inicio(spark, cfg, args.dataset, id_ejec, args.anios or "todos",
                             json.dumps(parametros, ensure_ascii=False))
        log.info("Inicio de la ejecución %s (dataset=%s, años=%s, parámetros=%s)", id_ejec,
                 args.dataset, args.anios or "todos", parametros)
        tareas = [args.solo] if args.solo else TAREAS
        for orden, nombre in enumerate(TAREAS, start=1):
            if nombre not in tareas:
                continue
            if estado != "ok":
                ops.registrar_tarea(spark, cfg, args.dataset, {
                    "id_ejecucion": id_ejec, "tarea": nombre, "orden": orden, "intento": 0,
                    "inicio": None, "fin": None, "duracion_s": None, "estado": "omitida"})
                log.info("Tarea %s omitida por el error anterior", nombre)
                continue
            for intento in range(1, args.reintentos + 2):
                inicio = datetime.now()
                t0 = time.monotonic()
                fila = {"id_ejecucion": id_ejec, "tarea": nombre, "orden": orden,
                        "intento": intento, "inicio": inicio}
                log.info("Tarea %s: intento %d", nombre, intento)
                try:
                    if args.fallo_forzado == nombre and intento == 1:
                        raise FalloForzado(f"fallo forzado en {nombre} (intento {intento})")
                    r = _tarea(nombre, spark, cfg, args, id_ejec, log)
                    fila.update(estado="ok", filas_leidas=r["leidas"],
                                filas_escritas=r["escritas"])
                    ops.registrar_linaje(spark, cfg, args.dataset, id_ejec, nombre, r["linaje"])
                except bronze.ParadaR8 as e:
                    fila.update(estado="fallida", mensaje_error=str(e))
                    estado, codigo, error = "parada", 2, str(e)
                    calidad.escribir_metricas(
                        spark, f"{ops.nombres(cfg, args.dataset)['silver']}.calidad_metricas",
                        [{"entidad": "fichero", "regla": "R8", "revisados": 0, "validos": 0,
                          "rechazados": 1, "resultado": "parada"}], id_ejec, "parada")
                    log.error("PARADA R8: %s", e)
                except Exception as e:  # noqa: BLE001 - se registra y se reintenta
                    fila.update(estado="fallida", mensaje_error=f"{type(e).__name__}: {e}")
                    log.error("Tarea %s: intento %d fallido: %s: %s", nombre, intento,
                              type(e).__name__, e)
                    if intento <= args.reintentos:
                        fila.update(fin=datetime.now(), duracion_s=time.monotonic() - t0)
                        ops.registrar_tarea(spark, cfg, args.dataset, fila)
                        continue
                    estado = "fallida"
                    codigo = 3 if isinstance(e, VerificacionKO) else 1
                    error = f"{nombre}: {type(e).__name__}: {e}"
                fila.update(fin=datetime.now(), duracion_s=time.monotonic() - t0)
                ops.registrar_tarea(spark, cfg, args.dataset, fila)
                log.info("Tarea %s: %s en %.1f s", nombre, fila["estado"], fila["duracion_s"])
                break
        ops.registrar_fin(spark, cfg, args.dataset, id_ejec, estado, codigo, error)
        log.info("Fin de la ejecución %s: estado=%s, código de salida=%d", id_ejec, estado, codigo)
    finally:
        if args.pausa_ui:
            log.info("Pausa de %d s para consultar la Spark UI", args.pausa_ui)
            time.sleep(args.pausa_ui)
        if propia:
            spark.stop()
        for h in list(log.handlers):
            h.close()
            log.removeHandler(h)
    return codigo


def main(argv: list[str] | None = None, spark=None) -> int:
    try:
        args = parsear_args(argv)
    except SystemExit as e:
        return 0 if e.code == 0 else 4
    except ValueError as e:
        print(f"ERROR argumentos: {e}", file=sys.stderr)
        return 4
    return ejecutar(args, spark)


if __name__ == "__main__":
    raise SystemExit(main())
