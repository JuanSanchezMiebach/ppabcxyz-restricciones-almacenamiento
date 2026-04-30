from io import BytesIO
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from pp_engine import compute_results, excel_bytes, intify, read_excel_sheets

APP_DIR = Path(__file__).resolve().parent
DATA_DIR = APP_DIR / "data"
PLANTILLA_PATH = DATA_DIR / "Plantilla_PP_Restricciones_ABCXYZ_v7.xlsx"
DEMO_PATH = DATA_DIR / "Demo_PP_Restricciones_ABCXYZ_v7.xlsx"

st.set_page_config(
    page_title="Restricciones PP ABCXYZ",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded",
)

CSS = """
<style>
.block-container {padding-top: 1.4rem; padding-bottom: 2rem;}
.metric-card {background: #f8fafc; border: 1px solid #e5e7eb; border-radius: 14px; padding: 14px;}
.small-note {color: #475569; font-size: 0.92rem;}
div[data-testid="stMetricValue"] {font-size: 1.65rem;}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


def fmt_int(value):
    try:
        return f"{int(round(float(value))):,}".replace(",", ".")
    except Exception:
        return "0"


def show_df(df: pd.DataFrame, height: int = 420):
    if df is None or df.empty:
        st.info("No hay registros para mostrar con el filtro actual.")
        return
    st.dataframe(intify(df), use_container_width=True, hide_index=True, height=height)


def download_file(path: Path, label: str, name: str):
    if path.exists():
        st.download_button(label, data=path.read_bytes(), file_name=name, mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", use_container_width=True)
    else:
        st.warning(f"No se encontró {name}.")


def build_global_chart(global_mes: pd.DataFrame):
    data = global_mes.copy()
    if data.empty:
        return None
    fig = px.bar(
        data,
        x="Mes",
        y="Ocupacion_Global_PP",
        text="Ocupacion_Global_PP",
        hover_data={
            "Ocupacion_Global_PP": ":,.0f",
            "Capacidad_Global_PP": ":,.0f",
            "Disponible_Global_PP": ":,.0f",
            "Utilizacion_Global_Pct": ":.0f",
        },
        title="Ocupación global requerida por mes (PP)",
    )
    fig.add_scatter(x=data["Mes"], y=data["Capacidad_Global_PP"], mode="lines+markers", name="Capacidad global PP")
    fig.update_traces(texttemplate="%{text:.0f}", selector=dict(type="bar"))
    fig.update_layout(yaxis_title="PP", xaxis_title="Mes", legend_title_text="", margin=dict(l=20, r=20, t=55, b=20))
    return fig


def build_site_heatmap(site_occ: pd.DataFrame):
    data = site_occ.copy()
    if data.empty:
        return None
    pivot = data.pivot_table(index="Site", columns="Mes", values="Utilizacion_Site_Pct", aggfunc="sum", fill_value=0)
    fig = px.imshow(
        pivot,
        text_auto=True,
        aspect="auto",
        labels=dict(x="Mes", y="Site", color="Utilización %"),
        title="Mapa de utilización por site y mes",
    )
    fig.update_layout(margin=dict(l=20, r=20, t=55, b=20))
    return fig


def build_site_bar(site_occ: pd.DataFrame, selected_month: str):
    data = site_occ[site_occ["Mes"] == selected_month].copy()
    if data.empty:
        return None
    fig = px.bar(
        data.sort_values("Ocupacion_Site_PP", ascending=False),
        x="Site",
        y="Ocupacion_Site_PP",
        text="Ocupacion_Site_PP",
        hover_data={"Capacidad_Disponible_PP": ":,.0f", "Disponible_Site_PP": ":,.0f", "Exceso_Site_PP": ":,.0f", "Utilizacion_Site_Pct": ":.0f"},
        title=f"Ocupación por site - {selected_month}",
    )
    fig.add_scatter(x=data["Site"], y=data["Capacidad_Disponible_PP"], mode="markers+lines", name="Capacidad PP")
    fig.update_traces(texttemplate="%{text:.0f}", selector=dict(type="bar"))
    fig.update_layout(yaxis_title="PP", xaxis_title="Site", legend_title_text="", margin=dict(l=20, r=20, t=55, b=20))
    return fig


def filter_panel(results, prefix="main"):
    months = list(results["global_mes"].sort_values("Mes_Orden")["Mes"].unique())
    sites = ["Todos"] + list(results["ocupacion_site_mes"]["Site"].dropna().astype(str).unique())
    abc = ["Todos"] + sorted(list(results["detalle_sku_mes"]["ABCXYZ"].dropna().astype(str).unique()))
    c1, c2, c3 = st.columns(3)
    with c1:
        month = st.selectbox("Mes", ["Todos"] + months, key=f"{prefix}_mes")
    with c2:
        site = st.selectbox("Site", sites, key=f"{prefix}_site")
    with c3:
        abcxyz = st.selectbox("ABCXYZ", abc, key=f"{prefix}_abcxyz")
    return month, site, abcxyz


def apply_filters(df: pd.DataFrame, month: str, site: str, abcxyz: str) -> pd.DataFrame:
    out = df.copy()
    if month != "Todos" and "Mes" in out.columns:
        out = out[out["Mes"] == month]
    if site != "Todos" and "Site" in out.columns:
        out = out[out["Site"] == site]
    if abcxyz != "Todos" and "ABCXYZ" in out.columns:
        out = out[out["ABCXYZ"] == abcxyz]
    return out


def load_base_file(uploaded):
    if uploaded is not None:
        return read_excel_sheets(uploaded)
    if DEMO_PATH.exists():
        return read_excel_sheets(DEMO_PATH)
    raise FileNotFoundError("No hay archivo demo disponible. Carga un Excel de entrada.")


st.title("📦 Herramienta de restricciones de almacenamiento PP por SKU, site y mes")
st.markdown(
    "La herramienta estima las **PP teóricas asignadas por SKU** desde el histórico y valida restricciones usando el **criterio Opción 1 por defecto**: inventario inicial + entradas de producción - forecast. Todos los valores operativos se redondean hacia arriba y se muestran como enteros."
)

with st.sidebar:
    st.header("1. Archivo base")
    uploaded_file = st.file_uploader("Cargar Excel de entrada", type=["xlsx"], accept_multiple_files=False)
    st.caption("Estructura requerida: 01_Parametros, 02_SKUs, 03_Historico, 04_Forecast, 05_Inv_Entradas.")
    st.header("2. Parámetros de cálculo")
    horizon = st.slider("Horizonte forecast", min_value=1, max_value=24, value=12, step=1)
    st.info("Criterio activo por defecto: Opción 1 = Inventario inicial PP + Entradas PP - Forecast PP. El forecast se trata como salida.")
    use_reassignments = st.toggle("Usar reasignaciones SKU-mes-site", value=True)
    st.header("3. Plantillas")
    download_file(PLANTILLA_PATH, "Descargar plantilla simple", "Plantilla_PP_Restricciones_ABCXYZ_v7.xlsx")
    download_file(DEMO_PATH, "Descargar demo Escuintla", "Demo_PP_Restricciones_ABCXYZ_v7.xlsx")

try:
    sheets = load_base_file(uploaded_file)
    overrides = st.session_state.get("overrides_v7") if use_reassignments else None
    results = compute_results(sheets, overrides=overrides, horizon_override=horizon)
except Exception as exc:
    st.error("No fue posible calcular la herramienta. Revisa la estructura del Excel de entrada.")
    st.exception(exc)
    st.stop()

params = results["params"]
global_mes = results["global_mes"]
site_occ = results["ocupacion_site_mes"]
detail = results["detalle_sku_mes"]
restr_sku = results["restricciones_sku"]
restr_site = results["restricciones_site"]

k1, k2, k3, k4, k5 = st.columns(5)
max_global = int(global_mes["Utilizacion_Global_Pct"].max()) if not global_mes.empty else 0
exceso_global = int(global_mes["Exceso_Global_PP"].sum()) if not global_mes.empty else 0
exceso_sku = int(restr_sku["Exceso_SKU_PP"].sum()) if not restr_sku.empty else 0
sku_riesgo = int(restr_sku[["SKU", "Mes"]].drop_duplicates().shape[0]) if not restr_sku.empty else 0
site_riesgo = int(restr_site[["Site", "Mes"]].drop_duplicates().shape[0]) if not restr_site.empty else 0
k1.metric("Máx. utilización global", f"{max_global}%")
k2.metric("Exceso global PP", fmt_int(exceso_global))
k3.metric("Exceso SKU PP", fmt_int(exceso_sku))
k4.metric("SKU-mes con restricción", fmt_int(sku_riesgo))
k5.metric("Site-mes con restricción", fmt_int(site_riesgo))

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "Resumen ejecutivo", "Restricciones SKU", "Restricciones site", "Simular / reasignar", "Detalle cálculo", "Exportar"
])

with tab1:
    st.subheader("Lectura ejecutiva")
    c1, c2 = st.columns([1.2, 1])
    with c1:
        fig = build_global_chart(global_mes)
        if fig:
            st.plotly_chart(fig, use_container_width=True)
    with c2:
        fig2 = build_site_heatmap(site_occ)
        if fig2:
            st.plotly_chart(fig2, use_container_width=True)
    st.markdown("**Regla de restricción recomendada**")
    st.markdown(
        "La capacidad se evalúa con la **Opción 1 por defecto**: `Inventario inicial PP + Entradas PP - Forecast PP`. El forecast se considera salida, por lo tanto no debe sumarse a la ocupación. La herramienta conserva campos de inventario inicial, entradas y stock post-entradas como trazabilidad operativa."
    )
    show_df(global_mes, height=260)

with tab2:
    st.subheader("Restricciones por SKU y mes")
    month, site, abcxyz = filter_panel(results, prefix="restr_sku")
    filtered = apply_filters(restr_sku, month, site, abcxyz)
    if not filtered.empty:
        top = filtered.sort_values("Exceso_SKU_PP", ascending=False).head(20)
        fig = px.bar(top, x="SKU", y="Exceso_SKU_PP", text="Exceso_SKU_PP", color="Mes", title="Top excesos SKU-mes en PP")
        fig.update_traces(texttemplate="%{text:.0f}", selector=dict(type="bar"))
        fig.update_layout(yaxis_title="Exceso PP", xaxis_title="SKU", margin=dict(l=20, r=20, t=55, b=20))
        st.plotly_chart(fig, use_container_width=True)
    show_df(filtered, height=520)

with tab3:
    st.subheader("Restricciones y ocupación por site")
    months = list(global_mes.sort_values("Mes_Orden")["Mes"].unique())
    selected_month = st.selectbox("Mes para visualizar ocupación por site", months if months else [""], key="site_month")
    fig = build_site_bar(site_occ, selected_month)
    if fig:
        st.plotly_chart(fig, use_container_width=True)
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**Ocupación site-mes**")
        show_df(site_occ, height=420)
    with c2:
        st.markdown("**Restricciones site-mes**")
        show_df(restr_site, height=420)

with tab4:
    st.subheader("Simular reasignación de SKU-mes a otro site")
    st.markdown("Edita únicamente `Site_Destino` y, si aplica, `PP_Asignadas_Manual_Mes`. Luego presiona **Aplicar simulación**.")
    editor_base = results["editor"].copy()
    sites = list(results["sites"]["Site"].astype(str).unique())
    if not restr_sku.empty:
        default_editor = editor_base[editor_base["Exceso_SKU_PP"] > 0].copy()
    else:
        default_editor = editor_base.head(100).copy()
    edited = st.data_editor(
        default_editor,
        use_container_width=True,
        hide_index=True,
        height=500,
        disabled=["Mes", "SKU", "Descripcion", "ABCXYZ", "Site_Actual", "PP_Asignadas_Aplicadas", "Capacidad_Requerida_Criterio_PP", "Exceso_SKU_PP", "Disponible_Site_PP"],
        column_config={
            "Site_Destino": st.column_config.SelectboxColumn("Site_Destino", options=sites, required=True),
            "PP_Asignadas_Manual_Mes": st.column_config.NumberColumn("PP_Asignadas_Manual_Mes", min_value=0, step=1, format="%d"),
        },
        key="editor_reasignaciones_v7",
    )
    c1, c2 = st.columns([1, 1])
    with c1:
        if st.button("Aplicar simulación", type="primary", use_container_width=True):
            st.session_state["overrides_v7"] = edited[["Mes", "SKU", "Site_Destino", "PP_Asignadas_Manual_Mes"]].copy()
            st.success("Simulación aplicada. La herramienta recalculará con las nuevas asignaciones.")
            st.rerun()
    with c2:
        if st.button("Limpiar simulación", use_container_width=True):
            st.session_state.pop("overrides_v7", None)
            st.success("Simulación eliminada.")
            st.rerun()
    st.markdown("**Rebalanceo sugerido**")
    show_df(results["rebalanceo_sugerido"], height=320)

with tab5:
    st.subheader("Detalle del cálculo SKU-mes")
    month, site, abcxyz = filter_panel(results, prefix="detalle")
    filtered_detail = apply_filters(detail, month, site, abcxyz)
    cols_first = [
        "Mes", "SKU", "Descripcion", "ABCXYZ", "Site", "PP_Asignadas_Aplicadas", "Capacidad_Requerida_Criterio_PP", "Exceso_SKU_PP",
        "Inventario_Inicial_PP", "Entradas_PP", "Forecast_PP", "Stock_Post_Entradas_PP", "Inventario_Final_PP",
        "Opcion1_InvMasEntradasMenosForecast_PP"
    ]
    cols = [c for c in cols_first if c in filtered_detail.columns] + [c for c in filtered_detail.columns if c not in cols_first]
    show_df(filtered_detail[cols], height=560)
    st.markdown("**PP asignadas teóricas por SKU**")
    show_df(results["skus"], height=360)

with tab6:
    st.subheader("Exportar resultados")
    out = excel_bytes(results)
    st.download_button(
        "Descargar Excel con restricciones y riesgos",
        data=out,
        file_name="Resultados_PP_Restricciones_ABCXYZ_v7.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        type="primary",
        use_container_width=True,
    )
    st.markdown("El archivo exportado incluye resumen global, restricciones por SKU, restricciones por site, ocupación por site, detalle SKU-mes, riesgos y tabla de simulación/reasignación.")
