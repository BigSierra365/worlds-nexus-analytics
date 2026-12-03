"""Dashboard Worlds Nexus (Streamlit + Plotly) sobre los marts Gold exportados a CSV.

No usa Spark: lee dashboard/data/*.csv, que genera scripts/exportar_gold.py desde
spark_catalog.wn_gold. pandas solo se usa para filtrar y pintar datos Gold ya agregados.

Ejecución (desde la raíz del repo, para que se aplique .streamlit/config.toml):
    streamlit run dashboard/app.py
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st

DATOS = Path(__file__).resolve().parent / "data"

# ---------------------------------------------------------------- Identidad visual
# Interfaz: colores del tema (.streamlit/config.toml).
FONDO = "#0A1428"
FONDO_2 = "#0F1F3A"
DORADO = "#C8AA6E"
DORADO_CLARO = "#F0DCA8"
CIAN = "#0AC8B9"
TEXTO = "#F0E6D2"
TEXTO_SUAVE = "#B9B2A3"
REJILLA = "rgba(240, 230, 210, 0.07)"
FUENTE = "Inter, 'Segoe UI', system-ui, -apple-system, sans-serif"

# Marcas de datos: los tonos de la paleta del proyecto (dorado, cian, azul, rojo, lila), con la
# luminosidad ajustada para superar el validador de paletas sobre el fondo oscuro.
SERIES = ["#BA9649", "#00B5A6", "#3C8DFF", "#E84057", "#A185F3"]
MARCA = SERIES[0]
MARCA_SECUNDARIA = "rgba(186, 150, 73, 0.45)"
# Colores fijos por rol (siguen a la entidad, nunca al rango).
ROLES_COLOR = dict(zip(["Top", "Jungla", "Medio", "Tirador", "Soporte"], SERIES, strict=True))
# Secuencial para el mapa de calor: azul noche → cian → dorado, con luminosidad creciente.
SECUENCIAL = [[0.0, "#1B3A6B"], [0.35, "#0B6E87"], [0.7, "#0AC8B9"], [1.0, DORADO_CLARO]]

pio.templates["worlds_nexus"] = go.layout.Template(
    layout=dict(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family=FUENTE, size=13, color=TEXTO),
        colorway=SERIES,
        separators=",.",
        title=dict(x=0, xanchor="left", font=dict(family=FUENTE, size=16, color=TEXTO)),
        xaxis=dict(
            gridcolor=REJILLA,
            zerolinecolor="rgba(240, 230, 210, 0.18)",
            linecolor="rgba(240, 230, 210, 0.18)",
            tickfont=dict(color=TEXTO_SUAVE),
            title=dict(font=dict(color=TEXTO_SUAVE, size=12)),
            automargin=True,
        ),
        yaxis=dict(
            gridcolor=REJILLA,
            zerolinecolor="rgba(240, 230, 210, 0.18)",
            linecolor="rgba(240, 230, 210, 0.18)",
            tickfont=dict(color=TEXTO_SUAVE),
            title=dict(font=dict(color=TEXTO_SUAVE, size=12)),
            automargin=True,
            ticklabelstandoff=8,
        ),
        legend=dict(
            orientation="h",
            yanchor="top",
            y=-0.18,
            x=0,
            font=dict(size=12, color=TEXTO),
            bgcolor="rgba(0,0,0,0)",
            title=dict(text=""),
        ),
        hoverlabel=dict(
            bgcolor=FONDO_2,
            bordercolor=DORADO,
            font=dict(family=FUENTE, size=13, color=TEXTO),
        ),
        margin=dict(l=8, r=16, t=56, b=8),
        uniformtext=dict(minsize=10, mode="hide"),
    )
)
pio.templates.default = "worlds_nexus"
CONFIG_PLOTLY = {"displaylogo": False, "modeBarButtonsToRemove": ["select2d", "lasso2d"]}


st.set_page_config(page_title="Worlds Nexus — Dashboard", page_icon="◆", layout="wide")


def aplicar_estilo() -> None:
    """CSS propio: tipografías, cabecera, pestañas, tarjetas y ajustes para pantallas estrechas."""
    st.markdown(
        f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Cinzel:wght@500;600;700&family=Inter:wght@400;500;600;700&display=swap');
:root {{
  --wn-titulo: 'Cinzel', 'Trajan Pro', Georgia, 'Times New Roman', serif;
  --wn-texto: {FUENTE};
  --wn-dorado: {DORADO};
  --wn-dorado-tenue: rgba(200, 170, 110, 0.28);
  --wn-cian: {CIAN};
}}
.stApp {{
  background:
    radial-gradient(1200px 500px at 85% -10%, rgba(10, 200, 185, 0.07), transparent 60%),
    radial-gradient(900px 420px at 0% 0%, rgba(200, 170, 110, 0.08), transparent 55%),
    {FONDO};
}}
[data-testid="stHeader"] {{ background: transparent; }}
#MainMenu, footer {{ visibility: hidden; }}
[data-testid="stMainBlockContainer"] {{ padding-top: 2.2rem; padding-bottom: 3rem;
  max-width: 1400px; }}
h1, h2, h3 {{ font-family: var(--wn-titulo) !important; letter-spacing: 0.06em; }}
h2, h3 {{ border-bottom: 1px solid var(--wn-dorado-tenue); padding-bottom: 0.35rem; }}

.wn-cabecera {{ padding: 0.4rem 0 1.1rem; margin-bottom: 0.6rem;
  border-bottom: 1px solid var(--wn-dorado-tenue); }}
.wn-antetitulo {{ color: var(--wn-cian); font-size: 0.78rem; font-weight: 600;
  letter-spacing: 0.22em; text-transform: uppercase; margin: 0 0 0.2rem; }}
.wn-cabecera h1 {{ font-family: var(--wn-titulo); color: var(--wn-dorado); font-weight: 700;
  font-size: clamp(2rem, 4.5vw, 3.1rem); letter-spacing: 0.12em; margin: 0; padding: 0;
  border: none; line-height: 1.1; }}
.wn-subtitulo {{ color: {TEXTO_SUAVE}; font-size: 1.02rem; margin: 0.35rem 0 0; }}

.stTabs [role="tablist"] {{ gap: 0.4rem; border-bottom: 1px solid var(--wn-dorado-tenue);
  overflow-x: auto; }}
.stTabs [role="tab"] {{ padding: 0.55rem 0.9rem; }}
.stTabs [role="tab"] p {{ font-family: var(--wn-titulo); font-size: 1rem; font-weight: 600;
  letter-spacing: 0.08em; color: {TEXTO_SUAVE}; }}
.stTabs [role="tab"][aria-selected="true"] p {{ color: var(--wn-dorado); font-weight: 700; }}
.stTabs [role="tab"]:hover p {{ color: {TEXTO}; }}
.stTabs .react-aria-SelectionIndicator {{ background-color: var(--wn-dorado); }}

[class*="st-key-tarjeta_"] {{
  border: 1px solid var(--wn-dorado-tenue); border-radius: 14px;
  background: linear-gradient(160deg, rgba(15, 31, 58, 0.92) 0%, rgba(10, 20, 40, 0.72) 100%);
  padding: 1rem 1.1rem 0.6rem; box-shadow: 0 8px 24px rgba(0, 0, 0, 0.25);
}}

.wn-kpis {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr));
  gap: 1rem; margin: 0.6rem 0 1.2rem; }}
.wn-kpi {{ border: 1px solid var(--wn-dorado-tenue); border-radius: 14px; padding: 1rem 1.2rem;
  background: linear-gradient(160deg, rgba(15, 31, 58, 0.95), rgba(10, 20, 40, 0.75));
  display: flex; flex-direction: column; gap: 0.15rem; }}
.wn-kpi-icono {{ color: var(--wn-cian); font-size: 1.05rem; }}
.wn-kpi-valor {{ font-family: var(--wn-titulo); color: var(--wn-dorado); font-weight: 700;
  font-size: 2.4rem; line-height: 1.1; }}
.wn-kpi-etiqueta {{ color: {TEXTO_SUAVE}; font-size: 0.8rem; letter-spacing: 0.14em;
  text-transform: uppercase; }}

.wn-nota {{ color: {TEXTO_SUAVE}; font-size: 0.88rem; margin: -0.2rem 0 0.6rem; }}
.wn-aviso {{ border-left: 3px solid var(--wn-dorado); background: rgba(200, 170, 110, 0.09);
  border-radius: 6px; padding: 0.6rem 0.9rem; margin: 0.2rem 0 0.8rem; font-size: 0.92rem; }}
.wn-aviso strong {{ color: {DORADO_CLARO}; }}

[data-testid="stExpander"] details {{ border: 1px solid var(--wn-dorado-tenue);
  border-radius: 10px; }}
[data-testid="stSidebar"] {{ border-right: 1px solid var(--wn-dorado-tenue); }}
[data-testid="stSidebar"] h2 {{ font-size: 1.15rem; color: var(--wn-dorado); }}

.wn-pie {{ margin-top: 2.2rem; padding-top: 0.9rem; border-top: 1px solid var(--wn-dorado-tenue);
  color: {TEXTO_SUAVE}; font-size: 0.82rem; text-align: center; }}

@media (max-width: 640px) {{
  [data-testid="stMainBlockContainer"] {{ padding-left: 0.9rem; padding-right: 0.9rem; }}
  .wn-kpis {{ grid-template-columns: repeat(2, 1fr); gap: 0.6rem; }}
  .wn-kpi {{ padding: 0.8rem; }}
  .wn-kpi-valor {{ font-size: 1.8rem; }}
  .stTabs [role="tab"] {{ padding: 0.45rem 0.5rem; }}
  .stTabs [role="tab"] p {{ font-size: 0.85rem; letter-spacing: 0.03em; }}
  [class*="st-key-tarjeta_"] {{ padding: 0.7rem 0.5rem 0.3rem; }}
  /* En pantallas táctiles la barra de Plotly está siempre visible y tapa el título. */
  .modebar-container {{ display: none; }}
}}
</style>
""",
        unsafe_allow_html=True,
    )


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


