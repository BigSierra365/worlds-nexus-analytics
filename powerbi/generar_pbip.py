# ruff: noqa: E501  (cadenas largas de DAX, M y URL de esquemas)
"""Genera el proyecto Power BI (PBIP) del informe Worlds Nexus.

Escribe, a partir de los CSV de ``powerbi/datos`` y de ``consultas_powerquery.m``:

* ``worlds_nexus.SemanticModel``: modelo semántico en TMDL (10 tablas, relaciones y medidas).
* ``worlds_nexus.Report``: informe en formato PBIR (6 páginas, tema oscuro propio).
* ``worlds_nexus.pbip``: el fichero que se abre con Power BI Desktop.

El informe no lleva datos dentro: al abrir el ``.pbip`` hay que pulsar «Actualizar».
Para obtener ``worlds_nexus.pbix``: Archivo > Guardar como > Archivo de Power BI (.pbix).

Uso (desde la raíz del repositorio)::

    python powerbi/generar_pbip.py [--ruta-datos C:\\ruta\\powerbi\\datos\\]
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import uuid
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
# Valor de RutaDatos en el repositorio: genérico, para no publicar rutas personales.
MARCADOR_RUTA = "C:\\ruta\\al\\repositorio\\powerbi\\datos\\"
NOMBRE = "worlds_nexus"
NS = uuid.UUID("6f1f3c52-7a0e-4f55-9a52-3a7d1c2b9e10")

# Paleta: la misma que el dashboard de Streamlit (dashboard/app.py y .streamlit/config.toml).
FONDO = "#0A1428"
FONDO_2 = "#0F1F3A"
FONDO_3 = "#13254A"
BORDE = "#3A4560"
DORADO = "#C8AA6E"
TEXTO = "#F0E6D2"
TEXTO_SUAVE = "#B9B2A3"
SERIES = ["#BA9649", "#00B5A6", "#3C8DFF", "#E84057", "#A185F3"]
CIAN = SERIES[1]

# ---------------------------------------------------------------------------
# Utilidades
# ---------------------------------------------------------------------------


def guid(texto: str) -> str:
    """Identificador estable (mismo texto, mismo GUID) para que el diff sea limpio."""
    return str(uuid.uuid5(NS, texto))


def escribir(ruta: Path, contenido: str | dict) -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(contenido, dict):
        contenido = json.dumps(contenido, ensure_ascii=False, indent=2) + "\n"
    ruta.write_text(contenido, encoding="utf-8", newline="\n")


def lit(valor) -> dict:
    """Literal PBIR: cadenas entre comillas simples, números con sufijo D, booleanos tal cual."""
    if isinstance(valor, bool):
        v = "true" if valor else "false"
    elif isinstance(valor, int | float):
        v = f"{valor}D"
    else:
        v = "'" + str(valor).replace("'", "''") + "'"
    return {"expr": {"Literal": {"Value": v}}}


def color(hexa: str) -> dict:
    return {"solid": {"color": lit(hexa)}}


def props(**kw) -> list:
    return [{"properties": kw}]


# ---------------------------------------------------------------------------
# Modelo semántico (TMDL)
# ---------------------------------------------------------------------------

TIPOS_M = {"Int64.Type": "int64", "type number": "double", "type text": "string"}
PORCENTAJES = {
    "winrate",
    "wilson_inf",
    "wilson_sup",
    "concentracion_top3",
    "winrate_campeon_mas_jugado",
    "dif_oro_gastado_pct",
}


def leer_consultas() -> dict[str, list[tuple[str, str]]]:
    """Columnas y tipos de cada tabla, leídos de consultas_powerquery.m (fuente única)."""
    texto = (RAIZ / "consultas_powerquery.m").read_text(encoding="utf-8")
    tablas: dict[str, list[tuple[str, str]]] = {}
    bloques = re.split(r"// ===== Consulta: ", texto)[1:]
    for bloque in bloques:
        nombre = bloque.split()[0]
        if nombre == "fnCargarCsv":
            continue
        cols = re.findall(r'\{"([a-z0-9_]+)", (Int64\.Type|type number|type text)\}', bloque)
        tablas[nombre] = cols
    return tablas


def formato_columna(col: str, tipo: str) -> str | None:
    if tipo == "string":
        return None
    if col == "anio" or col.startswith(("sk_", "primer_anio", "ultimo_anio")) or col == "orden":
        return "0"
    if col.startswith("pct_") or col in PORCENTAJES:
        return "0.0%"
    if tipo == "int64":
        return "#,0"
    return "#,0.00"


def particion_m(tabla: str, cols: list[tuple[str, str]], quitar_hash: bool) -> list[str]:
    tipos = ", ".join(f'{{"{c}", {t}}}' for c, t in cols)
    lineas = [
        "let",
        f'    Origen = Csv.Document(File.Contents(RutaDatos & "{tabla}.csv"), '
        '[Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),',
        "    Cabeceras = Table.PromoteHeaders(Origen, [PromoteAllScalars = true]),",
        # Cultura en-US: los CSV usan punto decimal.
        f'    Tipado = Table.TransformColumnTypes(Cabeceras, {{{tipos}}}, "en-US")'
        + ("," if quitar_hash else ""),
    ]
    if quitar_hash:
        lineas.append('    SinTecnicas = Table.RemoveColumns(Tipado, {"_hash_registro"})')
    lineas += ["in", "    " + ("SinTecnicas" if quitar_hash else "Tipado")]
    return lineas


# Medidas: (tabla, nombre, DAX, formato, carpeta, descripción)
Z = "1.96"


def wilson(n: str, p: str, signo: str) -> str:
    return (
        f"VAR n = {n}\nVAR p = {p}\nVAR z = {Z}\nRETURN\n    IF (\n        n > 0,\n"
        f"        ( p + z * z / ( 2 * n ) {signo} z * SQRT ( p * ( 1 - p ) / n + z * z / ( 4 * n * n ) ) )\n"
        "            / ( 1 + z * z / n )\n    )"
    )


MEDIDAS = [
    (
        "_Medidas",
        "Total partidas",
        "SUM ( fact_equipo_anio[partidas] )",
        "#,0",
        "Equipos",
        "Partidas jugadas por los equipos del filtro.",
    ),
    (
        "_Medidas",
        "Total victorias",
        "SUM ( fact_equipo_anio[victorias] )",
        "#,0",
        "Equipos",
        "Victorias de los equipos del filtro.",
    ),
    (
        "_Medidas",
        "Winrate (%)",
        "DIVIDE ( [Total victorias], [Total partidas] )",
        "0.0%",
        "Equipos",
        "Victorias / partidas, recalculado con los filtros activos.",
    ),
    (
        "_Medidas",
        "IC Wilson inf.",
        wilson("[Total partidas]", "[Winrate (%)]", "-"),
        "0.0%",
        "Equipos",
        "Límite inferior del intervalo de Wilson al 95 % (z = 1,96).",
    ),
    (
        "_Medidas",
        "IC Wilson sup.",
        wilson("[Total partidas]", "[Winrate (%)]", "+"),
        "0.0%",
        "Equipos",
        "Límite superior del intervalo de Wilson al 95 % (z = 1,96).",
    ),
    (
        "_Medidas",
        "Equipos participantes",
        "DISTINCTCOUNT ( fact_equipo_anio[sk_equipo] )",
        "#,0",
        "Equipos",
        "Equipos distintos en el filtro.",
    ),
    (
        "_Medidas",
        "Kills por partida",
        "DIVIDE ( SUM ( fact_equipo_anio[kills] ), [Total partidas] )",
        "#,0.0",
        "Equipos",
        "Kills totales / partidas.",
    ),
    (
        "_Medidas",
        "Oro a los 15 (media)",
        "DIVIDE ( SUMX ( fact_equipo_anio, fact_equipo_anio[dif_oro_15] * fact_equipo_anio[partidas] ), [Total partidas] )",
        "+#,0;-#,0;0",
        "Equipos",
        "Diferencia media de oro al minuto 15, ponderada por partidas.",
    ),
    (
        "_Medidas",
        "Duración media (min)",
        "DIVIDE ( SUMX ( fact_equipo_anio, fact_equipo_anio[duracion_media_min] * fact_equipo_anio[partidas] ), [Total partidas] )",
        "#,0.0",
        "Equipos",
        "Duración media de las partidas, ponderada por partidas.",
    ),
    (
        "_Medidas",
        "Partidas de campeón",
        "SUM ( fact_campeon_anio[partidas] )",
        "#,0",
        "Campeones",
        "Partidas en las que se eligió el campeón (suma de todos sus roles).",
    ),
    (
        "_Medidas",
        "Victorias estimadas de campeón",
        "SUM ( fact_campeon_anio[victorias_estimadas] )",
        "#,0",
        "Campeones",
        "Victorias estimadas a partir del porcentaje de victorias (LIM-01).",
    ),
    (
        "_Medidas",
        "Winrate campeón (%)",
        "DIVIDE ( [Victorias estimadas de campeón], [Partidas de campeón] )",
        "0.0%",
        "Campeones",
        "Winrate aproximado del campeón.",
    ),
    (
        "_Medidas",
        "IC Wilson inf. campeón",
        wilson("[Partidas de campeón]", "[Winrate campeón (%)]", "-"),
        "0.0%",
        "Campeones",
        "Intervalo aproximado: las victorias son estimadas.",
    ),
    (
        "_Medidas",
        "IC Wilson sup. campeón",
        wilson("[Partidas de campeón]", "[Winrate campeón (%)]", "+"),
        "0.0%",
        "Campeones",
        "Intervalo aproximado: las victorias son estimadas.",
    ),
    (
        "_Medidas",
        "Campeones distintos",
        "DISTINCTCOUNT ( fact_campeon_anio[sk_campeon] )",
        "#,0",
        "Campeones",
        "Incluye los campeones que solo fueron baneados (rol «ninguna»).",
    ),
    # La presencia se repite en cada rol (grano anio, campeon, rol): máximo, no suma.
    (
        "_Medidas",
        "Presencia (%)",
        "MAX ( fact_campeon_anio[pct_presencia] )",
        "0.0%",
        "Campeones",
        "Porcentaje de partidas en que el campeón fue elegido o baneado.",
    ),
    (
        "_Medidas",
        "Ban rate (%)",
        "MAX ( fact_campeon_anio[pct_ban] )",
        "0.0%",
        "Campeones",
        "Porcentaje de partidas en que el campeón fue baneado.",
    ),
    (
        "_Medidas",
        "Partidas Main Event",
        "SUM ( dim_anio[num_partidas] )",
        "#,0",
        "Resumen",
        "Partidas del Main Event (suma de dim_anio).",
    ),
    (
        "_Medidas",
        "Ediciones",
        "DISTINCTCOUNT ( dim_anio[anio] )",
        "0",
        "Resumen",
        "Ediciones de Worlds.",
    ),
    (
        "_Medidas",
        "Campeones por edición",
        "SUM ( dim_anio[num_campeones_distintos] )",
        "#,0",
        "Resumen",
        "Campeones distintos (elegidos o baneados) en cada edición.",
    ),
    (
        "_Medidas",
        "Concentración top 3 (%)",
        "AVERAGE ( mart_rol_anio[concentracion_top3] )",
        "0.0%",
        "Roles",
        "Parte de las partidas del rol que jugaron sus 3 campeones más usados.",
    ),
    (
        "_Medidas",
        "KDA ponderado",
        "AVERAGE ( mart_rol_anio[kda_ponderado] )",
        "#,0.00",
        "Roles",
        "KDA del rol ponderado por partidas.",
    ),
]

RELACIONES = [
    *[
        (t, "anio", "dim_anio", "anio")
        for t in (
            "fact_equipo_anio",
            "fact_campeon_anio",
            "mart_equipo_anio",
            "mart_campeon_anio",
            "mart_rol_anio",
            "mart_region_anio",
        )
    ],
    ("fact_equipo_anio", "sk_equipo", "dim_equipo", "sk_equipo"),
    ("fact_campeon_anio", "sk_campeon", "dim_campeon", "sk_campeon"),
    *[
        (t, "rol", "dim_rol", "rol")
        for t in ("fact_campeon_anio", "mart_rol_anio", "mart_campeon_anio")
    ],
]


def nombre_tmdl(nombre: str) -> str:
    return (
        nombre
        if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", nombre)
        else "'" + nombre.replace("'", "''") + "'"
    )


# Todas las medidas viven en una tabla propia sin columnas de datos: así ninguna medida puede
# coincidir con el nombre de una columna de su tabla (Power BI no distingue mayúsculas).
TABLA_MEDIDAS = "_Medidas"


def escribir_dax() -> None:
    """medidas.dax para la construcción manual: mismas medidas, nombres y fórmulas que el modelo."""
    out = [
        "// Medidas DAX del informe Worlds Nexus. Lo genera powerbi/generar_pbip.py: no lo edites a mano.",
        f"// Todas se crean en la tabla {TABLA_MEDIDAS} (Inicio > Especificar datos > tabla de una columna",
        f"// llamada {TABLA_MEDIDAS}); así ninguna medida coincide con el nombre de una columna.",
        "// Modelado > Nueva medida, una por bloque; aplica el formato indicado en Herramientas de medición.",
        "// Los winrates se recalculan como victorias / partidas con los filtros activos. El intervalo de",
        "// Wilson usa z = 1,96 (95 %), el mismo valor que calidad.wilson_z en config/pipeline.yaml.",
        "// Presencia y ban se repiten en cada rol (grano anio, campeon, rol): se toma el máximo, no la suma.",
    ]
    carpeta = None
    for _, nombre, dax, fmt, carp, desc in MEDIDAS:
        if carp != carpeta:
            out += ["", f"// ===== Tabla: {TABLA_MEDIDAS} · carpeta {carp} ====="]
            carpeta = carp
        out += ["", f"// {desc} Formato: {fmt}"]
        out.append(f"{nombre} =\n{dax}" if "\n" in dax else f"{nombre} = {dax}")
    escribir(RAIZ / "medidas.dax", "\n".join(out) + "\n")


def tabla_tmdl(tabla: str, cols: list[tuple[str, str]]) -> str:
    quitar_hash = tabla.startswith("fact_")
    cols_modelo = [(c, t) for c, t in cols if c != "_hash_registro"]
    out = [f"table {tabla}", f"\tlineageTag: {guid('t:' + tabla)}", ""]
    for _, nombre, dax, fmt, carpeta, desc in [m for m in MEDIDAS if m[0] == tabla]:
        lineas = dax.split("\n")
        out.append(f"\t/// {desc}")
        if len(lineas) == 1:
            out.append(f"\tmeasure {nombre_tmdl(nombre)} = {dax}")
        else:
            out.append(f"\tmeasure {nombre_tmdl(nombre)} =")
            out += ["\t\t\t" + linea for linea in lineas]
        out += [
            f"\t\tformatString: {fmt}",
            f"\t\tdisplayFolder: {carpeta}",
            f"\t\tlineageTag: {guid('m:' + nombre)}",
            "",
        ]
    for col, tipo_m in cols_modelo:
        tipo = TIPOS_M[tipo_m]
        out.append(f"\tcolumn {col}")
        out.append(f"\t\tdataType: {tipo}")
        fmt = formato_columna(col, tipo)
        if fmt:
            out.append(f"\t\tformatString: {fmt}")
        if (
            col.startswith("sk_")
            or (tabla == "dim_rol" and col == "orden")
            or tabla == TABLA_MEDIDAS
        ):
            out.append("\t\tisHidden")
        out.append(f"\t\tlineageTag: {guid('c:' + tabla + '.' + col)}")
        out.append("\t\tsummarizeBy: none")
        out.append(f"\t\tsourceColumn: {col}")
        if tabla == "dim_rol" and col == "nombre_rol":
            out.append("\t\tsortByColumn: orden")
        out += ["", "\t\tannotation SummarizationSetBy = User", ""]
    out += [f"\tpartition {tabla} = m", "\t\tmode: import", "\t\tsource ="]
    if tabla == TABLA_MEDIDAS:
        # Tabla vacía con una columna oculta: solo aloja las medidas.
        fuente = ["#table(type table [auxiliar = Int64.Type], {})"]
    else:
        fuente = particion_m(tabla, cols, quitar_hash)
    out += ["\t\t\t\t" + linea for linea in fuente]
    out += ["", "\tannotation PBI_ResultType = Table", ""]
    return "\n".join(out)


def generar_modelo(ruta_datos: str) -> None:
    base = RAIZ / f"{NOMBRE}.SemanticModel"
    # Se conserva .pbi/ (caché de datos y ajustes locales de Power BI Desktop).
    if (base / "definition").exists():
        shutil.rmtree(base / "definition")
    tablas = {TABLA_MEDIDAS: [("auxiliar", "Int64.Type")], **leer_consultas()}
    orden = list(tablas)
    escribir(
        base / ".platform",
        {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json",
            "metadata": {"type": "SemanticModel", "displayName": NOMBRE},
            "config": {"version": "2.0", "logicalId": guid("semanticmodel")},
        },
    )
    escribir(
        base / "definition.pbism",
        {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/semanticModel/definitionProperties/1.0.0/schema.json",
            "version": "4.2",
            "settings": {},
        },
    )
    d = base / "definition"
    escribir(d / "database.tmdl", "database\n\tcompatibilityLevel: 1600\n\n")
    modelo = [
        "model Model",
        "\tculture: es-ES",
        "\tdefaultPowerBIDataSourceVersion: powerBI_V3",
        "\tsourceQueryCulture: es-ES",
        "\tdataAccessOptions",
        "\t\tlegacyRedirects",
        "\t\treturnErrorValuesAsNull",
        "",
        "annotation __PBI_TimeIntelligenceEnabled = 0",
        "",
        "annotation PBI_QueryOrder = " + json.dumps(["RutaDatos", *orden]),
        "",
    ]
    modelo += [f"ref table {t}" for t in orden]
    escribir(d / "model.tmdl", "\n".join(modelo) + "\n\n")
    escribir(
        d / "expressions.tmdl",
        f"/// Carpeta con los CSV exportados (powerbi\\datos\\), terminada en barra invertida.\n"
        f'expression RutaDatos = "{ruta_datos}" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]\n'
        f"\tlineageTag: {guid('p:RutaDatos')}\n\n"
        "\tannotation PBI_ResultType = Text\n\n",
    )
    rel = []
    for desde, cdesde, hacia, chacia in RELACIONES:
        rel += [
            f"relationship {guid(f'r:{desde}.{cdesde}->{hacia}')}",
            f"\tfromColumn: {desde}.{cdesde}",
            f"\ttoColumn: {hacia}.{chacia}",
            "",
        ]
    escribir(d / "relationships.tmdl", "\n".join(rel) + "\n")
    for t, cols in tablas.items():
        escribir(d / "tables" / f"{t}.tmdl", tabla_tmdl(t, cols))


# ---------------------------------------------------------------------------
# Tema
# ---------------------------------------------------------------------------


def tema() -> dict:
    sol = lambda h: {"solid": {"color": h}}  # noqa: E731
    return {
        "name": "Worlds Nexus (oscuro)",
        "dataColors": SERIES + ["#5FA8A0", "#D9C49A", "#7C8BA8"],
        "foreground": TEXTO,
        "foregroundNeutralSecondary": TEXTO_SUAVE,
        "foregroundNeutralTertiary": "#8A8578",
        "background": FONDO_2,
        "backgroundLight": FONDO_3,
        "backgroundNeutral": BORDE,
        "tableAccent": DORADO,
        "good": "#00B5A6",
        "neutral": "#3A4560",
        "bad": "#E84057",
        "maximum": "#0B6E87",
        "center": "#2A3550",
        "minimum": "#7A2437",
        "hyperlink": "#0AC8B9",
        "visitedHyperlink": "#0AC8B9",
        "textClasses": {
            "callout": {"fontSize": 26, "fontFace": "Segoe UI Semibold", "color": DORADO},
            "title": {"fontSize": 12, "fontFace": "Segoe UI Semibold", "color": DORADO},
            "header": {"fontSize": 11, "fontFace": "Segoe UI Semibold", "color": TEXTO},
            "label": {"fontSize": 10, "fontFace": "Segoe UI", "color": TEXTO_SUAVE},
        },
        "visualStyles": {
            "*": {
                "*": {
                    "background": [{"show": True, "color": sol(FONDO_2), "transparency": 0}],
                    "border": [{"show": True, "color": sol(BORDE), "radius": 10}],
                    "dropShadow": [{"show": False}],
                    "padding": [{"top": 10, "bottom": 10, "left": 12, "right": 12}],
                    "title": [
                        {
                            "show": True,
                            "fontColor": sol(DORADO),
                            "fontSize": 12,
                            "fontFamily": "Segoe UI Semibold",
                            "alignment": "left",
                            "titleWrap": True,
                        }
                    ],
                    "subTitle": [
                        {"fontColor": sol(TEXTO_SUAVE), "fontSize": 9, "fontFamily": "Segoe UI"}
                    ],
                    "categoryAxis": [
                        {
                            "labelColor": sol(TEXTO_SUAVE),
                            "titleColor": sol(TEXTO_SUAVE),
                            "gridlineShow": False,
                            "showAxisTitle": False,
                            "fontSize": 9,
                        }
                    ],
                    "valueAxis": [
                        {
                            "labelColor": sol(TEXTO_SUAVE),
                            "titleColor": sol(TEXTO_SUAVE),
                            "gridlineColor": sol("#243150"),
                            "gridlineStyle": "dotted",
                            "showAxisTitle": False,
                            "fontSize": 9,
                        }
                    ],
                    "legend": [{"labelColor": sol(TEXTO), "fontSize": 9, "position": "Top"}],
                    "labels": [{"color": sol(TEXTO), "fontSize": 9}],
                    "outspacePane": [
                        {
                            "backgroundColor": sol(FONDO_2),
                            "foregroundColor": sol(TEXTO),
                            "borderColor": sol(BORDE),
                            "transparency": 0,
                        }
                    ],
                    "filterCard": [
                        {
                            "$id": "Applied",
                            "backgroundColor": sol(FONDO_3),
                            "foregroundColor": sol(TEXTO),
                            "transparency": 0,
                        },
                        {
                            "$id": "Available",
                            "backgroundColor": sol(FONDO_2),
                            "foregroundColor": sol(TEXTO),
                            "transparency": 0,
                        },
                    ],
                    "visualTooltip": [
                        {
                            "titleFontColor": sol(DORADO),
                            "valueFontColor": sol(TEXTO),
                            "background": sol(FONDO),
                        }
                    ],
                }
            },
            "page": {
                "*": {
                    "background": [{"color": sol(FONDO), "transparency": 0}],
                    "outspace": [{"color": sol("#060D1A"), "transparency": 0}],
                }
            },
            "card": {
                "*": {
                    "labels": [
                        {"color": sol(DORADO), "fontSize": 26, "fontFamily": "Segoe UI Semibold"}
                    ],
                    "categoryLabels": [{"color": sol(TEXTO_SUAVE), "fontSize": 10, "show": True}],
                    "title": [{"show": False}],
                }
            },
            "slicer": {
                "*": {
                    "items": [
                        {"fontColor": sol(TEXTO), "background": sol(FONDO_2), "textSize": 10}
                    ],
                    "header": [{"fontColor": sol(DORADO), "textSize": 10, "show": True}],
                    "title": [{"show": False}],
                }
            },
            "tableEx": {
                "*": {
                    "columnHeaders": [
                        {"fontColor": sol(DORADO), "backColor": sol(FONDO), "fontSize": 9}
                    ],
                    "values": [
                        {
                            "fontColorPrimary": sol(TEXTO),
                            "backColorPrimary": sol(FONDO_2),
                            "fontColorSecondary": sol(TEXTO),
                            "backColorSecondary": sol(FONDO_3),
                            "fontSize": 9,
                        }
                    ],
                    "total": [{"totals": False}],
                    "grid": [
                        {
                            "gridHorizontal": True,
                            "gridHorizontalColor": sol("#243150"),
                            "gridVertical": False,
                            "outlineColor": sol(BORDE),
                            "rowPadding": 4,
                        }
                    ],
                }
            },
            "pivotTable": {
                "*": {
                    "columnHeaders": [
                        {"fontColor": sol(DORADO), "backColor": sol(FONDO), "fontSize": 10}
                    ],
                    "rowHeaders": [
                        {"fontColor": sol(TEXTO), "backColor": sol(FONDO), "fontSize": 10}
                    ],
                    "values": [
                        {
                            "fontColorPrimary": sol(TEXTO),
                            "backColorPrimary": sol(FONDO_2),
                            "fontColorSecondary": sol(TEXTO),
                            "backColorSecondary": sol(FONDO_2),
                            "fontSize": 10,
                        }
                    ],
                    "grid": [
                        {
                            "gridHorizontal": True,
                            "gridHorizontalColor": sol(FONDO),
                            "gridVertical": True,
                            "gridVerticalColor": sol(FONDO),
                            "rowPadding": 6,
                        }
                    ],
                    "subTotals": [{"rowSubtotals": False, "columnSubtotals": False}],
                }
            },
            "pageNavigator": {
                "*": {
                    "fill": [
                        {"show": True, "fillColor": sol(FONDO_2), "transparency": 0},
                        {"$id": "selected", "fillColor": sol(DORADO)},
                        {"$id": "hover", "fillColor": sol(FONDO_3)},
                    ],
                    "text": [
                        {
                            "show": True,
                            "fontColor": sol(TEXTO),
                            "fontSize": 10,
                            "fontFamily": "Segoe UI Semibold",
                        },
                        {"$id": "selected", "fontColor": sol(FONDO)},
                    ],
                    "outline": [{"show": True, "lineColor": sol(BORDE)}],
                    "background": [{"show": False}],
                    "border": [{"show": False}],
                    "title": [{"show": False}],
                }
            },
            "textbox": {
                "*": {
                    "background": [{"show": False}],
                    "border": [{"show": False}],
                }
            },
        },
    }


# ---------------------------------------------------------------------------
# Informe (PBIR)
# ---------------------------------------------------------------------------

V_SCHEMA = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.4.0/schema.json"
ANCHO, ALTO = 1280, 720
# Rejilla: margen 16, separación 10. Cabecera hasta y=80, fila de filtros/KPI y=84..172,
# contenido y=182..686 y pie y=690..718.
MX, GAP = 16, 10
UTIL = ANCHO - 2 * MX
Y_FILA, H_FILA = 84, 88
Y_CONT, Y_FIN = 182, 686
H_CONT = Y_FIN - Y_CONT
MITAD = (UTIL - GAP) // 2
X_DER = MX + MITAD + GAP


def fila(n: int) -> list[tuple[int, int]]:
    """Reparte el ancho útil en n huecos iguales (x, ancho) sin dejar píxeles sueltos."""
    libre = UTIL - GAP * (n - 1)
    res, x = [], MX
    for i in range(n):
        w = libre // n + (1 if i < libre % n else 0)
        res.append((x, w))
        x += w + GAP
    return res


def col(entidad: str, prop: str) -> dict:
    return {"Column": {"Expression": {"SourceRef": {"Entity": entidad}}, "Property": prop}}


def med(entidad: str, prop: str) -> dict:
    return {"Measure": {"Expression": {"SourceRef": {"Entity": entidad}}, "Property": prop}}


def proy(campo: dict, nombre: str | None = None, activo: bool | None = None) -> dict:
    clave = "Column" if "Column" in campo else "Measure"
    ent = campo[clave]["Expression"]["SourceRef"]["Entity"]
    prop = campo[clave]["Property"]
    p = {"field": campo, "queryRef": f"{ent}.{prop}", "nativeQueryRef": prop}
    if nombre:
        p["displayName"] = nombre
    if activo is not None:
        p["active"] = activo
    return p


def ref(campo: dict) -> str:
    clave = "Column" if "Column" in campo else "Measure"
    return f"{campo[clave]['Expression']['SourceRef']['Entity']}.{campo[clave]['Property']}"


class Pagina:
    def __init__(self, nombre: str, titulo: str, subtitulo: str):
        self.nombre, self.titulo, self.subtitulo = nombre, titulo, subtitulo
        self.visuales: list[dict] = []
        self.filtros: list[dict] = []
        self.interacciones: list[dict] = []
        self.z = 1000

    def add(self, nombre: str, x, y, w, h, visual: dict, filtros: list | None = None) -> None:
        self.z += 100
        v = {
            "$schema": V_SCHEMA,
            "name": nombre,
            "position": {
                "x": x,
                "y": y,
                "z": self.z,
                "height": h,
                "width": w,
                "tabOrder": len(self.visuales) * 100,
            },
            "visual": visual,
        }
        if filtros:
            v["filterConfig"] = {"filters": filtros}
        self.visuales.append(v)


def contenedor(titulo: str | None, subtitulo: str | None = None, alt: str | None = None) -> dict:
    vco: dict = {}
    if titulo is None:
        vco["title"] = props(show=lit(False))
    else:
        vco["title"] = props(show=lit(True), text=lit(titulo))
    if subtitulo:
        vco["subTitle"] = props(show=lit(True), text=lit(subtitulo))
    if alt or titulo:
        vco["general"] = props(altText=lit(alt or titulo))
    return vco


def texto(parrafos: list[list[tuple[str, dict]]]) -> dict:
    ps = []
    for runs in parrafos:
        ps.append({"textRuns": [{"value": t, "textStyle": estilo} for t, estilo in runs]})
    return {
        "visualType": "textbox",
        "objects": {"general": [{"properties": {"paragraphs": ps}}]},
        "visualContainerObjects": {
            "background": props(show=lit(False)),
            "border": props(show=lit(False)),
            "title": props(show=lit(False)),
        },
        "drillFilterOtherVisuals": True,
    }


def st(tam: int, colr: str = TEXTO, negrita: bool = False, familia: str = "Segoe UI") -> dict:
    e = {"fontFamily": familia, "fontSize": f"{tam}pt", "color": colr}
    if negrita:
        e["fontWeight"] = "bold"
    return e


def tarjeta(medida: dict, etiqueta: str) -> dict:
    return {
        "visualType": "card",
        "query": {"queryState": {"Values": {"projections": [proy(medida, etiqueta)]}}},
        "visualContainerObjects": contenedor(None, alt=etiqueta),
        "drillFilterOtherVisuals": True,
    }


def segmentador(campo: dict, etiqueta: str, grupo: str, defecto: int | None = None) -> dict:
    objetos: dict = {"data": props(mode=lit("Dropdown"))}
    if defecto is not None:
        ent = campo["Column"]["Expression"]["SourceRef"]["Entity"]
        objetos["general"] = [
            {
                "properties": {
                    "filter": {
                        "filter": {
                            "Version": 2,
                            "From": [{"Name": "s", "Entity": ent, "Type": 0}],
                            "Where": [
                                {
                                    "Condition": {
                                        "In": {
                                            "Expressions": [
                                                {
                                                    "Column": {
                                                        "Expression": {
                                                            "SourceRef": {"Source": "s"}
                                                        },
                                                        "Property": campo["Column"]["Property"],
                                                    }
                                                }
                                            ],
                                            "Values": [[{"Literal": {"Value": f"{defecto}L"}}]],
                                        }
                                    }
                                }
                            ],
                        }
                    }
                }
            }
        ]
    return {
        "visualType": "slicer",
        "query": {"queryState": {"Values": {"projections": [proy(campo, etiqueta, True)]}}},
        "objects": objetos,
        "syncGroup": {"groupName": grupo, "fieldChanges": True, "filterChanges": True},
        "visualContainerObjects": contenedor(None, alt=f"Segmentador de {etiqueta.lower()}"),
        "drillFilterOtherVisuals": True,
    }


def barras(
    tipo: str,
    categoria: dict,
    cat_nombre: str,
    valor: dict,
    val_nombre: str,
    titulo: str,
    subtitulo: str | None = None,
    tooltips: list | None = None,
    orden: dict | None = None,
    ascendente: bool = False,
    color_barra: str | None = None,
    eje_0_1: bool = False,
) -> dict:
    qs = {
        "Category": {"projections": [proy(categoria, cat_nombre, True)]},
        "Y": {"projections": [proy(valor, val_nombre)]},
    }
    if tooltips:
        qs["Tooltips"] = {"projections": [proy(c, n) for c, n in tooltips]}
    objetos: dict = {"labels": props(show=lit(True), color=color(TEXTO), fontSize=lit(9))}
    if color_barra:
        objetos["dataPoint"] = props(fill=color(color_barra))
    if eje_0_1:
        objetos["valueAxis"] = props(start=lit(0), end=lit(1))
    return {
        "visualType": tipo,
        "query": {
            "queryState": qs,
            "sortDefinition": {
                "sort": [
                    {
                        "field": orden or valor,
                        "direction": "Ascending" if ascendente else "Descending",
                    }
                ]
            },
        },
        "objects": objetos,
        "visualContainerObjects": contenedor(titulo, subtitulo),
        "drillFilterOtherVisuals": True,
    }


def lineas(
    categoria: dict,
    valor: dict,
    val_nombre: str,
    serie: dict | None,
    titulo: str,
    subtitulo: str | None = None,
    color_linea: str | None = None,
) -> dict:
    qs = {
        "Category": {"projections": [proy(categoria, "Año", True)]},
        "Y": {"projections": [proy(valor, val_nombre)]},
    }
    if serie:
        qs["Series"] = {"projections": [proy(serie, "Rol")]}
    objetos: dict = {
        "categoryAxis": props(axisType=lit("Categorical")),
        "lineStyles": props(strokeWidth=lit(3), showMarker=lit(True), markerSize=lit(6)),
    }
    if color_linea:
        objetos["dataPoint"] = props(fill=color(color_linea))
    if not serie:
        objetos["labels"] = props(show=lit(True), color=color(TEXTO))
    return {
        "visualType": "lineChart",
        "query": {
            "queryState": qs,
            "sortDefinition": {"sort": [{"field": categoria, "direction": "Ascending"}]},
        },
        "objects": objetos,
        "visualContainerObjects": contenedor(titulo, subtitulo),
        "drillFilterOtherVisuals": True,
    }


def tabla(
    campos: list[tuple[dict, str]],
    titulo: str,
    orden: list[tuple[dict, str]],
    subtitulo: str | None = None,
    barras_en: dict | None = None,
) -> dict:
    objetos: dict = {}
    if barras_en is not None:
        objetos["columnFormatting"] = [
            {
                "properties": {
                    "dataBars": {
                        "positiveColor": color("#2C4E7A"),
                        "negativeColor": color(SERIES[3]),
                        "axisColor": color(BORDE),
                        "reverseDirection": lit(False),
                        "hideText": lit(False),
                    }
                },
                "selector": {"metadata": ref(barras_en)},
            }
        ]
    v = {
        "visualType": "tableEx",
        "query": {
            "queryState": {"Values": {"projections": [proy(c, n) for c, n in campos]}},
            "sortDefinition": {"sort": [{"field": c, "direction": d} for c, d in orden]},
        },
        "visualContainerObjects": contenedor(titulo, subtitulo),
        "drillFilterOtherVisuals": True,
    }
    if objetos:
        v["objects"] = objetos
    return v


def filtro_topn(nombre: str, entidad: str, columna: str, medida: dict, n: int) -> dict:
    ent_m = medida["Measure"]["Expression"]["SourceRef"]["Entity"]
    alias = {entidad: "d"}
    if ent_m != entidad:
        alias[ent_m] = "m"
    return {
        "name": nombre,
        "field": col(entidad, columna),
        "type": "TopN",
        "filter": {
            "Version": 2,
            "From": [
                {
                    "Name": "subquery",
                    "Expression": {
                        "Subquery": {
                            "Query": {
                                "Version": 2,
                                "From": [
                                    {"Name": a, "Entity": e, "Type": 0} for e, a in alias.items()
                                ],
                                "Select": [
                                    {
                                        "Column": {
                                            "Expression": {"SourceRef": {"Source": "d"}},
                                            "Property": columna,
                                        },
                                        "Name": "field",
                                    }
                                ],
                                "OrderBy": [
                                    {
                                        "Direction": 2,
                                        "Expression": {
                                            "Measure": {
                                                "Expression": {
                                                    "SourceRef": {"Source": alias[ent_m]}
                                                },
                                                "Property": medida["Measure"]["Property"],
                                            }
                                        },
                                    }
                                ],
                                "Top": n,
                            }
                        }
                    },
                    "Type": 2,
                },
                {"Name": "d", "Entity": entidad, "Type": 0},
            ],
            "Where": [
                {
                    "Condition": {
                        "In": {
                            "Expressions": [
                                {
                                    "Column": {
                                        "Expression": {"SourceRef": {"Source": "d"}},
                                        "Property": columna,
                                    }
                                }
                            ],
                            "Table": {"SourceRef": {"Source": "subquery"}},
                        }
                    }
                }
            ],
        },
        "howCreated": "User",
    }


def cabecera(p: Pagina, paginas_nav: bool = True) -> None:
    p.add(
        "cabecera",
        MX,
        4,
        650,
        76,
        texto(
            [
                [("WORLDS NEXUS  ·  WORLDS DE LEAGUE OF LEGENDS 2020–2026", st(9, DORADO, True))],
                [(p.titulo, st(20, TEXTO, True, "Segoe UI Semibold"))],
            ]
        ),
    )
    if paginas_nav:
        p.add(
            "navegacion",
            676,
            22,
            ANCHO - MX - 676,
            40,
            {
                "visualType": "pageNavigator",
                "visualContainerObjects": contenedor(None, alt="Navegación entre páginas"),
                "drillFilterOtherVisuals": True,
            },
        )
    p.add(
        "pie",
        MX,
        690,
        UTIL,
        28,
        texto(
            [
                [
                    (
                        "Proyecto académico no afiliado a Riot Games. Datos: Oracle's Elixir, Worlds Main Event 2020–2026, "
                        "capa Gold (instantánea CSV).  " + p.subtitulo,
                        st(8, TEXTO_SUAVE),
                    )
                ]
            ]
        ),
    )


# Campos frecuentes
ANIO = col("dim_anio", "anio")
EQUIPO = col("dim_equipo", "equipo")
REGION = col("dim_equipo", "region")
CAMPEON = col("dim_campeon", "campeon")
NOMBRE_ROL = col("dim_rol", "nombre_rol")
FE = "fact_equipo_anio"
FC = "fact_campeon_anio"
M = {n: med(t, n) for t, n, *_ in MEDIDAS}
ULTIMO_ANIO = 2026


def pagina_resumen() -> Pagina:
    p = Pagina("resumen", "Resumen de siete ediciones", "Sin filtros: cifras de todo el periodo.")
    cabecera(p)
    kpis = [
        ("Ediciones", "Ediciones"),
        ("Partidas Main Event", "Partidas del Main Event"),
        ("Equipos participantes", "Equipos distintos"),
        ("Campeones distintos", "Campeones distintos"),
    ]
    for i, ((m, etiqueta), (x, w)) in enumerate(zip(kpis, fila(4), strict=True)):
        p.add(f"kpi_{i + 1}", x, Y_FILA, w, H_FILA, tarjeta(M[m], etiqueta))
    p.add(
        "partidas_por_edicion",
        MX,
        Y_CONT,
        MITAD,
        236,
        barras(
            "clusteredColumnChart",
            ANIO,
            "Año",
            M["Partidas Main Event"],
            "Partidas",
            "Partidas por edición",
            "Main Event de cada Worlds",
            orden=ANIO,
            ascendente=True,
        ),
    )
    p.add(
        "campeones_por_edicion",
        X_DER,
        Y_CONT,
        MITAD,
        236,
        lineas(
            ANIO,
            M["Campeones por edición"],
            "Campeones distintos",
            None,
            "Campeones distintos por edición",
            "Elegidos o baneados al menos una vez",
            color_linea=CIAN,
        ),
    )
    p.add(
        "winrate_region_total",
        MX,
        Y_CONT + 246,
        MITAD,
        H_CONT - 246,
        barras(
            "clusteredBarChart",
            REGION,
            "Región",
            M["Winrate (%)"],
            "Winrate",
            "Winrate por región (2020–2026)",
            "Ordenado por el límite inferior de Wilson al 95 %",
            tooltips=[
                (M["Total partidas"], "Partidas"),
                (M["IC Wilson inf."], "IC 95 % inf."),
                (M["IC Wilson sup."], "IC 95 % sup."),
            ],
            orden=M["IC Wilson inf."],
            eje_0_1=True,
        ),
    )
    p.add(
        "como_leer",
        X_DER,
        Y_CONT + 246,
        MITAD,
        H_CONT - 246,
        {
            **texto(
                [
                    [("Cómo leer este informe", st(12, DORADO, True, "Segoe UI Semibold"))],
                    [
                        (
                            "• Winrate = victorias / partidas, recalculado con los filtros activos.",
                            st(10),
                        )
                    ],
                    [
                        (
                            "• IC 95 %: intervalo de Wilson. Las barras se ordenan por su límite inferior para que "
                            "un equipo con pocas partidas no suba por una racha corta.",
                            st(10),
                        )
                    ],
                    [
                        (
                            "• Las victorias de campeón son estimadas (dato agregado): su intervalo es aproximado.",
                            st(10),
                        )
                    ],
                    [
                        (
                            "• Los segmentadores de Año, Región y Rol se sincronizan entre páginas.",
                            st(10),
                        )
                    ],
                ]
            ),
            "visualContainerObjects": {
                "background": props(show=lit(True), color=color(FONDO_2), transparency=lit(0)),
                "border": props(show=lit(True), color=color(BORDE), radius=lit(10)),
                "title": props(show=lit(False)),
            },
        },
    )
    return p


def pagina_equipos() -> Pagina:
    p = Pagina(
        "equipos", "Equipos", "Winrate e intervalos recalculados con el año y la región elegidos."
    )
    cabecera(p)
    huecos = fila(6)
    p.add(
        "seg_anio",
        huecos[0][0],
        Y_FILA,
        huecos[0][1],
        H_FILA,
        segmentador(ANIO, "Año", "anio", ULTIMO_ANIO),
    )
    p.add(
        "seg_region",
        huecos[1][0],
        Y_FILA,
        huecos[1][1],
        H_FILA,
        segmentador(REGION, "Región", "region"),
    )
    kpis = [
        ("Equipos participantes", "Equipos"),
        ("Total partidas", "Partidas"),
        ("Kills por partida", "Kills por partida"),
        ("Duración media (min)", "Duración media (min)"),
    ]
    for i, ((m, etiqueta), (x, w)) in enumerate(zip(kpis, huecos[2:], strict=True)):
        p.add(f"kpi_{i + 1}", x, Y_FILA, w, H_FILA, tarjeta(M[m], etiqueta))
    p.add(
        "winrate_equipo",
        MX,
        Y_CONT,
        MITAD,
        H_CONT,
        barras(
            "clusteredBarChart",
            EQUIPO,
            "Equipo",
            M["Winrate (%)"],
            "Winrate",
            "Winrate por equipo",
            "Ordenado por el límite inferior del intervalo de Wilson al 95 % (16 primeros)",
            tooltips=[
                (M["Total partidas"], "Partidas"),
                (M["IC Wilson inf."], "IC 95 % inf."),
                (M["IC Wilson sup."], "IC 95 % sup."),
            ],
            orden=M["IC Wilson inf."],
            eje_0_1=True,
        ),
        filtros=[filtro_topn("topn_equipos", "dim_equipo", "equipo", M["IC Wilson inf."], 16)],
    )
    p.add(
        "oro_vs_winrate",
        X_DER,
        Y_CONT,
        MITAD,
        (H_CONT - GAP) // 2,
        {
            "visualType": "scatterChart",
            "query": {
                "queryState": {
                    "Category": {"projections": [proy(EQUIPO, "Equipo", True)]},
                    "X": {
                        "projections": [
                            proy(M["Oro a los 15 (media)"], "Diferencia de oro al minuto 15")
                        ]
                    },
                    "Y": {"projections": [proy(M["Winrate (%)"], "Winrate")]},
                    "Size": {"projections": [proy(M["Total partidas"], "Partidas")]},
                }
            },
            "objects": {
                "categoryAxis": props(showAxisTitle=lit(True)),
                "valueAxis": props(showAxisTitle=lit(True), start=lit(0), end=lit(1)),
                "dataPoint": props(fill=color(CIAN)),
            },
            "visualContainerObjects": contenedor(
                "Ventaja de oro al minuto 15 frente a winrate",
                "Cada punto es un equipo; el tamaño, sus partidas",
            ),
            "drillFilterOtherVisuals": True,
        },
    )
    p.add(
        "tabla_equipos",
        X_DER,
        Y_CONT + (H_CONT - GAP) // 2 + GAP,
        MITAD,
        H_CONT - (H_CONT - GAP) // 2 - GAP,
        tabla(
            [
                (EQUIPO, "Equipo"),
                (REGION, "Región"),
                (M["Total partidas"], "Partidas"),
                (M["Total victorias"], "Victorias"),
                (M["Winrate (%)"], "Winrate"),
                (M["IC Wilson inf."], "IC 95 % inf."),
                (M["IC Wilson sup."], "IC 95 % sup."),
            ],
            "Detalle por equipo",
            [(M["IC Wilson inf."], "Descending")],
            barras_en=M["Winrate (%)"],
        ),
    )
    return p


def pagina_campeones() -> Pagina:
    p = Pagina(
        "campeones", "Campeones", "Presencia = partidas en que el campeón fue elegido o baneado."
    )
    cabecera(p)
    huecos = fila(6)
    p.add(
        "seg_anio",
        huecos[0][0],
        Y_FILA,
        huecos[0][1],
        H_FILA,
        segmentador(ANIO, "Año", "anio", ULTIMO_ANIO),
    )
    p.add(
        "seg_rol", huecos[1][0], Y_FILA, huecos[1][1], H_FILA, segmentador(NOMBRE_ROL, "Rol", "rol")
    )
    kpis = [
        ("Campeones distintos", "Campeones distintos"),
        ("Partidas de campeón", "Selecciones"),
        ("Presencia (%)", "Presencia máxima"),
        ("Ban rate (%)", "Ban máximo"),
    ]
    for i, ((m, etiqueta), (x, w)) in enumerate(zip(kpis, huecos[2:], strict=True)):
        p.add(f"kpi_{i + 1}", x, Y_FILA, w, H_FILA, tarjeta(M[m], etiqueta))
    p.add(
        "presencia_top15",
        MX,
        Y_CONT,
        MITAD,
        310,
        barras(
            "clusteredBarChart",
            CAMPEON,
            "Campeón",
            M["Presencia (%)"],
            "Presencia",
            "Los 15 campeones con más presencia",
            "Elegido o baneado; incluye campeones solo baneados",
            tooltips=[(M["Ban rate (%)"], "Ban"), (M["Partidas de campeón"], "Selecciones")],
            eje_0_1=True,
        ),
        filtros=[filtro_topn("topn_presencia", "dim_campeon", "campeon", M["Presencia (%)"], 15)],
    )
    p.add(
        "winrate_top15",
        X_DER,
        Y_CONT,
        MITAD,
        310,
        barras(
            "clusteredBarChart",
            CAMPEON,
            "Campeón",
            M["Winrate campeón (%)"],
            "Winrate (aprox.)",
            "Winrate de los 15 campeones más jugados",
            "Intervalo aproximado: las victorias de campeón se estiman del dato agregado",
            tooltips=[
                (M["Partidas de campeón"], "Selecciones"),
                (M["IC Wilson inf. campeón"], "IC 95 % inf."),
                (M["IC Wilson sup. campeón"], "IC 95 % sup."),
            ],
            orden=M["IC Wilson inf. campeón"],
            color_barra=CIAN,
            eje_0_1=True,
        ),
        filtros=[
            filtro_topn("topn_jugados", "dim_campeon", "campeon", M["Partidas de campeón"], 15)
        ],
    )
    p.add(
        "tabla_campeones",
        MX,
        Y_CONT + 320,
        UTIL,
        H_CONT - 320,
        tabla(
            [
                (CAMPEON, "Campeón"),
                (M["Partidas de campeón"], "Selecciones"),
                (M["Presencia (%)"], "Presencia"),
                (M["Winrate campeón (%)"], "Winrate (aprox.)"),
                (M["IC Wilson inf. campeón"], "IC 95 % inf."),
                (M["IC Wilson sup. campeón"], "IC 95 % sup."),
            ],
            "Detalle por campeón",
            [(M["Partidas de campeón"], "Descending")],
            barras_en=M["Presencia (%)"],
        ),
    )
    return p


def pagina_roles() -> Pagina:
    p = Pagina("roles", "Roles", "Se excluye el rol «ninguna» (campeones solo baneados).")
    cabecera(p)
    p.filtros.append(
        {
            "name": "sin_rol_ninguna",
            "field": col("dim_rol", "rol"),
            "type": "Categorical",
            "filter": {
                "Version": 2,
                "From": [{"Name": "r", "Entity": "dim_rol", "Type": 0}],
                "Where": [
                    {
                        "Condition": {
                            "Not": {
                                "Expression": {
                                    "In": {
                                        "Expressions": [
                                            {
                                                "Column": {
                                                    "Expression": {"SourceRef": {"Source": "r"}},
                                                    "Property": "rol",
                                                }
                                            }
                                        ],
                                        "Values": [[{"Literal": {"Value": "'ninguna'"}}]],
                                    }
                                }
                            }
                        }
                    }
                ],
            },
            "isHiddenInViewMode": True,
            "howCreated": "User",
        }
    )
    (x0, w0), (x1, _), *_ = fila(4)
    p.add("seg_rol", x0, Y_FILA, w0, H_FILA, segmentador(NOMBRE_ROL, "Rol", "rol"))
    p.add(
        "nota_roles",
        x1,
        Y_FILA + 22,
        ANCHO - MX - x1,
        H_FILA - 22,
        texto(
            [
                [
                    (
                        "Concentración top 3: parte de las partidas del rol que se jugaron con sus 3 campeones más usados. "
                        "Cuanto más alta, menos variedad en ese rol.",
                        st(10, TEXTO_SUAVE),
                    )
                ]
            ]
        ),
    )
    p.add(
        "concentracion",
        MX,
        Y_CONT,
        MITAD,
        270,
        lineas(
            ANIO,
            M["Concentración top 3 (%)"],
            "Concentración top 3",
            NOMBRE_ROL,
            "Concentración del top 3 por rol",
            "Porcentaje de partidas del rol",
        ),
    )
    p.add(
        "kda",
        X_DER,
        Y_CONT,
        MITAD,
        270,
        lineas(
            ANIO,
            M["KDA ponderado"],
            "KDA ponderado",
            NOMBRE_ROL,
            "KDA ponderado por rol",
            "(kills + asistencias) / muertes, ponderado por partidas",
        ),
    )
    mr = "mart_rol_anio"
    p.add(
        "tabla_roles",
        MX,
        Y_CONT + 280,
        UTIL,
        H_CONT - 280,
        tabla(
            [
                (ANIO, "Año"),
                (NOMBRE_ROL, "Rol"),
                (col(mr, "campeon_mas_jugado"), "Campeón más jugado"),
                (col(mr, "partidas_campeon_mas_jugado"), "Partidas"),
                (col(mr, "winrate_campeon_mas_jugado"), "Winrate"),
                (col(mr, "wilson_inf"), "IC 95 % inf."),
                (col(mr, "wilson_sup"), "IC 95 % sup."),
                (col(mr, "campeones_distintos"), "Campeones distintos"),
            ],
            "Campeón más jugado por rol y año",
            [(ANIO, "Descending")],
        ),
    )
    return p


def pagina_regiones() -> Pagina:
    p = Pagina(
        "regiones",
        "Regiones",
        "La matriz muestra todas las ediciones; el año solo filtra la parte derecha.",
    )
    cabecera(p)
    (x0, w0), (x1, _), *_ = fila(4)
    p.add("seg_anio", x0, Y_FILA, w0, H_FILA, segmentador(ANIO, "Año", "anio", ULTIMO_ANIO))
    p.add(
        "nota_regiones",
        x1,
        Y_FILA + 22,
        ANCHO - MX - x1,
        H_FILA - 22,
        texto(
            [
                [
                    (
                        "Color de la matriz: rojo por debajo del 50 %, azul petróleo por encima. Las celdas vacías son "
                        "ediciones sin equipos de esa región.",
                        st(10, TEXTO_SUAVE),
                    )
                ]
            ]
        ),
    )
    winrate = M["Winrate (%)"]
    p.add(
        "matriz_region_anio",
        MX,
        Y_CONT,
        660,
        H_CONT,
        {
            "visualType": "pivotTable",
            "query": {
                "queryState": {
                    "Rows": {"projections": [proy(REGION, "Región", True)]},
                    "Columns": {"projections": [proy(ANIO, "Año", True)]},
                    "Values": {"projections": [proy(winrate, "Winrate")]},
                }
            },
            "objects": {
                "values": [
                    {
                        "properties": {
                            "backColor": {
                                "solid": {
                                    "color": {
                                        "expr": {
                                            "FillRule": {
                                                "Input": winrate,
                                                "FillRule": {
                                                    "linearGradient3": {
                                                        "min": {
                                                            "color": {
                                                                "Literal": {"Value": "'#7A2437'"}
                                                            },
                                                            "value": {"Literal": {"Value": "0D"}},
                                                        },
                                                        "mid": {
                                                            "color": {
                                                                "Literal": {"Value": "'#2A3550'"}
                                                            },
                                                            "value": {"Literal": {"Value": "0.5D"}},
                                                        },
                                                        "max": {
                                                            "color": {
                                                                "Literal": {"Value": "'#0B6E87'"}
                                                            },
                                                            "value": {"Literal": {"Value": "1D"}},
                                                        },
                                                        "nullColoringStrategy": {
                                                            "strategy": {
                                                                "Literal": {"Value": "'asZero'"}
                                                            }
                                                        },
                                                    }
                                                },
                                            }
                                        }
                                    }
                                }
                            }
                        },
                        "selector": {
                            "data": [{"dataViewWildcard": {"matchingOption": 1}}],
                            "metadata": ref(winrate),
                        },
                    }
                ]
            },
            "visualContainerObjects": contenedor(
                "Winrate por región y edición", "Todas las ediciones"
            ),
            "drillFilterOtherVisuals": True,
        },
    )
    p.add(
        "winrate_region",
        MX + 670,
        Y_CONT,
        UTIL - 670,
        250,
        barras(
            "clusteredBarChart",
            REGION,
            "Región",
            winrate,
            "Winrate",
            "Winrate por región en el año elegido",
            "Ordenado por el límite inferior de Wilson al 95 %",
            tooltips=[
                (M["Total partidas"], "Partidas"),
                (M["IC Wilson inf."], "IC 95 % inf."),
                (M["IC Wilson sup."], "IC 95 % sup."),
            ],
            orden=M["IC Wilson inf."],
            eje_0_1=True,
        ),
    )
    p.add(
        "tabla_regiones",
        MX + 670,
        Y_CONT + 260,
        UTIL - 670,
        H_CONT - 260,
        tabla(
            [
                (REGION, "Región"),
                (M["Equipos participantes"], "Equipos"),
                (M["Total partidas"], "Partidas"),
                (winrate, "Winrate"),
                (M["IC Wilson inf."], "IC inf."),
                (M["IC Wilson sup."], "IC sup."),
            ],
            "Detalle del año elegido",
            [(M["IC Wilson inf."], "Descending")],
        ),
    )
    p.interacciones.append(
        {"source": "seg_anio", "target": "matriz_region_anio", "type": "NoFilter"}
    )
    return p


def pagina_acerca() -> Pagina:
    p = Pagina("acerca", "Sobre los datos y la metodología", "")
    cabecera(p)
    t = lambda s: [(s, st(10))]  # noqa: E731
    h = lambda s: [(s, st(12, DORADO, True, "Segoe UI Semibold"))]  # noqa: E731
    p.add(
        "metodologia",
        MX,
        Y_FILA,
        MITAD,
        Y_FIN - Y_FILA,
        {
            **texto(
                [
                    h("Origen"),
                    t(
                        "Tablas agregadas de Oracle's Elixir (Worlds Main Event 2020–2026), procesadas con PySpark y "
                        "Delta Lake en capas bronze, silver y gold. Este informe lee una instantánea en CSV de las "
                        "10 tablas Gold, exportada con scripts/exportar_gold.py (filas y SHA-256 en manifiesto.json)."
                    ),
                    t(""),
                    h("Modelo"),
                    t(
                        "Esquema en estrella: dim_anio, dim_equipo, dim_campeon y dim_rol filtran a fact_equipo_anio y "
                        "fact_campeon_anio. Los marts (mart_*) están desnormalizados y solo se relacionan con dim_anio "
                        "y dim_rol."
                    ),
                    t(""),
                    h("Winrate e intervalo de Wilson"),
                    t(
                        "Las medidas recalculan victorias / partidas con los filtros activos y el intervalo de Wilson al "
                        "95 % (z = 1,96), el mismo valor que usa el pipeline. Ordenar por el límite inferior evita que un "
                        "equipo con pocas partidas aparezca arriba por una racha corta."
                    ),
                ]
            ),
            "visualContainerObjects": {
                "background": props(show=lit(True), color=color(FONDO_2), transparency=lit(0)),
                "border": props(show=lit(True), color=color(BORDE), radius=lit(10)),
                "title": props(show=lit(False)),
            },
        },
    )
    p.add(
        "limites",
        X_DER,
        Y_FILA,
        MITAD,
        Y_FIN - Y_FILA,
        {
            **texto(
                [
                    h("Límites"),
                    t(
                        "• Los datos son agregados por equipo y por campeón: no hay cruce equipo × campeón ni datos por "
                        "jugador (LIM-01, LIM-02)."
                    ),
                    t(
                        "• Las victorias de campeón son estimadas a partir del porcentaje publicado; su intervalo es "
                        "aproximado."
                    ),
                    t(
                        "• El informe trabaja sobre una instantánea, no sobre Delta en vivo: si el pipeline se vuelve a "
                        "ejecutar, hay que repetir la exportación y actualizar el informe."
                    ),
                    t(
                        "• La región de cada equipo procede de config/equipos_region.csv, mantenido a mano."
                    ),
                    t(""),
                    h("Comprobación"),
                    t(
                        "Sin filtros: 7 ediciones, 556 partidas, 43 equipos y 156 campeones. LCK 2020: winrate 65,7 % "
                        "con IC 95 % de 49,2 % a 79,2 %, igual que mart_region_anio."
                    ),
                    t(""),
                    h("Aviso"),
                    t(
                        "Proyecto académico no afiliado a Riot Games ni a Oracle's Elixir. No usa logotipos, imágenes ni "
                        "tipografías de Riot. League of Legends y Worlds son marcas de sus titulares."
                    ),
                ]
            ),
            "visualContainerObjects": {
                "background": props(show=lit(True), color=color(FONDO_2), transparency=lit(0)),
                "border": props(show=lit(True), color=color(BORDE), radius=lit(10)),
                "title": props(show=lit(False)),
            },
        },
    )
    return p


def generar_informe() -> None:
    base = RAIZ / f"{NOMBRE}.Report"
    if base.exists():
        shutil.rmtree(base)
    escribir(
        base / ".platform",
        {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json",
            "metadata": {"type": "Report", "displayName": NOMBRE},
            "config": {"version": "2.0", "logicalId": guid("report")},
        },
    )
    escribir(
        base / "definition.pbir",
        {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definitionProperties/2.0.0/schema.json",
            "version": "4.0",
            "datasetReference": {"byPath": {"path": f"../{NOMBRE}.SemanticModel"}},
        },
    )
    tema_json = {"$schema": "https://powerbi.com/product/schema#reportTheme", **tema()}
    escribir(base / "StaticResources" / "RegisteredResources" / "tema_worlds_nexus.json", tema_json)
    escribir(RAIZ / "tema_worlds_nexus.json", tema_json)
    version_tema = {"visual": "1.8.97", "report": "2.0.97", "page": "1.3.97"}
    d = base / "definition"
    escribir(
        d / "version.json",
        {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/versionMetadata/1.0.0/schema.json",
            "version": "2.0.0",
        },
    )
    escribir(
        d / "report.json",
        {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/report/3.0.0/schema.json",
            "themeCollection": {
                "customTheme": {
                    "name": "tema_worlds_nexus.json",
                    "reportVersionAtImport": version_tema,
                    "type": "RegisteredResources",
                },
            },
            "resourcePackages": [
                {
                    "name": "RegisteredResources",
                    "type": "RegisteredResources",
                    "items": [
                        {
                            "name": "tema_worlds_nexus.json",
                            "path": "tema_worlds_nexus.json",
                            "type": "CustomTheme",
                        }
                    ],
                },
            ],
            "settings": {
                "useStylableVisualContainerHeader": True,
                "defaultFilterActionIsDataFilter": True,
                "defaultDrillFilterOtherVisuals": True,
                "allowChangeFilterTypes": True,
                "useEnhancedTooltips": True,
            },
        },
    )
    paginas = [
        pagina_resumen(),
        pagina_equipos(),
        pagina_campeones(),
        pagina_roles(),
        pagina_regiones(),
        pagina_acerca(),
    ]
    escribir(
        d / "pages" / "pages.json",
        {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/pagesMetadata/1.0.0/schema.json",
            "pageOrder": [p.nombre for p in paginas],
            "activePageName": paginas[0].nombre,
        },
    )
    nombres_pag = {
        "resumen": "Resumen",
        "equipos": "Equipos",
        "campeones": "Campeones",
        "roles": "Roles",
        "regiones": "Regiones",
        "acerca": "Metodología",
    }
    for p in paginas:
        pj = {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.0.0/schema.json",
            "name": p.nombre,
            "displayName": nombres_pag[p.nombre],
            "displayOption": "FitToPage",
            "height": ALTO,
            "width": ANCHO,
            "objects": {
                "background": props(color=color(FONDO), transparency=lit(0)),
                "outspace": props(color=color("#060D1A"), transparency=lit(0)),
            },
        }
        if p.filtros:
            pj["filterConfig"] = {"filters": p.filtros}
        if p.interacciones:
            pj["visualInteractions"] = p.interacciones
        escribir(d / "pages" / p.nombre / "page.json", pj)
        for v in p.visuales:
            escribir(d / "pages" / p.nombre / "visuals" / v["name"] / "visual.json", v)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    # Power Query no admite rutas relativas: por defecto, la ruta se resuelve a partir de la
    # raíz del proyecto (<raíz>/powerbi/datos/) en el equipo donde se ejecuta el script.
    ap.add_argument(
        "--ruta-datos",
        default=str(RAIZ / "datos") + "\\",
        help="Ruta de powerbi\\datos\\ (por defecto, resuelta desde la raíz del proyecto).",
    )
    ap.add_argument(
        "--marcador",
        action="store_true",
        help="Escribe RutaDatos con un valor genérico (versión que se sube al repositorio).",
    )
    args = ap.parse_args()
    ruta = MARCADOR_RUTA if args.marcador else args.ruta_datos.replace("/", "\\")
    if not ruta.endswith("\\"):
        ruta += "\\"
    generar_modelo(ruta)
    escribir_dax()
    generar_informe()
    escribir(
        RAIZ / f"{NOMBRE}.pbip",
        {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/pbip/pbipProperties/1.0.0/schema.json",
            "version": "1.0",
            "artifacts": [{"report": {"path": f"{NOMBRE}.Report"}}],
            "settings": {"enableAutoRecovery": True},
        },
    )
    print(f"PBIP generado en {RAIZ / (NOMBRE + '.pbip')} (RutaDatos = {ruta})")


if __name__ == "__main__":
    main()
