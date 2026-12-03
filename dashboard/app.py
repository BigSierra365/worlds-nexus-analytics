"""Dashboard Worlds Nexus (Streamlit + Plotly) sobre los marts Gold exportados a CSV.

No usa Spark: lee dashboard/data/*.csv, que genera scripts/exportar_gold.py desde
spark_catalog.wn_gold. pandas solo se usa para filtrar y pintar datos Gold ya agregados.

Ejecución (desde la raíz del repo):
    streamlit run dashboard/app.py
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

DATOS = Path(__file__).resolve().parent / "data"

# Paleta (una serie por gráfico salvo Roles; colores fijos por entidad, nunca por rango)
AZUL = "#257de0"
GRIS = "#9c9c9c"
SECUENCIAL = ["#cce3fd", "#84b9f3", "#338ced", "#2370cd", "#0e3d7e"]
# Orden fijo de la paleta categórica validada: Top, Jungla, Medio, Tirador, Soporte
ROLES_COLOR = {
    "Top": "#257de0",
    "Jungla": "#f47230",
    "Medio": "#00b894",
    "Tirador": "#f2a600",
    "Soporte": "#ee7fac",
}
PLANTILLA = dict(
    template="plotly_white",
    font=dict(size=13),
    margin=dict(l=10, r=10, t=50, b=10),
    hoverlabel=dict(font_size=13),
)

st.set_page_config(page_title="Worlds Nexus — Dashboard", layout="wide")


@st.cache_data
def cargar() -> dict[str, pd.DataFrame]:
    tablas = [
        "dim_anio",
        "dim_rol",
        "dim_equipo",
        "mart_equipo_anio",
        "mart_campeon_anio",
        "mart_rol_anio",
        "mart_region_anio",
    ]
    return {t: pd.read_csv(DATOS / f"{t}.csv") for t in tablas}


def manifiesto() -> dict:
    ruta = DATOS / "manifiesto.json"
    return json.loads(ruta.read_text(encoding="utf-8")) if ruta.exists() else {}


def barras_wilson(
    df: pd.DataFrame, etiqueta: str, titulo: str, extra_hover: list[str]
) -> go.Figure:
    """Barras horizontales de winrate con el intervalo de Wilson (95 %) como barra de error."""
    df = df.sort_values("wilson_inf")
    custom = df[["partidas", "wilson_inf", "wilson_sup", *extra_hover]].to_numpy()
    plantilla_hover = (
        "<b>%{y}</b><br>Winrate: %{x:.1%}<br>Wilson 95 %: %{customdata[1]:.1%} – "
        "%{customdata[2]:.1%}<br>Partidas: %{customdata[0]}"
    )
    for i, c in enumerate(extra_hover, start=3):
        plantilla_hover += f"<br>{c.replace('_', ' ').capitalize()}: %{{customdata[{i}]}}"
    fig = go.Figure(
        go.Bar(
            x=df["winrate"],
            y=df[etiqueta],
            orientation="h",
            marker_color=AZUL,
            error_x=dict(
                type="data",
                symmetric=False,
                array=df["wilson_sup"] - df["winrate"],
                arrayminus=df["winrate"] - df["wilson_inf"],
                color=GRIS,
                thickness=1.5,
            ),
            customdata=custom,
            hovertemplate=plantilla_hover + "<extra></extra>",
        )
    )
    fig.update_layout(
        title=titulo + " (orden: límite inferior de Wilson; barra gris = IC 95 %)",
        xaxis=dict(tickformat=".0%", range=[0, 1], title="Winrate"),
        yaxis_title=None,
        height=max(320, 26 * len(df) + 90),
        **PLANTILLA,
    )
    return fig


def tabla(df: pd.DataFrame, clave: str) -> None:
    with st.expander("Ver datos (tabla)"):
        st.dataframe(df, width="stretch", hide_index=True, key=clave)


d = cargar()
anios = sorted(d["dim_anio"]["anio"].tolist())
man = manifiesto()

st.title("Worlds Nexus — Worlds de League of Legends 2020–2026")
st.caption(
    f"Origen: marts Gold ({man.get('origen', 'spark_catalog.wn_gold')}), exportados el "
    f"{man.get('fecha_exportacion_utc', 'n/d')} UTC. "
    "Datos agregados de Oracle's Elixir (Main Event). "
    "Winrate con intervalo de Wilson al 95 %: con pocas partidas el intervalo es ancho."
)

t_res, t_eq, t_ca, t_rol, t_reg = st.tabs(["Resumen", "Equipos", "Campeones", "Roles", "Regiones"])

# ---------------------------------------------------------------- Resumen
with t_res:
    da = d["dim_anio"]
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Ediciones", len(da))
    c2.metric("Partidas (Main Event)", int(da["num_partidas"].sum()))
    c3.metric("Equipos distintos", d["dim_equipo"]["equipo"].nunique())
    c4.metric("Campeones distintos", d["mart_campeon_anio"]["campeon"].nunique())
    i1, i2 = st.columns(2)
    fig = px.bar(
        da,
        x="anio",
        y="num_partidas",
        text="num_partidas",
        title="Partidas por edición",
        labels={"anio": "Año", "num_partidas": "Partidas"},
    )
    fig.update_traces(marker_color=AZUL, textposition="outside")
    fig.update_layout(xaxis=dict(type="category"), **PLANTILLA)
    i1.plotly_chart(fig, width="stretch")
    fig = px.line(
        da,
        x="anio",
        y="num_campeones_distintos",
        markers=True,
        title="Campeones distintos jugados por edición",
        labels={"anio": "Año", "num_campeones_distintos": "Campeones distintos"},
    )
    fig.update_traces(line=dict(color=AZUL, width=2), marker=dict(size=9))
    fig.update_layout(xaxis=dict(type="category"), yaxis=dict(rangemode="tozero"), **PLANTILLA)
    i2.plotly_chart(fig, width="stretch")
    tabla(da, "tabla_resumen")

# ---------------------------------------------------------------- Equipos
with t_eq:
    me = d["mart_equipo_anio"]
    f1, f2 = st.columns([1, 2])
    anio_eq = f1.selectbox("Año", anios, index=len(anios) - 1, key="anio_eq")
    regiones = sorted(me["region"].dropna().unique())
    reg_eq = f2.multiselect("Regiones", regiones, default=regiones, key="reg_eq")
    sel = me[(me["anio"] == anio_eq) & (me["region"].isin(reg_eq))]
    st.plotly_chart(
        barras_wilson(
            sel, "equipo", f"Winrate por equipo — {anio_eq}", ["region", "ranking_winrate_anio"]
        ),
        width="stretch",
    )
    fig = px.scatter(
        sel,
        x="dif_oro_15",
        y="winrate",
        hover_name="equipo",
        hover_data={"region": True, "partidas": True, "dif_oro_15": ":.0f", "winrate": ":.1%"},
        title=f"Diferencia de oro al minuto 15 vs winrate — {anio_eq}",
        labels={"dif_oro_15": "Diferencia de oro a los 15 min", "winrate": "Winrate"},
    )
    fig.update_traces(marker=dict(color=AZUL, size=11, line=dict(color="white", width=2)))
    fig.update_layout(yaxis=dict(tickformat=".0%"), **PLANTILLA)
    st.plotly_chart(fig, width="stretch")
    tabla(sel, "tabla_equipos")

# ---------------------------------------------------------------- Campeones
with t_ca:
    mc = d["mart_campeon_anio"]
    roles = d["dim_rol"].sort_values("orden")
    f1, f2, f3 = st.columns(3)
    anio_ca = f1.selectbox("Año", anios, index=len(anios) - 1, key="anio_ca")
    rol_ca = f2.selectbox(
        "Rol",
        ["Todos", *roles["rol"].tolist()],
        key="rol_ca",
        format_func=lambda r: (
            "Todos" if r == "Todos" else roles.set_index("rol").loc[r, "nombre_rol"]
        ),
    )
    min_p = f3.slider("Partidas mínimas", 1, 20, 5, key="min_p_ca")
    sel = mc[mc["anio"] == anio_ca]
    if rol_ca != "Todos":
        sel = sel[sel["rol"] == rol_ca]
    # El mart tiene grano (anio, campeon, rol); la presencia y el % de ban son del campeón y se
    # repiten en cada rol: se agrega por campeón para no apilar la misma presencia dos veces.
    por_campeon = sel.groupby("campeon", as_index=False).agg(
        pct_presencia=("pct_presencia", "max"),
        pct_ban=("pct_ban", "max"),
        partidas=("partidas", "sum"),
        roles=("rol", lambda s: ", ".join(sorted(s))),
    )
    top = por_campeon.nlargest(15, "pct_presencia").sort_values("pct_presencia")
    fig = px.bar(
        top,
        x="pct_presencia",
        y="campeon",
        orientation="h",
        hover_data={"roles": True, "partidas": True, "pct_ban": ":.1%", "pct_presencia": ":.1%"},
        title=f"Top 15 por presencia (picks + bans) — {anio_ca}",
        labels={"pct_presencia": "Presencia", "campeon": ""},
    )
    fig.update_traces(marker_color=AZUL)
    fig.update_layout(xaxis=dict(tickformat=".0%"), height=520, **PLANTILLA)
    st.plotly_chart(fig, width="stretch")
    con_pick = sel[sel["partidas"] >= min_p].assign(
        campeon_rol=lambda x: x["campeon"] + " (" + x["rol"] + ")"
    )
    st.plotly_chart(
        barras_wilson(
            con_pick,
            "campeon_rol",
            f"Winrate por campeón y rol, ≥ {min_p} partidas — {anio_ca}",
            [],
        ),
        width="stretch",
    )
    st.caption(
        "Las victorias de campeón son estimadas (partidas × winrate del CSV agregado; LIM-01)."
    )
    tabla(sel, "tabla_campeones")

# ---------------------------------------------------------------- Roles
with t_rol:
    mr = d["mart_rol_anio"].merge(d["dim_rol"], on="rol")
    mr = mr[mr["rol"] != "ninguna"].sort_values(["orden", "anio"])
    orden_roles = [r for r in ROLES_COLOR]
    i1, i2 = st.columns(2)
    for col, y, titulo, fmt in [
        (
            i1,
            "concentracion_top3",
            "Concentración: % de picks de los 3 campeones más jugados",
            ".0%",
        ),
        (i2, "kda_ponderado", "KDA medio ponderado por partidas", ".1f"),
    ]:
        fig = px.line(
            mr,
            x="anio",
            y=y,
            color="nombre_rol",
            markers=True,
            title=titulo,
            color_discrete_map=ROLES_COLOR,
            category_orders={"nombre_rol": orden_roles},
            labels={"anio": "Año", y: "", "nombre_rol": "Rol"},
        )
        fig.update_traces(line=dict(width=2), marker=dict(size=8))
        fig.update_layout(xaxis=dict(type="category"), yaxis=dict(tickformat=fmt), **PLANTILLA)
        col.plotly_chart(fig, width="stretch")
    tabla(
        mr[["anio", "nombre_rol", "concentracion_top3", "kda_ponderado", "partidas_rol"]],
        "tabla_roles_series",
    )
    anio_rol = st.selectbox("Año", anios, index=len(anios) - 1, key="anio_rol")
    sel = mr[mr["anio"] == anio_rol][
        [
            "nombre_rol",
            "campeon_mas_jugado",
            "partidas_campeon_mas_jugado",
            "winrate_campeon_mas_jugado",
            "wilson_inf",
            "wilson_sup",
            "campeones_distintos",
        ]
    ]
    st.subheader(f"Campeón más jugado por rol — {anio_rol}")
    st.dataframe(
        sel,
        width="stretch",
        hide_index=True,
        key="tabla_roles",
        column_config={
            c: st.column_config.NumberColumn(format="percent")
            for c in ["winrate_campeon_mas_jugado", "wilson_inf", "wilson_sup"]
        },
    )

# ---------------------------------------------------------------- Regiones
with t_reg:
    mg = d["mart_region_anio"]
    piv = mg.pivot(index="region", columns="anio", values="winrate")
    fig = go.Figure(
        go.Heatmap(
            z=piv.values,
            x=[str(c) for c in piv.columns],
            y=piv.index,
            colorscale=SECUENCIAL,
            zmin=0,
            zmax=1,
            xgap=2,
            ygap=2,
            colorbar=dict(title="Winrate", tickformat=".0%"),
            hovertemplate="<b>%{y}</b> · %{x}<br>Winrate: %{z:.1%}<extra></extra>",
        )
    )
    fig.update_layout(
        title="Winrate por región y año (vacío = la región no participó)", height=420, **PLANTILLA
    )
    st.plotly_chart(fig, width="stretch")
    anio_reg = st.selectbox("Año", anios, index=len(anios) - 1, key="anio_reg")
    sel = mg[mg["anio"] == anio_reg]
    st.plotly_chart(
        barras_wilson(
            sel, "region", f"Winrate por región — {anio_reg}", ["equipos", "mejor_equipo"]
        ),
        width="stretch",
    )
    tabla(sel, "tabla_regiones")