@st.cache_data
def manifiesto() -> dict:
    ruta = DATOS / "manifiesto.json"
    return json.loads(ruta.read_text(encoding="utf-8")) if ruta.exists() else {}


def estilo_figura(fig: go.Figure, alto: int | None = None) -> go.Figure:
    """Aplica la plantilla común a una figura (fondo transparente, Inter, rejilla tenue)."""
    fig.update_layout(template="worlds_nexus")
    if alto:
        fig.update_layout(height=alto)
    return fig


def pintar(fig: go.Figure, clave: str) -> None:
    st.plotly_chart(fig, width="stretch", theme=None, config=CONFIG_PLOTLY, key=clave)


def tarjeta(clave: str):
    """Contenedor con el estilo de tarjeta (borde dorado tenue, degradado sutil)."""
    return st.container(key=f"tarjeta_{clave}")


def sin_datos(que: str) -> None:
    st.info(
        f"No hay {que} con los filtros actuales. Amplía la selección en la barra lateral.",
        icon=":material/filter_alt_off:",
    )


def barras_wilson(df: pd.DataFrame, etiqueta: str, titulo: str, extra_hover: dict[str, str]):
    """Barras horizontales de winrate con el intervalo de Wilson (95 %) como barra de error."""
    df = df.sort_values("wilson_inf")
    custom = df[["partidas", "wilson_inf", "wilson_sup", *extra_hover]].to_numpy()
    plantilla_hover = (
        "<b>%{y}</b><br>Winrate: %{x:.1%}<br>IC 95 % (Wilson): %{customdata[1]:.1%} – "
        "%{customdata[2]:.1%}<br>Partidas: %{customdata[0]}"
    )
    for i, nombre in enumerate(extra_hover.values(), start=3):
        plantilla_hover += f"<br>{nombre}: %{{customdata[{i}]}}"
    fig = go.Figure(
        go.Bar(
            x=df["winrate"],
            y=df[etiqueta],
            orientation="h",
            marker=dict(color=MARCA_SECUNDARIA, line=dict(color=MARCA, width=1), cornerradius=4),
            text=df["winrate"],
            texttemplate="%{x:.0%}",
            textposition="inside",
            insidetextanchor="start",
            textfont=dict(color=TEXTO, size=12),
            error_x=dict(
                type="data",
                symmetric=False,
                array=df["wilson_sup"] - df["winrate"],
                arrayminus=df["winrate"] - df["wilson_inf"],
                color=DORADO_CLARO,
                thickness=1.6,
                width=4,
            ),
            customdata=custom,
            hovertemplate=plantilla_hover + "<extra></extra>",
        )
    )
    fig.update_layout(
        title=titulo,
        xaxis=dict(tickformat=".0%", range=[0, 1], title="Winrate (línea fina: IC 95 % de Wilson)"),
        yaxis_title=None,
        bargap=0.28,
    )
    return estilo_figura(fig, max(320, 28 * len(df) + 100))


