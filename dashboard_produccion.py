"""
Dashboard de Producción Industrial
caso3_produccion_dataset.csv — 2024
Ejecutar: streamlit run dashboard_produccion.py
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
import warnings
warnings.filterwarnings("ignore")

# ──────────────────────────────────────────────
# CONFIGURACIÓN DE PÁGINA
# ──────────────────────────────────────────────
st.set_page_config(
    page_title="Dashboard Producción Industrial",
    page_icon="🏭",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ──────────────────────────────────────────────
# CSS PERSONALIZADO (tema oscuro)
# ──────────────────────────────────────────────
st.markdown("""
<style>
    /* Fondo general */
    .stApp { background-color: #0f1117; }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background-color: #1a1d2e;
    }

    /* Títulos */
    h1, h2, h3 { color: #00B4D8 !important; }

    /* Métricas */
    div[data-testid="metric-container"] {
        background-color: #1a1d2e;
        border-left: 4px solid #00B4D8;
        border-radius: 10px;
        padding: 14px 18px;
    }
    div[data-testid="metric-container"] label {
        color: #aaa !important;
        font-size: 13px !important;
    }
    div[data-testid="metric-container"] div {
        color: #ffffff !important;
        font-size: 1.6rem !important;
        font-weight: 700 !important;
    }

    /* Separador */
    hr { border-color: #2a2d3e; }

    /* Tablas */
    .stDataFrame { background-color: #1a1d2e; }
</style>
""", unsafe_allow_html=True)

# ──────────────────────────────────────────────
# CARGA Y PREPARACIÓN DE DATOS
# ──────────────────────────────────────────────
@st.cache_data
def cargar_datos():
    df = pd.read_csv("caso3_produccion_dataset.csv")
    df["fecha_produccion"] = pd.to_datetime(df["fecha_produccion"])
    df["mes"]         = df["fecha_produccion"].dt.month
    df["mes_nombre"]  = df["fecha_produccion"].dt.strftime("%b")
    df["trimestre"]   = df["fecha_produccion"].dt.quarter.apply(lambda q: f"Q{q}")
    df["año_mes"]     = df["fecha_produccion"].dt.to_period("M").astype(str)
    return df

df = cargar_datos()

# Paleta
COLORES_LINEA  = {"Línea A": "#00B4D8", "Línea B": "#90E0EF",
                  "Línea C": "#0077B6", "Línea D": "#48CAE4"}
COLORES_TURNO  = {"Mañana": "#F4A261", "Tarde": "#E76F51", "Noche": "#264653"}
ALERTA         = "#E76F51"
EXITO          = "#2a9d8f"
PRIMARIO       = "#00B4D8"
TEMPLATE       = "plotly_dark"
MESES_ORDEN    = ["Jan","Feb","Mar","Apr","May","Jun",
                  "Jul","Aug","Sep","Oct","Nov","Dec"]

# ──────────────────────────────────────────────
# SIDEBAR — FILTROS
# ──────────────────────────────────────────────
with st.sidebar:
    st.title("🏭 Producción 2024")
    st.markdown("---")
    st.subheader("🔎 Filtros")

    lineas_sel = st.multiselect(
        "Línea de producción",
        options=sorted(df["linea_produccion"].unique()),
        default=sorted(df["linea_produccion"].unique()),
    )
    turnos_sel = st.multiselect(
        "Turno",
        options=sorted(df["turno"].unique()),
        default=sorted(df["turno"].unique()),
    )
    productos_sel = st.multiselect(
        "Producto",
        options=sorted(df["producto"].unique()),
        default=sorted(df["producto"].unique()),
    )
    trimestres_sel = st.multiselect(
        "Trimestre",
        options=["Q1","Q2","Q3","Q4"],
        default=["Q1","Q2","Q3","Q4"],
    )

    st.markdown("---")
    st.caption("Dashboard · caso3_produccion_dataset.csv")

# ──────────────────────────────────────────────
# APLICAR FILTROS
# ──────────────────────────────────────────────
dff = df.copy()
if lineas_sel:
    dff = dff[dff["linea_produccion"].isin(lineas_sel)]
if turnos_sel:
    dff = dff[dff["turno"].isin(turnos_sel)]
if productos_sel:
    dff = dff[dff["producto"].isin(productos_sel)]
if trimestres_sel:
    dff = dff[dff["trimestre"].isin(trimestres_sel)]

# ──────────────────────────────────────────────
# TÍTULO PRINCIPAL
# ──────────────────────────────────────────────
st.markdown("# 🏭 Dashboard de Producción Industrial")
st.markdown("Análisis de órdenes de producción — **2024**")
st.markdown("---")

# ──────────────────────────────────────────────
# KPIs
# ──────────────────────────────────────────────
total_prod    = int(dff["unidades_producidas"].sum())
total_plan    = int(dff["unidades_planificadas"].sum())
efic_prom     = round(dff["eficiencia_pct"].mean(), 1)
defectos_prom = round(dff["tasa_defectos_pct"].mean(), 2)
costo_total   = dff["costo_produccion_cop"].sum()
criticos      = int((dff["eficiencia_pct"] < 60).sum())

k1, k2, k3, k4, k5, k6 = st.columns(6)
k1.metric("📦 Unidades Producidas",  f"{total_prod:,}")
k2.metric("📋 Planificadas",          f"{total_plan:,}")
k3.metric("✅ Eficiencia Promedio",   f"{efic_prom}%")
k4.metric("⚠️ Tasa de Defectos",      f"{defectos_prom}%")
k5.metric("💰 Costo Total (M COP)",   f"${costo_total/1e6:.1f}M")
k6.metric("🚨 Órdenes Críticas",      str(criticos))

st.markdown("---")

# ──────────────────────────────────────────────
# FILA 1: Producción total | Eficiencia mensual
# ──────────────────────────────────────────────
col1, col2 = st.columns(2)

with col1:
    st.subheader("📦 Producción Total por Línea")
    g1 = dff.groupby("linea_produccion").agg(
        producidas  =("unidades_producidas",  "sum"),
        defectuosas =("unidades_defectuosas", "sum"),
    ).reset_index()
    g1["buenas"] = g1["producidas"] - g1["defectuosas"]

    fig1 = go.Figure()
    fig1.add_bar(x=g1["linea_produccion"], y=g1["buenas"],
                 name="Buenas",      marker_color=EXITO)
    fig1.add_bar(x=g1["linea_produccion"], y=g1["defectuosas"],
                 name="Defectuosas", marker_color=ALERTA)
    fig1.update_layout(barmode="stack", template=TEMPLATE,
                       height=380, margin=dict(t=20,b=40,l=40,r=20),
                       legend=dict(orientation="h", y=1.1))
    st.plotly_chart(fig1, use_container_width=True)

with col2:
    st.subheader("📈 Eficiencia Mensual Promedio")
    g2 = (dff.groupby(["mes","mes_nombre"])["eficiencia_pct"]
            .mean().reset_index().sort_values("mes"))

    fig2 = go.Figure()
    fig2.add_scatter(x=g2["mes_nombre"], y=g2["eficiencia_pct"],
                     mode="lines+markers",
                     line=dict(color=PRIMARIO, width=2.5),
                     marker=dict(size=8), name="Eficiencia %")
    fig2.add_hline(y=80, line_dash="dot", line_color=ALERTA,
                   annotation_text="Meta 80%")
    fig2.update_layout(
        template=TEMPLATE, height=380,
        margin=dict(t=20,b=40,l=40,r=20),
        xaxis=dict(categoryorder="array", categoryarray=MESES_ORDEN),
        yaxis=dict(range=[0,110])
    )
    st.plotly_chart(fig2, use_container_width=True)

# ──────────────────────────────────────────────
# FILA 2: Distribución producto | Defectos
# ──────────────────────────────────────────────
col3, col4 = st.columns(2)

with col3:
    st.subheader("🔩 Distribución por Producto")
    g3 = dff.groupby("producto")["unidades_producidas"].sum().reset_index()
    fig3 = px.pie(g3, values="unidades_producidas", names="producto",
                  hole=0.45,
                  color_discrete_sequence=px.colors.sequential.Teal)
    fig3.update_traces(textposition="inside", textinfo="percent+label")
    fig3.update_layout(template=TEMPLATE, height=380,
                       margin=dict(t=20,b=20,l=20,r=20))
    st.plotly_chart(fig3, use_container_width=True)

with col4:
    st.subheader("⚠️ Tasa de Defectos por Producto")
    g4 = (dff.groupby("producto")["tasa_defectos_pct"]
            .mean().reset_index()
            .sort_values("tasa_defectos_pct", ascending=True))
    colores_def = [ALERTA if v > 5 else EXITO for v in g4["tasa_defectos_pct"]]

    fig4 = go.Figure(go.Bar(
        x=g4["tasa_defectos_pct"], y=g4["producto"],
        orientation="h", marker_color=colores_def,
        text=g4["tasa_defectos_pct"].round(2), textposition="outside",
    ))
    fig4.update_layout(template=TEMPLATE, height=380,
                       margin=dict(t=20,b=40,l=40,r=40),
                       xaxis_title="Tasa defectos (%)")
    st.plotly_chart(fig4, use_container_width=True)

# ──────────────────────────────────────────────
# FILA 3: Scatter costo | Turno / Trimestre
# ──────────────────────────────────────────────
col5, col6 = st.columns(2)

with col5:
    st.subheader("💰 Costo vs Unidades Producidas")
    fig5 = px.scatter(
        dff, x="unidades_producidas", y="costo_produccion_cop",
        color="linea_produccion",
        color_discrete_map=COLORES_LINEA,
        size="eficiencia_pct",
        hover_data=["producto","turno","eficiencia_pct","id_orden"],
        opacity=0.8,
    )
    fig5.update_layout(template=TEMPLATE, height=380,
                       margin=dict(t=20,b=40,l=40,r=20),
                       legend=dict(orientation="h", y=1.1))
    st.plotly_chart(fig5, use_container_width=True)

with col6:
    st.subheader("🕐 Producción por Turno y Trimestre")
    g6 = dff.groupby(["trimestre","turno"])["unidades_producidas"].sum().reset_index()
    fig6 = px.bar(g6, x="trimestre", y="unidades_producidas",
                  color="turno", barmode="group",
                  color_discrete_map=COLORES_TURNO,
                  category_orders={"trimestre":["Q1","Q2","Q3","Q4"]})
    fig6.update_layout(template=TEMPLATE, height=380,
                       margin=dict(t=20,b=40,l=40,r=20),
                       legend=dict(orientation="h", y=1.1))
    st.plotly_chart(fig6, use_container_width=True)

# ──────────────────────────────────────────────
# TABLA CRÍTICOS
# ──────────────────────────────────────────────
st.markdown("---")
st.subheader("🚨 Órdenes con Eficiencia Crítica (< 60%)")

criticos_df = (dff[dff["eficiencia_pct"] < 60]
               [["id_orden","fecha_produccion","linea_produccion",
                 "producto","turno","maquina",
                 "eficiencia_pct","tasa_defectos_pct","causa_paro"]]
               .sort_values("eficiencia_pct")
               .reset_index(drop=True))

if criticos_df.empty:
    st.success("✅ No hay órdenes críticas con los filtros actuales.")
else:
    st.error(f"Se encontraron **{len(criticos_df)}** órdenes con eficiencia crítica.")
    st.dataframe(
        criticos_df.style
            .background_gradient(subset=["eficiencia_pct"],    cmap="RdYlGn")
            .background_gradient(subset=["tasa_defectos_pct"], cmap="RdYlGn_r")
            .format({"eficiencia_pct": "{:.1f}%",
                     "tasa_defectos_pct": "{:.2f}%"}),
        use_container_width=True,
        height=320,
    )

# ──────────────────────────────────────────────
# PIE DE PÁGINA
# ──────────────────────────────────────────────
st.markdown("---")
st.caption("Dashboard de Producción Industrial 2024 · Streamlit + Plotly")