def tabla(df: pd.DataFrame, clave: str) -> None:
    with st.expander("Ver datos (tabla)"):
        st.dataframe(df, width="stretch", hide_index=True, key=clave)


aplicar_estilo()
d = cargar()
anios = sorted(d["dim_anio"]["anio"].tolist())
man = manifiesto()
roles = d["dim_rol"].sort_values("orden")
nombre_rol = roles.set_index("rol")["nombre_rol"].to_dict()
regiones_todas = sorted(d["mart_equipo_anio"]["region"].dropna().unique())

# ---------------------------------------------------------------- Cabecera
st.markdown(
    """
<div class="wn-cabecera">
  <p class="wn-antetitulo">Worlds Main Event · capa Gold</p>
  <h1>Worlds Nexus</h1>
  <p class="wn-subtitulo">Estadísticas de los Worlds de League of Legends, 2020–2026</p>
</div>
""",
    unsafe_allow_html=True,
)
with st.expander("Sobre los datos y la metodología"):
    st.markdown(
        f"""
- **Origen:** marts Gold (`{man.get("origen", "spark_catalog.wn_gold")}`), exportados a CSV el
  {man.get("fecha_exportacion_utc", "n/d")} UTC con `scripts/exportar_gold.py`. El panel lee esa
  instantánea, no las tablas Delta en vivo.
- **Datos:** tablas agregadas de Oracle's Elixir (Worlds Main Event 2020–2026), por equipo y por
  campeón. No hay datos por partida ni por jugador.
- **Winrate con intervalo de Wilson al 95 %:** con pocas partidas el intervalo es ancho. Los
  rankings se ordenan por el límite inferior del intervalo, que penaliza las muestras pequeñas.
- **Campeones:** las victorias son estimadas (partidas × porcentaje de victorias redondeado del
  CSV de origen), así que su intervalo de Wilson es aproximado.
- **Filtros:** los de la barra lateral se aplican a todas las pestañas donde tienen sentido. Los
  indicadores del Resumen cubren siempre las 7 ediciones.
"""
    )

# ---------------------------------------------------------------- Filtros globales
with st.sidebar:
    st.header("Filtros")
    anio = st.selectbox("Año", anios, index=len(anios) - 1, key="f_anio")
    regiones = st.multiselect("Región", regiones_todas, default=regiones_todas, key="f_region")
    rol = st.selectbox(
        "Rol",
        ["Todos", *roles["rol"].tolist()],
        key="f_rol",
        format_func=lambda r: "Todos" if r == "Todos" else nombre_rol[r],
    )
    min_p = st.slider("Partidas mínimas (winrate de campeones)", 1, 20, 5, key="f_min_p")
    st.caption(
        "**Año:** Equipos, Campeones, Roles y Regiones. **Región:** Equipos y Regiones. "
        "**Rol:** Campeones y Roles. Los indicadores del Resumen no se filtran."
    )

t_res, t_eq, t_ca, t_rol, t_reg = st.tabs(["Resumen", "Equipos", "Campeones", "Roles", "Regiones"])

# ---------------------------------------------------------------- Resumen
with t_res:
    da = d["dim_anio"]
    kpis = [
        ("◆", len(da), "Ediciones"),
        ("⚔︎", int(da["num_partidas"].sum()), "Partidas (Main Event)"),
        ("⬢", d["dim_equipo"]["equipo"].nunique(), "Equipos distintos"),
        ("✦", d["mart_campeon_anio"]["campeon"].nunique(), "Campeones distintos"),
    ]
    st.markdown(
        '<div class="wn-kpis" role="list">'
        + "".join(
            f'<div class="wn-kpi" role="listitem"><span class="wn-kpi-icono" aria-hidden="true">'
            f'{icono}</span><span class="wn-kpi-valor">{valor}</span>'
            f'<span class="wn-kpi-etiqueta">{etiqueta}</span></div>'
            for icono, valor, etiqueta in kpis
        )
        + "</div>",
        unsafe_allow_html=True,
    )
    i1, i2 = st.columns(2, gap="medium")
    with i1, tarjeta("res_partidas"):
        fig = go.Figure(
            go.Bar(
                x=da["anio"].astype(str),
                y=da["num_partidas"],
                text=da["num_partidas"],
                textposition="outside",
                cliponaxis=False,
                marker=dict(
                    color=[MARCA if a == anio else MARCA_SECUNDARIA for a in da["anio"]],
                    line=dict(color=MARCA, width=1),
                    cornerradius=4,
                ),
                hovertemplate="<b>%{x}</b><br>Partidas: %{y}<extra></extra>",
            )
        )
        fig.update_layout(
            title=f"Partidas por edición (resaltado: {anio})",
            xaxis=dict(type="category", title="Año"),
            yaxis=dict(title="Partidas", rangemode="tozero"),
        )
        pintar(estilo_figura(fig, 380), "graf_res_partidas")
    with i2, tarjeta("res_campeones"):
        fig = go.Figure(
            go.Scatter(
                x=da["anio"].astype(str),
                y=da["num_campeones_distintos"],
                mode="lines+markers+text",
                text=da["num_campeones_distintos"],
                textposition="top center",
                line=dict(color=CIAN, width=2),
                marker=dict(size=9, color=CIAN, line=dict(color=FONDO, width=2)),
                hovertemplate="<b>%{x}</b><br>Campeones distintos: %{y}<extra></extra>",
            )
        )
        fig.update_layout(
            title="Campeones distintos jugados por edición",
            xaxis=dict(type="category", title="Año"),
            yaxis=dict(title="Campeones distintos", rangemode="tozero"),
        )
        pintar(estilo_figura(fig, 380), "graf_res_campeones")
    tabla(da, "tabla_resumen")

# ---------------------------------------------------------------- Equipos
with t_eq:
    me = d["mart_equipo_anio"]
    sel = me[(me["anio"] == anio) & (me["region"].isin(regiones))]
    if sel.empty:
        sin_datos(f"equipos en {anio}")
    else:
        with tarjeta("eq_ranking"):
            pintar(
                barras_wilson(
                    sel,
                    "equipo",
                    f"Winrate por equipo — {anio}",
                    {"region": "Región", "ranking_winrate_anio": "Puesto por winrate"},
                ),
                "graf_eq_ranking",
            )
            st.markdown(
                '<p class="wn-nota">Ordenado por el límite inferior del intervalo de Wilson al '
                "95 %: un equipo con pocas partidas no sube por una racha corta.</p>",
                unsafe_allow_html=True,
            )
        with tarjeta("eq_oro"):
            fig = go.Figure(
                go.Scatter(
                    x=sel["dif_oro_15"],
                    y=sel["winrate"],
                    mode="markers",
                    marker=dict(color=MARCA, size=12, opacity=0.9, line=dict(color=FONDO, width=2)),
                    customdata=sel[["equipo", "region", "partidas"]].to_numpy(),
                    hovertemplate=(
                        "<b>%{customdata[0]}</b> (%{customdata[1]})<br>"
                        "Diferencia de oro a los 15 min: %{x:+,.0f} de oro<br>"
                        "Winrate: %{y:.1%}<br>Partidas: %{customdata[2]}<extra></extra>"
                    ),
                )
            )
            fig.update_layout(
                title=f"Diferencia de oro al minuto 15 frente al winrate — {anio}",
                xaxis=dict(title="Diferencia media de oro a los 15 minutos (oro)"),
                yaxis=dict(title="Winrate", tickformat=".0%"),
            )
            pintar(estilo_figura(fig, 420), "graf_eq_oro")
        tabla(sel, "tabla_equipos")

# ---------------------------------------------------------------- Campeones
with t_ca:
    mc = d["mart_campeon_anio"]
    sel = mc[mc["anio"] == anio]
    if rol != "Todos":
        sel = sel[sel["rol"] == rol]
    if sel.empty:
        sin_datos(f"campeones en {anio}")
    else:
        # El mart tiene grano (anio, campeon, rol); la presencia y el % de ban son del campeón y
        # se repiten en cada rol: se agrega por campeón para no apilar la misma presencia dos veces.
        por_campeon = sel.groupby("campeon", as_index=False).agg(
            pct_presencia=("pct_presencia", "max"),
            pct_ban=("pct_ban", "max"),
            partidas=("partidas", "sum"),
            roles=("rol", lambda s: ", ".join(sorted(s))),
        )
        top = por_campeon.nlargest(15, "pct_presencia").sort_values("pct_presencia")
        with tarjeta("ca_presencia"):
            fig = go.Figure(
                go.Bar(
                    x=top["pct_presencia"],
                    y=top["campeon"],
                    orientation="h",
                    marker=dict(color=CIAN, cornerradius=4),
                    texttemplate="%{x:.0%}",
                    textposition="outside",
                    cliponaxis=False,
                    textfont=dict(color=TEXTO, size=12),
                    customdata=top[["roles", "partidas", "pct_ban"]].to_numpy(),
                    hovertemplate=(
                        "<b>%{y}</b><br>Presencia (picks + bans): %{x:.1%}<br>"
                        "Bans: %{customdata[2]:.1%}<br>Partidas jugadas: %{customdata[1]}<br>"
                        "Roles: %{customdata[0]}<extra></extra>"
                    ),
                )
            )
            fig.update_layout(
                title=f"Top 15 por presencia (picks + bans) — {anio}",
                xaxis=dict(tickformat=".0%", title="Presencia en las partidas", range=[0, 1.08]),
                yaxis_title=None,
                bargap=0.28,
            )
            pintar(estilo_figura(fig, 540), "graf_ca_presencia")
        con_pick = sel[sel["partidas"] >= min_p].assign(
            campeon_rol=lambda x: x["campeon"] + " (" + x["rol"].map(nombre_rol) + ")"
        )
        with tarjeta("ca_winrate"):
            st.markdown(
                '<div class="wn-aviso"><strong>Intervalo aproximado.</strong> Las victorias de '
                "cada campeón se estiman a partir de un porcentaje de victorias redondeado del "
                "CSV de origen (partidas × winrate), así que su intervalo de Wilson es "
                "aproximado.</div>",
                unsafe_allow_html=True,
            )
            if con_pick.empty:
                sin_datos(f"campeones con al menos {min_p} partidas")
            else:
                pintar(
                    barras_wilson(
                        con_pick,
                        "campeon_rol",
                        f"Winrate por campeón y rol, ≥ {min_p} partidas — {anio}",
                        {},
                    ),
                    "graf_ca_winrate",
                )
                st.markdown(
                    '<p class="wn-nota">Ordenado por el límite inferior del intervalo de '
                    "Wilson al 95 %.</p>",
                    unsafe_allow_html=True,
                )
        tabla(sel, "tabla_campeones")

# ---------------------------------------------------------------- Roles
with t_rol:
    mr = d["mart_rol_anio"].merge(d["dim_rol"], on="rol")
    mr = mr[mr["rol"] != "ninguna"].sort_values(["orden", "anio"])
    if rol != "Todos":
        mr = mr[mr["rol"] == rol]
    if mr.empty:
        sin_datos(f"partidas del rol «{nombre_rol.get(rol, rol)}»")
    else:
        orden_roles = [r for r in ROLES_COLOR if r in set(mr["nombre_rol"])]
        i1, i2 = st.columns(2, gap="medium")
        for col, y, titulo, fmt, hover in [
            (
                i1,
                "concentracion_top3",
                "Concentración: % de picks de los 3 campeones más jugados",
                ".0%",
                "%{y:.1%} de los picks",
            ),
            (i2, "kda_ponderado", "KDA medio ponderado por partidas", ".1f", "KDA %{y:.2f}"),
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
            fig.update_traces(
                line=dict(width=2),
                marker=dict(size=8, line=dict(color=FONDO, width=1.5)),
                hovertemplate="<b>%{fullData.name}</b> · %{x}<br>" + hover + "<extra></extra>",
            )
            fig.update_layout(xaxis=dict(type="category"), yaxis=dict(tickformat=fmt))
            with col, tarjeta(f"rol_{y}"):
                pintar(estilo_figura(fig, 400), f"graf_rol_{y}")
        tabla(
            mr[["anio", "nombre_rol", "concentracion_top3", "kda_ponderado", "partidas_rol"]],
            "tabla_roles_series",
        )
        sel = mr[mr["anio"] == anio][
            [
                "nombre_rol",
                "campeon_mas_jugado",
                "partidas_campeon_mas_jugado",
                "winrate_campeon_mas_jugado",
                "wilson_inf",
                "wilson_sup",
                "campeones_distintos",
            ]
        ].rename(
            columns={
                "nombre_rol": "Rol",
                "campeon_mas_jugado": "Campeón más jugado",
                "partidas_campeon_mas_jugado": "Partidas",
                "winrate_campeon_mas_jugado": "Winrate",
                "wilson_inf": "IC 95 % inf.",
                "wilson_sup": "IC 95 % sup.",
                "campeones_distintos": "Campeones distintos",
            }
        )
        st.subheader(f"Campeón más jugado por rol — {anio}")
        if sel.empty:
            sin_datos(f"datos de roles en {anio}")
        else:
            st.dataframe(
                sel,
                width="stretch",
                hide_index=True,
                key="tabla_roles",
                column_config={
                    c: st.column_config.NumberColumn(format="percent")
                    for c in ["Winrate", "IC 95 % inf.", "IC 95 % sup."]
                },
            )

# ---------------------------------------------------------------- Regiones
with t_reg:
    mg = d["mart_region_anio"]
    mg = mg[mg["region"].isin(regiones)]
    if mg.empty:
        sin_datos("regiones")
    else:
        piv = mg.pivot(index="region", columns="anio", values="winrate")
        with tarjeta("reg_mapa"):
            fig = go.Figure(
                go.Heatmap(
                    z=piv.values,
                    x=[str(c) for c in piv.columns],
                    y=piv.index,
                    colorscale=SECUENCIAL,
                    zmin=0,
                    zmax=1,
                    xgap=3,
                    ygap=3,
                    colorbar=dict(
                        title=dict(text="Winrate", font=dict(color=TEXTO_SUAVE)),
                        tickformat=".0%",
                        tickfont=dict(color=TEXTO_SUAVE),
                        outlinewidth=0,
                        thickness=12,
                    ),
                    hovertemplate="<b>%{y}</b> · %{x}<br>Winrate: %{z:.1%}<extra></extra>",
                )
            )
            # Etiqueta de cada celda sobre una pastilla oscura semiopaca: el texto claro mantiene
            # un contraste AA (≥ 4,5:1) sea cual sea el color de la celda.
            for region, fila in piv.iterrows():
                for col_anio, valor in fila.items():
                    if pd.notna(valor):
                        fig.add_annotation(
                            x=str(col_anio),
                            y=region,
                            text=f"{valor:.0%}",
                            showarrow=False,
                            font=dict(size=12, color=TEXTO),
                            bgcolor="rgba(10, 20, 40, 0.78)",
                            borderpad=2,
                        )
            fig.update_layout(
                title="Winrate por región y año (vacío = la región no participó)",
                xaxis=dict(showgrid=False, side="top"),
                yaxis=dict(showgrid=False, autorange="reversed"),
            )
            pintar(estilo_figura(fig, max(360, 34 * len(piv) + 120)), "graf_reg_mapa")
        sel = mg[mg["anio"] == anio]
        if sel.empty:
            sin_datos(f"regiones en {anio}")
        else:
            with tarjeta("reg_barras"):
                pintar(
                    barras_wilson(
                        sel,
                        "region",
                        f"Winrate por región — {anio}",
                        {"equipos": "Equipos", "mejor_equipo": "Mejor equipo"},
                    ),
                    "graf_reg_barras",
                )
                st.markdown(
                    '<p class="wn-nota">Ordenado por el límite inferior del intervalo de '
                    "Wilson al 95 %.</p>",
                    unsafe_allow_html=True,
                )
            tabla(sel, "tabla_regiones")

st.markdown(
    '<div class="wn-pie">Proyecto académico no afiliado a Riot Games. Datos: Oracle\'s Elixir, '
    "Worlds Main Event 2020–2026, capa Gold.</div>",
    unsafe_allow_html=True,
)
