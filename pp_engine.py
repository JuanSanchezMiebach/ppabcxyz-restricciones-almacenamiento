import math
import re
import unicodedata
from io import BytesIO
from typing import Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

REQUIRED_SHEETS = ["01_Parametros", "02_SKUs", "03_Historico", "04_Forecast", "05_Inv_Entradas"]

ABCXYZ_DEFAULT = pd.DataFrame([
    {"ABCXYZ": "AX", "Nivel_Servicio_Obj": 98, "Factor_PP": 1.30, "Politica_DOH": 25, "Prioridad": "Alta"},
    {"ABCXYZ": "AY", "Nivel_Servicio_Obj": 97, "Factor_PP": 1.25, "Politica_DOH": 23, "Prioridad": "Alta"},
    {"ABCXYZ": "AZ", "Nivel_Servicio_Obj": 96, "Factor_PP": 1.20, "Politica_DOH": 21, "Prioridad": "Alta"},
    {"ABCXYZ": "BX", "Nivel_Servicio_Obj": 95, "Factor_PP": 1.15, "Politica_DOH": 18, "Prioridad": "Media"},
    {"ABCXYZ": "BY", "Nivel_Servicio_Obj": 94, "Factor_PP": 1.10, "Politica_DOH": 16, "Prioridad": "Media"},
    {"ABCXYZ": "BZ", "Nivel_Servicio_Obj": 93, "Factor_PP": 1.05, "Politica_DOH": 14, "Prioridad": "Media"},
    {"ABCXYZ": "CX", "Nivel_Servicio_Obj": 92, "Factor_PP": 1.00, "Politica_DOH": 12, "Prioridad": "Baja"},
    {"ABCXYZ": "CY", "Nivel_Servicio_Obj": 90, "Factor_PP": 0.95, "Politica_DOH": 10, "Prioridad": "Baja"},
    {"ABCXYZ": "CZ", "Nivel_Servicio_Obj": 88, "Factor_PP": 0.90, "Politica_DOH": 8, "Prioridad": "Baja"},
])

PARAM_DEFAULTS = {
    "HorizonteMeses": 12,
    "AlertaSitePct": 85,
    "SaturacionSitePct": 100,
    "FactorAjustePP": 1.00,
    "CriterioRestriccionSKU": "OPCION1_INVENTARIO_FINAL",
    "ModoEntradasDefault": "Sugerida",
}

NUMERIC_KEYWORDS = [
    "PP", "Cajas", "Pct", "Nivel", "DOH", "Exceso", "Disponible", "Capacidad", "Forecast",
    "Entradas", "Inventario", "Historico", "Histórico", "Promedio", "Pico", "Diaria", "Dias", "Días",
    "Mes_Orden", "Mes_Num", "SKUs", "Ajuste", "Stock", "Brecha", "Requerida", "Asignadas", "Aplicadas"
]


def _strip_accents(value: str) -> str:
    return "".join(ch for ch in unicodedata.normalize("NFKD", value) if not unicodedata.combining(ch))


def norm_col(value) -> str:
    if value is None or pd.isna(value):
        return ""
    s = str(value).strip().replace("\n", " ").replace("\r", " ")
    s = re.sub(r"\s+", " ", _strip_accents(s))
    s = s.replace("/", "_").replace("-", "_")
    mapping = {
        "Descripcion": "Descripcion",
        "Descripción": "Descripcion",
        "Description": "Descripcion",
        "Site principal": "Site_Base",
        "Site base": "Site_Base",
        "Site_Base": "Site_Base",
        "Site": "Site",
        "Site_CD": "Site",
        "Site CD": "Site",
        "Site_CD": "Site",
        "Site_CD": "Site",
        "Site_CD": "Site",
        "Site_CD": "Site",
        "Site_CD": "Site",
        "Site_CD": "Site",
        "Site_CD": "Site",
        "Site_CD": "Site",
        "Site_CD": "Site",
        "Site_CD": "Site",
        "Site_CD": "Site",
        "Site_CD": "Site",
        "Site_CD": "Site",
        "Site_CD": "Site",
        "Site_CD": "Site",
        "Site_CD": "Site",
        "Site_CD": "Site",
        "Site_CD": "Site",
        "Site_CD": "Site",
        "Site_CD": "Site",
        "Site_CD": "Site",
        "Site_CD": "Site",
        "Site_CD": "Site",
        "Site_CD": "Site",
        "Site_CD": "Site",
        "Site_CD": "Site",
        "Site_CD": "Site",
        "Site_CD": "Site",
        "Site_CD": "Site",
        "Site_CD": "Site",
        "Site_CD": "Site",
        "Site_CD": "Site",
        "Site_CD": "Site",
        "Site_CD": "Site",
        "Site_CD": "Site",
        "Site_CD": "Site",
        "Site_CD": "Site",
        "Site_CD": "Site",
        "Site_CD": "Site",
        "Site_CD": "Site",
        "Site_CD": "Site",
        "Site_CD": "Site",
        "Site_CD": "Site",
        "Site_CD": "Site",
        "Site_CD": "Site",
        "Site_CD": "Site",
        "Site_CD": "Site",
        "Site_CD": "Site",
        "Site_CD": "Site",
        "Site_CD": "Site",
        "Site_CD": "Site",
        "Site_CD": "Site",
        "Site_CD": "Site",
        "Site_CD": "Site",
        "Site_CD": "Site",
        "Site_CD": "Site",
        "Site_CD": "Site",
        "Site_CD": "Site",
        "Site_CD": "Site",
        "Site_CD": "Site",
        "Site_CD": "Site",
        "Site_CD": "Site",
        "Site_CD": "Site",
        "Site_CD": "Site",
        "Site_CD": "Site",
        "Site_CD": "Site",
        "Site/CD": "Site",
        "Cajas por pallet": "Cajas_por_Pallet",
        "Cajas_pallet": "Cajas_por_Pallet",
        "Cajas por Pallet": "Cajas_por_Pallet",
        "PP max manual": "PP_Asignadas_Manual",
        "PP max manual": "PP_Asignadas_Manual",
        "PP maxima manual": "PP_Asignadas_Manual",
        "PP máxima manual": "PP_Asignadas_Manual",
        "PP_Asignadas_Manual": "PP_Asignadas_Manual",
        "Modo entradas": "Modo_Entradas",
        "Modo_Entradas": "Modo_Entradas",
        "Inv inicial M1 cajas": "Inv_Inicial_Cajas",
        "Inventario inicial cajas": "Inv_Inicial_Cajas",
        "Inv_Inicial_Cajas": "Inv_Inicial_Cajas",
        "Capacidad PP": "Capacidad_PP",
        "Capacidad_PP": "Capacidad_PP",
        "Reserva PP": "Reserva_PP",
        "Reserva_PP": "Reserva_PP",
        "PP libres PT": "Capacidad_Disponible_PP",
        "Capacidad Disponible PP": "Capacidad_Disponible_PP",
        "Capacidad_Disponible_PP": "Capacidad_Disponible_PP",
        "Nivel Servicio Obj": "Nivel_Servicio_Obj",
        "Nivel_Servicio_Obj": "Nivel_Servicio_Obj",
        "Factor PP": "Factor_PP",
        "Factor_PP": "Factor_PP",
        "Politica DOH": "Politica_DOH",
        "Politica_DOH": "Politica_DOH",
        "Dias calendario": "Dias_Calendario",
        "Dias_Calendario": "Dias_Calendario",
        "Dias habiles": "Dias_Habiles",
        "Dias_Habiles": "Dias_Habiles",
        "Mes #": "Mes_Num",
        "Parametro": "Parametro",
        "Parámetro": "Parametro",
        "Valor": "Valor",
    }
    return mapping.get(s, s)


def to_num(value, default=0.0) -> float:
    if value is None:
        return default
    try:
        if pd.isna(value):
            return default
    except Exception:
        pass
    if isinstance(value, str):
        s = value.strip().replace("%", "")
        if s == "":
            return default
        if re.search(r"\d,\d", s):
            s = s.replace(".", "").replace(",", ".")
        try:
            return float(s)
        except Exception:
            return default
    try:
        return float(value)
    except Exception:
        return default


def ceil_int(value) -> int:
    v = to_num(value, 0.0)
    if v <= 0:
        return 0
    return int(math.ceil(v))


def ceil_pp_from_boxes(boxes, boxes_per_pallet) -> int:
    b = to_num(boxes, 0.0)
    cpp = max(1, ceil_int(boxes_per_pallet))
    if b <= 0:
        return 0
    return int(math.ceil(b / cpp))


def ceil_boxes(value) -> int:
    return ceil_int(value)


def intify(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    for col in out.columns:
        if any(k.lower() in str(col).lower() for k in NUMERIC_KEYWORDS):
            out[col] = pd.to_numeric(out[col], errors="coerce").fillna(0).apply(lambda x: int(math.ceil(x)) if x > 0 else 0).astype(int)
    return out


def read_excel_sheets(file_obj) -> Dict[str, pd.DataFrame]:
    xls = pd.ExcelFile(file_obj, engine="openpyxl")
    missing = [sheet for sheet in REQUIRED_SHEETS if sheet not in xls.sheet_names]
    if missing:
        raise ValueError("Faltan hojas requeridas: " + ", ".join(missing))
    return {sheet: pd.read_excel(xls, sheet_name=sheet, header=None) for sheet in REQUIRED_SHEETS}


def find_header_row(raw: pd.DataFrame, required: str = "SKU") -> int:
    req = norm_col(required).upper()
    for i, row in raw.iterrows():
        values = [norm_col(v).upper() for v in row.tolist() if not pd.isna(v)]
        if req in values:
            return i
    raise ValueError(f"No se encontró encabezado con '{required}'.")


def table_from_header(raw: pd.DataFrame, required: str = "SKU") -> pd.DataFrame:
    h = find_header_row(raw, required)
    headers = [norm_col(v) for v in raw.iloc[h].tolist()]
    seen = {}
    final_headers = []
    for idx, col in enumerate(headers):
        col = col if col and col.lower() != "nan" else f"Col_{idx + 1}"
        seen[col] = seen.get(col, 0) + 1
        if seen[col] > 1:
            col = f"{col}_{seen[col]}"
        final_headers.append(col)
    out = raw.iloc[h + 1:].copy()
    out.columns = final_headers
    out = out.dropna(how="all").dropna(axis=1, how="all")
    return out


def month_label(value) -> str:
    if value is None or pd.isna(value):
        return ""
    if isinstance(value, pd.Timestamp):
        return value.strftime("%b-%y")
    if hasattr(value, "strftime"):
        return value.strftime("%b-%y")
    s = str(value).strip()
    if s.endswith(" 00:00:00"):
        parsed = pd.to_datetime(s, errors="coerce")
        if pd.notna(parsed):
            return parsed.strftime("%b-%y")
    return s


def month_sort_key(label: str, default_idx: int = 0) -> int:
    s = str(label).strip()
    parsed = pd.to_datetime(s, errors="coerce")
    if pd.notna(parsed):
        return int(parsed.year * 100 + parsed.month)
    months = {"jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6, "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12,
              "ene": 1, "abr": 4, "ago": 8, "dic": 12}
    match = re.match(r"([A-Za-zÁÉÍÓÚáéíóúñÑ]+)[\-_ ]?(\d{2,4})", s)
    if match:
        mm = months.get(_strip_accents(match.group(1)[:3]).lower(), 0)
        yy = int(match.group(2))
        if yy < 100:
            yy += 2000
        return yy * 100 + mm
    return 999999 + default_idx


def parse_parameters(raw: pd.DataFrame):
    params = PARAM_DEFAULTS.copy()
    values = raw.values.tolist()

    for i, row in raw.iterrows():
        normalized = [norm_col(v) for v in row.tolist()]
        if "Parametro" in normalized and "Valor" in normalized:
            headers = [norm_col(v) for v in raw.iloc[i].tolist()]
            temp = raw.iloc[i + 1:].copy()
            temp.columns = headers
            if "Parametro" in temp.columns and "Valor" in temp.columns:
                for _, r in temp.iterrows():
                    key = str(r.get("Parametro", "")).strip()
                    if key in params:
                        params[key] = r.get("Valor")
            break

    for row in values:
        normalized = [norm_col(v) for v in row]
        for idx, label in enumerate(normalized):
            if label == "Factor ajuste PP max sugerida" and idx + 1 < len(row):
                params["FactorAjustePP"] = row[idx + 1]
            if label == "FactorAjustePP" and idx + 1 < len(row):
                params["FactorAjustePP"] = row[idx + 1]

    params["HorizonteMeses"] = max(1, min(36, ceil_int(params.get("HorizonteMeses", 12)) or 12))
    params["AlertaSitePct"] = max(1, ceil_int(params.get("AlertaSitePct", 85)) or 85)
    params["SaturacionSitePct"] = max(params["AlertaSitePct"], ceil_int(params.get("SaturacionSitePct", 100)) or 100)
    params["FactorAjustePP"] = to_num(params.get("FactorAjustePP", 1.0), 1.0)
    if params["FactorAjustePP"] > 10:
        params["FactorAjustePP"] = params["FactorAjustePP"] / 100
    if params["FactorAjustePP"] <= 0:
        params["FactorAjustePP"] = 1.0
    params["ModoEntradasDefault"] = str(params.get("ModoEntradasDefault", "Sugerida")).strip() or "Sugerida"
    params["CriterioRestriccionSKU"] = "OPCION1_INVENTARIO_FINAL"

    sites = None
    for i, row in raw.iterrows():
        normalized = [norm_col(v) for v in row.tolist()]
        if "Site" in normalized and "Capacidad_PP" in normalized:
            headers = [norm_col(v) for v in raw.iloc[i].tolist()]
            temp = raw.iloc[i + 1:].copy()
            temp.columns = headers
            keep = [c for c in ["Site", "Capacidad_PP", "Reserva_PP", "Capacidad_Disponible_PP", "Activo"] if c in temp.columns]
            temp = temp[keep].dropna(subset=["Site"], how="any")
            temp = temp[temp["Site"].astype(str).str.strip().ne("")]
            if not temp.empty:
                sites = temp.copy()
                break
    if sites is None or sites.empty:
        sites = pd.DataFrame([
            {"Site": "Planta Escuintla", "Capacidad_PP": 10000, "Reserva_PP": 0, "Capacidad_Disponible_PP": 10000, "Activo": "Si"},
            {"Site": "CDA", "Capacidad_PP": 9000, "Reserva_PP": 0, "Capacidad_Disponible_PP": 9000, "Activo": "Si"},
            {"Site": "Externo", "Capacidad_PP": 3000, "Reserva_PP": 0, "Capacidad_Disponible_PP": 3000, "Activo": "Si"},
        ])
    for col in ["Capacidad_PP", "Reserva_PP", "Capacidad_Disponible_PP"]:
        if col not in sites.columns:
            sites[col] = 0
        sites[col] = sites[col].apply(ceil_int)
    if sites["Capacidad_Disponible_PP"].sum() == 0:
        sites["Capacidad_Disponible_PP"] = (sites["Capacidad_PP"] - sites["Reserva_PP"]).clip(lower=0)
    if "Activo" not in sites.columns:
        sites["Activo"] = "Si"
    sites["Site"] = sites["Site"].astype(str).str.strip()
    sites = sites[sites["Activo"].fillna("Si").astype(str).str.upper().str[:1].isin(["S", "Y", "1", "T", "A"])].copy()
    if sites.empty:
        sites = pd.DataFrame([{"Site": "Planta Escuintla", "Capacidad_PP": 10000, "Reserva_PP": 0, "Capacidad_Disponible_PP": 10000, "Activo": "Si"}])

    matrix = None
    for i, row in raw.iterrows():
        normalized = [norm_col(v) for v in row.tolist()]
        if "ABCXYZ" in normalized and "Nivel_Servicio_Obj" in normalized:
            headers = [norm_col(v) for v in raw.iloc[i].tolist()]
            temp = raw.iloc[i + 1:].copy()
            temp.columns = headers
            keep = [c for c in ["ABCXYZ", "Nivel_Servicio_Obj", "Factor_PP", "Politica_DOH", "Prioridad"] if c in temp.columns]
            temp = temp[keep].dropna(subset=["ABCXYZ"], how="any")
            temp["ABCXYZ"] = temp["ABCXYZ"].astype(str).str.upper().str.strip()
            temp = temp[temp["ABCXYZ"].str.match(r"^[ABC][XYZ]$", na=False)]
            if not temp.empty:
                matrix = temp.copy()
                break
    if matrix is None or matrix.empty:
        matrix = ABCXYZ_DEFAULT.copy()
    for col, default in [("Nivel_Servicio_Obj", 90), ("Factor_PP", 1.0), ("Politica_DOH", 12), ("Prioridad", "")]:
        if col not in matrix.columns:
            matrix[col] = default
    matrix["Nivel_Servicio_Obj"] = matrix["Nivel_Servicio_Obj"].apply(ceil_int)
    matrix["Factor_PP"] = matrix["Factor_PP"].apply(lambda x: to_num(x, 1.0) / 100 if to_num(x, 1.0) > 10 else to_num(x, 1.0))
    matrix["Politica_DOH"] = matrix["Politica_DOH"].apply(ceil_int)
    matrix["Prioridad"] = matrix["Prioridad"].fillna("").astype(str)

    calendar = {}
    for i, row in raw.iterrows():
        headers = [norm_col(v) for v in row.tolist()]
        if "Mes_Num" in headers and "Dias_Calendario" in headers:
            label_idx = headers.index("Etiqueta") if "Etiqueta" in headers else (headers.index("Fecha mes") if "Fecha mes" in headers else None)
            dias_idx = headers.index("Dias_Calendario")
            hab_idx = headers.index("Dias_Habiles") if "Dias_Habiles" in headers else None
            if label_idx is not None:
                for j in range(i + 1, len(raw)):
                    r = raw.iloc[j].tolist()
                    label = month_label(r[label_idx] if label_idx < len(r) else "")
                    if not label:
                        continue
                    calendar[label] = {
                        "Dias_Calendario": max(1, ceil_int(r[dias_idx] if dias_idx < len(r) else 30) or 30),
                        "Dias_Habiles": max(1, ceil_int(r[hab_idx] if hab_idx is not None and hab_idx < len(r) else 22) or 22),
                    }
            break

    return params, intify(sites.reset_index(drop=True)), intify(matrix.reset_index(drop=True)), calendar


def parse_skus(raw: pd.DataFrame, matrix: pd.DataFrame, default_site: str) -> pd.DataFrame:
    df = table_from_header(raw, "SKU")
    df.columns = [norm_col(c) for c in df.columns]
    for col, default in {
        "Descripcion": "", "Site_Base": default_site, "ABCXYZ": "BY", "Cajas_por_Pallet": 1,
        "PP_Asignadas_Manual": 0, "Activo": "Si"
    }.items():
        if col not in df.columns:
            df[col] = default
    df = df.dropna(subset=["SKU"]).copy()
    df["SKU"] = df["SKU"].astype(str).str.strip()
    df = df[df["SKU"].ne("")]
    df["Descripcion"] = df["Descripcion"].fillna("").astype(str)
    df["Site_Base"] = df["Site_Base"].fillna(default_site).astype(str).str.strip().replace({"": default_site})
    df["ABCXYZ"] = df["ABCXYZ"].fillna("BY").astype(str).str.upper().str.replace(" ", "", regex=False)
    df.loc[~df["ABCXYZ"].str.match(r"^[ABC][XYZ]$", na=False), "ABCXYZ"] = "BY"
    df["Cajas_por_Pallet"] = df["Cajas_por_Pallet"].apply(ceil_int).replace(0, 1)
    df["PP_Asignadas_Manual"] = df["PP_Asignadas_Manual"].apply(ceil_int)
    df["Activo"] = df["Activo"].fillna("Si").astype(str).str.upper()
    df = df[df["Activo"].str[:1].isin(["S", "Y", "1", "T", "A"])].copy()
    df = df.merge(matrix[["ABCXYZ", "Nivel_Servicio_Obj", "Factor_PP", "Politica_DOH", "Prioridad"]], on="ABCXYZ", how="left")
    df["Nivel_Servicio_Obj"] = df["Nivel_Servicio_Obj"].fillna(90).apply(ceil_int)
    df["Factor_PP"] = df["Factor_PP"].fillna(1.0).apply(lambda x: to_num(x, 1.0))
    df["Politica_DOH"] = df["Politica_DOH"].fillna(12).apply(ceil_int)
    df["Prioridad"] = df["Prioridad"].fillna("").astype(str)
    return df.reset_index(drop=True)


def parse_monthly_wide(raw: pd.DataFrame, value_name: str, horizon: int) -> Tuple[pd.DataFrame, List[str]]:
    df = table_from_header(raw, "SKU")
    df.columns = [norm_col(c) for c in df.columns]
    id_cols = [c for c in ["SKU", "Descripcion", "Site_Base"] if c in df.columns]
    month_cols = [c for c in df.columns if c not in id_cols and not str(c).startswith("Col_")]
    month_cols = month_cols[:horizon]
    if not month_cols:
        raise ValueError(f"No se encontraron columnas de meses en {value_name}.")
    out = df.melt(id_vars=id_cols, value_vars=month_cols, var_name="Mes", value_name=value_name)
    out = out.dropna(subset=["SKU", "Mes"]).copy()
    out["SKU"] = out["SKU"].astype(str).str.strip()
    out["Mes"] = out["Mes"].apply(month_label)
    order = {month_label(m): i + 1 for i, m in enumerate(month_cols)}
    out["Mes_Orden"] = out["Mes"].map(order).fillna(out["Mes"].apply(month_sort_key)).astype(int)
    out[value_name] = out[value_name].apply(ceil_boxes)
    return out[["SKU", "Mes", "Mes_Orden", value_name]].groupby(["SKU", "Mes", "Mes_Orden"], as_index=False)[value_name].sum(), [month_label(m) for m in month_cols]


def parse_inv_entries(raw: pd.DataFrame, horizon: int, default_site: str) -> pd.DataFrame:
    df = table_from_header(raw, "SKU")
    df.columns = [norm_col(c) for c in df.columns]
    for col, default in {"Descripcion": "", "Site_Base": default_site, "Modo_Entradas": "Sugerida", "Inv_Inicial_Cajas": 0}.items():
        if col not in df.columns:
            df[col] = default
    id_cols = [c for c in ["SKU", "Descripcion", "Site_Base", "Modo_Entradas", "Inv_Inicial_Cajas"] if c in df.columns]
    month_cols = [c for c in df.columns if c not in id_cols and not str(c).startswith("Col_")]
    month_cols = month_cols[:horizon]
    if not month_cols:
        raise ValueError("No se encontraron columnas de meses en 05_Inv_Entradas.")
    out = df.melt(id_vars=id_cols, value_vars=month_cols, var_name="Mes", value_name="Entradas_Input_Cajas")
    out = out.dropna(subset=["SKU", "Mes"]).copy()
    out["SKU"] = out["SKU"].astype(str).str.strip()
    out["Site_Base"] = out["Site_Base"].fillna(default_site).astype(str).str.strip().replace({"": default_site})
    out["Modo_Entradas"] = out["Modo_Entradas"].fillna("Sugerida").astype(str).str.strip()
    out["Inv_Inicial_Cajas"] = out["Inv_Inicial_Cajas"].apply(ceil_boxes)
    out["Entradas_Input_Cajas"] = out["Entradas_Input_Cajas"].apply(ceil_boxes)
    out["Mes"] = out["Mes"].apply(month_label)
    order = {month_label(m): i + 1 for i, m in enumerate(month_cols)}
    out["Mes_Orden"] = out["Mes"].map(order).fillna(out["Mes"].apply(month_sort_key)).astype(int)
    return out[["SKU", "Mes", "Mes_Orden", "Site_Base", "Modo_Entradas", "Inv_Inicial_Cajas", "Entradas_Input_Cajas"]]


def _build_override_map(overrides: Optional[pd.DataFrame]) -> Dict[Tuple[str, str], Dict[str, object]]:
    result = {}
    if overrides is None or overrides.empty:
        return result
    temp = overrides.copy()
    for col in ["Mes", "SKU", "Site_Destino", "PP_Asignadas_Manual_Mes"]:
        if col not in temp.columns:
            temp[col] = "" if col != "PP_Asignadas_Manual_Mes" else 0
    for _, r in temp.iterrows():
        mes = str(r.get("Mes", "")).strip()
        sku = str(r.get("SKU", "")).strip()
        if not mes or not sku:
            continue
        site_dest = str(r.get("Site_Destino", "")).strip()
        pp_manual = ceil_int(r.get("PP_Asignadas_Manual_Mes", 0))
        result[(mes, sku)] = {"Site_Destino": site_dest, "PP_Asignadas_Manual_Mes": pp_manual}
    return result


def build_editor_base(detail: pd.DataFrame, sites: pd.DataFrame) -> pd.DataFrame:
    if detail.empty:
        return pd.DataFrame()
    site_occ = detail.groupby(["Mes", "Mes_Orden", "Site"], as_index=False)["Pico_Capacidad_Mes_PP"].sum()
    site_occ = site_occ.merge(sites[["Site", "Capacidad_Disponible_PP"]], on="Site", how="left")
    site_occ["Disponible_Site_PP"] = (site_occ["Capacidad_Disponible_PP"].fillna(0) - site_occ["Pico_Capacidad_Mes_PP"]).clip(lower=0)
    current = site_occ[["Mes", "Site", "Disponible_Site_PP"]].rename(columns={"Site": "Site_Actual"})
    editor = detail.merge(current, on=["Mes", "Site_Actual"], how="left")
    cols = [
        "Mes", "SKU", "Descripcion", "ABCXYZ", "Site_Actual", "Site_Destino", "PP_Asignadas_Manual_Mes",
        "PP_Asignadas_Aplicadas", "Capacidad_Requerida_Criterio_PP", "Exceso_SKU_PP", "Disponible_Site_PP"
    ]
    for col in cols:
        if col not in editor.columns:
            editor[col] = 0 if col.lower().endswith("pp") else ""
    editor = editor[cols].sort_values(["Mes", "Exceso_SKU_PP", "SKU"], ascending=[True, False, True]).reset_index(drop=True)
    return intify(editor)


def compute_results(sheets: Dict[str, pd.DataFrame], overrides: Optional[pd.DataFrame] = None, horizon_override: Optional[int] = None) -> dict:
    params, sites, matrix, calendar = parse_parameters(sheets["01_Parametros"])
    if horizon_override:
        params["HorizonteMeses"] = max(1, min(36, int(horizon_override)))
    horizon = int(params["HorizonteMeses"])
    default_site = str(sites["Site"].iloc[0]) if not sites.empty else "Site 1"
    site_set = set(sites["Site"].astype(str))

    skus = parse_skus(sheets["02_SKUs"], matrix, default_site)
    historico, hist_months = parse_monthly_wide(sheets["03_Historico"], "Historico_Cajas", max(1, min(36, horizon)))
    forecast, months = parse_monthly_wide(sheets["04_Forecast"], "Forecast_Cajas", horizon)
    inv_entries = parse_inv_entries(sheets["05_Inv_Entradas"], horizon, default_site)
    months = months[:horizon]
    month_order = {m: i + 1 for i, m in enumerate(months)}
    forecast = forecast[forecast["Mes"].isin(months)].copy()
    inv_entries = inv_entries[inv_entries["Mes"].isin(months)].copy()

    hist = historico.merge(skus[["SKU", "Cajas_por_Pallet"]], on="SKU", how="inner")
    hist["Historico_PP"] = hist.apply(lambda r: ceil_pp_from_boxes(r["Historico_Cajas"], r["Cajas_por_Pallet"]), axis=1)
    hist["Dias_Historicos"] = hist["Mes"].apply(lambda m: calendar.get(m, {}).get("Dias_Calendario", 30))
    hist_summary = hist.groupby("SKU", as_index=False).agg(
        Meses_Historicos=("Mes", "nunique"),
        Dias_Historicos=("Dias_Historicos", "sum"),
        Historico_Total_Cajas=("Historico_Cajas", "sum"),
        Historico_Total_PP=("Historico_PP", "sum"),
        Promedio_Mensual_Historico_Cajas=("Historico_Cajas", "mean"),
        Promedio_Mensual_Historico_PP=("Historico_PP", "mean"),
    )
    hist_summary["Dias_Historicos"] = hist_summary["Dias_Historicos"].replace(0, 30)
    hist_summary["Promedio_Diario_Historico_Cajas"] = hist_summary.apply(lambda r: ceil_int(r["Historico_Total_Cajas"] / max(1, r["Dias_Historicos"])), axis=1)
    hist_summary["Promedio_Diario_Historico_PP"] = hist_summary.apply(lambda r: ceil_int(r["Historico_Total_PP"] / max(1, r["Dias_Historicos"])), axis=1)
    for col in ["Promedio_Mensual_Historico_Cajas", "Promedio_Mensual_Historico_PP"]:
        hist_summary[col] = hist_summary[col].apply(ceil_int)

    forecast_summary = forecast.merge(skus[["SKU", "Cajas_por_Pallet"]], on="SKU", how="inner")
    forecast_summary["Forecast_PP"] = forecast_summary.apply(lambda r: ceil_pp_from_boxes(r["Forecast_Cajas"], r["Cajas_por_Pallet"]), axis=1)
    forecast_summary["Dias_Forecast"] = forecast_summary["Mes"].apply(lambda m: calendar.get(m, {}).get("Dias_Calendario", 30))
    forecast_summary = forecast_summary.groupby("SKU", as_index=False).agg(
        Forecast_Total_Cajas=("Forecast_Cajas", "sum"),
        Forecast_Total_PP=("Forecast_PP", "sum"),
        Dias_Forecast=("Dias_Forecast", "sum"),
    )
    forecast_summary["Promedio_Diario_Forecast_PP"] = forecast_summary.apply(lambda r: ceil_int(r["Forecast_Total_PP"] / max(1, r["Dias_Forecast"])), axis=1)

    active_skus = skus.merge(hist_summary, on="SKU", how="left").merge(forecast_summary[["SKU", "Promedio_Diario_Forecast_PP"]], on="SKU", how="left")
    fill_cols = ["Meses_Historicos", "Dias_Historicos", "Historico_Total_Cajas", "Historico_Total_PP", "Promedio_Mensual_Historico_Cajas", "Promedio_Mensual_Historico_PP", "Promedio_Diario_Historico_Cajas", "Promedio_Diario_Historico_PP", "Promedio_Diario_Forecast_PP"]
    for col in fill_cols:
        if col not in active_skus.columns:
            active_skus[col] = 0
        active_skus[col] = active_skus[col].fillna(0).apply(ceil_int)
    active_skus["Promedio_Diario_Base_PP"] = active_skus.apply(
        lambda r: int(r["Promedio_Diario_Historico_PP"]) if int(r["Promedio_Diario_Historico_PP"]) > 0 else int(r["Promedio_Diario_Forecast_PP"]), axis=1
    )
    global_factor = to_num(params.get("FactorAjustePP", 1.0), 1.0)
    active_skus["PP_Asignadas_Sugeridas"] = active_skus.apply(
        lambda r: max(1, ceil_int(r["Promedio_Diario_Base_PP"] * int(r["Politica_DOH"]) * to_num(r["Factor_PP"], 1.0) * global_factor)), axis=1
    )
    active_skus["PP_Asignadas_Base"] = active_skus.apply(
        lambda r: int(r["PP_Asignadas_Manual"]) if int(r["PP_Asignadas_Manual"]) > 0 else int(r["PP_Asignadas_Sugeridas"]), axis=1
    )

    override_map = _build_override_map(overrides)
    rows = []
    for _, sku in active_skus.iterrows():
        sku_code = str(sku["SKU"])
        cpp = max(1, int(sku["Cajas_por_Pallet"]))
        site_base = str(sku["Site_Base"]).strip()
        if site_base not in site_set:
            site_base = default_site
        inv_rows = inv_entries[inv_entries["SKU"] == sku_code]
        inv_start = int(inv_rows["Inv_Inicial_Cajas"].iloc[0]) if not inv_rows.empty else 0
        mode = str(inv_rows["Modo_Entradas"].iloc[0]) if not inv_rows.empty else str(params.get("ModoEntradasDefault", "Sugerida"))
        for idx, mes in enumerate(months, start=1):
            days = calendar.get(mes, {}).get("Dias_Calendario", 30)
            forecast_cajas = int(forecast[(forecast["SKU"] == sku_code) & (forecast["Mes"] == mes)]["Forecast_Cajas"].sum())
            ie = inv_entries[(inv_entries["SKU"] == sku_code) & (inv_entries["Mes"] == mes)]
            entrada_input = int(ie["Entradas_Input_Cajas"].sum()) if not ie.empty else 0
            site_input = str(ie["Site_Base"].iloc[0]).strip() if not ie.empty else site_base
            if site_input not in site_set:
                site_input = site_base
            target_stock_cajas = ceil_int((forecast_cajas / max(1, days)) * int(sku["Politica_DOH"]))
            use_suggested = str(mode).strip().upper().startswith("S") and entrada_input == 0
            if use_suggested:
                entradas_cajas = max(0, forecast_cajas + target_stock_cajas - inv_start)
                modo_usado = "Sugerida"
            else:
                entradas_cajas = entrada_input
                modo_usado = "Manual"
            inv_inicial_pp = ceil_pp_from_boxes(inv_start, cpp)
            entradas_pp = ceil_pp_from_boxes(entradas_cajas, cpp)
            forecast_pp = ceil_pp_from_boxes(forecast_cajas, cpp)
            stock_post_entradas_cajas = max(0, inv_start + entradas_cajas)
            stock_post_entradas_pp = ceil_pp_from_boxes(stock_post_entradas_cajas, cpp)
            inv_final = max(0, inv_start + entradas_cajas - forecast_cajas)
            inv_final_pp = ceil_pp_from_boxes(inv_final, cpp)
            opcion1_final_pp = inv_final_pp
            capacidad_requerida_pp = opcion1_final_pp
            pico_mes_pp = capacidad_requerida_pp
            key = (mes, sku_code)
            site_dest = override_map.get(key, {}).get("Site_Destino", "") or site_input
            if site_dest not in site_set:
                site_dest = site_input
            pp_manual_mes = override_map.get(key, {}).get("PP_Asignadas_Manual_Mes", 0)
            pp_base = int(sku["PP_Asignadas_Base"])
            pp_apply = pp_manual_mes if pp_manual_mes > 0 else pp_base
            exceso = max(0, pico_mes_pp - pp_apply)
            rows.append({
                "Mes": mes,
                "Mes_Orden": month_order.get(mes, idx),
                "SKU": sku_code,
                "Descripcion": sku["Descripcion"],
                "ABCXYZ": sku["ABCXYZ"],
                "Nivel_Servicio_Obj": sku["Nivel_Servicio_Obj"],
                "Prioridad": sku["Prioridad"],
                "Site_Actual": site_input,
                "Site_Destino": site_dest,
                "Site": site_dest,
                "Cajas_por_Pallet": cpp,
                "Modo_Entradas_Usado": modo_usado,
                "DOH_Politica": sku["Politica_DOH"],
                "Promedio_Diario_Historico_PP": sku["Promedio_Diario_Historico_PP"],
                "Promedio_Mensual_Historico_PP": sku["Promedio_Mensual_Historico_PP"],
                "PP_Asignadas_Sugeridas": sku["PP_Asignadas_Sugeridas"],
                "PP_Asignadas_Base": pp_base,
                "PP_Asignadas_Manual_Mes": pp_manual_mes,
                "PP_Asignadas_Aplicadas": pp_apply,
                "Inventario_Inicial_Cajas": inv_start,
                "Inventario_Inicial_PP": inv_inicial_pp,
                "Entradas_Cajas": entradas_cajas,
                "Entradas_PP": entradas_pp,
                "Forecast_Cajas": forecast_cajas,
                "Forecast_PP": forecast_pp,
                "Stock_Post_Entradas_Cajas": stock_post_entradas_cajas,
                "Stock_Post_Entradas_PP": stock_post_entradas_pp,
                "Inventario_Final_Cajas": inv_final,
                "Inventario_Final_PP": inv_final_pp,
                "Opcion1_InvMasEntradasMenosForecast_PP": opcion1_final_pp,
                "Capacidad_Requerida_Criterio_PP": capacidad_requerida_pp,
                "Pico_Capacidad_Mes_PP": pico_mes_pp,
                "Exceso_SKU_PP": exceso,
                "Estado_SKU": "Restricción" if exceso > 0 else "OK",
            })
            inv_start = inv_final

    detail = intify(pd.DataFrame(rows))
    if detail.empty:
        raise ValueError("No se generó detalle SKU-mes. Revisa códigos SKU y meses del archivo.")

    site_occ_base = detail.groupby(["Mes", "Mes_Orden", "Site"], as_index=False).agg(
        Ocupacion_Site_PP=("Pico_Capacidad_Mes_PP", "sum"),
        SKUs=("SKU", "nunique"),
        Exceso_SKU_PP=("Exceso_SKU_PP", "sum"),
    )
    all_month_sites = pd.MultiIndex.from_product(
        [months, list(sites["Site"].astype(str))], names=["Mes", "Site"]
    ).to_frame(index=False)
    all_month_sites["Mes_Orden"] = all_month_sites["Mes"].map(month_order).fillna(0).astype(int)
    site_occ = all_month_sites.merge(site_occ_base, on=["Mes", "Mes_Orden", "Site"], how="left")
    for c in ["Ocupacion_Site_PP", "SKUs", "Exceso_SKU_PP"]:
        site_occ[c] = site_occ[c].fillna(0).apply(ceil_int)
    site_occ = site_occ.merge(sites[["Site", "Capacidad_Disponible_PP"]], on="Site", how="left")
    site_occ["Capacidad_Disponible_PP"] = site_occ["Capacidad_Disponible_PP"].fillna(0).apply(ceil_int)
    site_occ["Disponible_Site_PP"] = (site_occ["Capacidad_Disponible_PP"] - site_occ["Ocupacion_Site_PP"]).clip(lower=0)
    site_occ["Exceso_Site_PP"] = (site_occ["Ocupacion_Site_PP"] - site_occ["Capacidad_Disponible_PP"]).clip(lower=0)
    site_occ["Utilizacion_Site_Pct"] = site_occ.apply(lambda r: ceil_int((r["Ocupacion_Site_PP"] / max(1, r["Capacidad_Disponible_PP"])) * 100), axis=1)
    alerta = int(params.get("AlertaSitePct", 85))
    sat = int(params.get("SaturacionSitePct", 100))
    site_occ["Estado_Site"] = np.where(site_occ["Exceso_Site_PP"] > 0, "Restricción", np.where(site_occ["Utilizacion_Site_Pct"] >= sat, "Saturado", np.where(site_occ["Utilizacion_Site_Pct"] >= alerta, "Alerta", "OK")))
    site_occ = intify(site_occ.sort_values(["Mes_Orden", "Site"]).reset_index(drop=True))

    global_mes = site_occ.groupby(["Mes", "Mes_Orden"], as_index=False).agg(
        Ocupacion_Global_PP=("Ocupacion_Site_PP", "sum"),
        Capacidad_Global_PP=("Capacidad_Disponible_PP", "sum"),
    )
    global_mes["Exceso_Global_PP"] = (global_mes["Ocupacion_Global_PP"] - global_mes["Capacidad_Global_PP"]).clip(lower=0)
    global_mes["Disponible_Global_PP"] = (global_mes["Capacidad_Global_PP"] - global_mes["Ocupacion_Global_PP"]).clip(lower=0)
    global_mes["Utilizacion_Global_Pct"] = global_mes.apply(lambda r: ceil_int((r["Ocupacion_Global_PP"] / max(1, r["Capacidad_Global_PP"])) * 100), axis=1)
    global_mes["Estado_Global"] = np.where(global_mes["Exceso_Global_PP"] > 0, "Restricción", np.where(global_mes["Utilizacion_Global_Pct"] >= alerta, "Alerta", "OK"))
    global_mes = intify(global_mes.sort_values("Mes_Orden").reset_index(drop=True))

    restricciones_sku = intify(detail[detail["Exceso_SKU_PP"] > 0].sort_values(["Mes_Orden", "Exceso_SKU_PP"], ascending=[True, False]).reset_index(drop=True))
    restricciones_site = intify(site_occ[site_occ["Exceso_Site_PP"] > 0].sort_values(["Mes_Orden", "Exceso_Site_PP"], ascending=[True, False]).reset_index(drop=True))
    riesgos = site_occ[(site_occ["Estado_Site"] != "OK") | (site_occ["Exceso_SKU_PP"] > 0)].copy()
    riesgos["Riesgo"] = np.where(riesgos["Exceso_Site_PP"] > 0, "Sobreocupación site", "Restricciones SKU / alerta site")
    riesgos = intify(riesgos.sort_values(["Mes_Orden", "Utilizacion_Site_Pct"], ascending=[True, False]).reset_index(drop=True))

    suggestions = []
    for _, r in restricciones_sku.head(500).iterrows():
        available = site_occ[(site_occ["Mes"] == r["Mes"]) & (site_occ["Site"] != r["Site"])].sort_values("Disponible_Site_PP", ascending=False)
        if not available.empty and int(available.iloc[0]["Disponible_Site_PP"]) > 0:
            target = available.iloc[0]
            action = "Mover SKU-mes" if int(target["Disponible_Site_PP"]) >= int(r["Capacidad_Requerida_Criterio_PP"]) else "Evaluar externo / aumentar PP asignadas"
            suggestions.append({
                "Mes": r["Mes"],
                "SKU": r["SKU"],
                "Descripcion": r["Descripcion"],
                "Site_Origen": r["Site"],
                "Site_Recomendado": target["Site"],
                "Capacidad_Requerida_Criterio_PP": r["Capacidad_Requerida_Criterio_PP"],
                "PP_Asignadas_Aplicadas": r["PP_Asignadas_Aplicadas"],
                "Exceso_SKU_PP": r["Exceso_SKU_PP"],
                "Disponible_Target_PP": target["Disponible_Site_PP"],
                "Accion_Sugerida": action,
            })
    rebalanceo = intify(pd.DataFrame(suggestions))
    editor = build_editor_base(detail, sites)

    return {
        "params": params,
        "sites": intify(sites),
        "abcxyz": intify(matrix),
        "skus": intify(active_skus),
        "detalle_sku_mes": intify(detail.sort_values(["Mes_Orden", "SKU"]).reset_index(drop=True)),
        "restricciones_sku": restricciones_sku,
        "ocupacion_site_mes": site_occ,
        "restricciones_site": restricciones_site,
        "global_mes": global_mes,
        "riesgos_sobreocupacion": riesgos,
        "rebalanceo_sugerido": rebalanceo,
        "editor": editor,
    }


def excel_bytes(results: dict) -> bytes:
    output = BytesIO()
    sheets = {
        "01_Resumen_Global": results["global_mes"],
        "02_Restricciones_SKU": results["restricciones_sku"],
        "03_Restricciones_Site": results["restricciones_site"],
        "04_Ocupacion_Site_Mes": results["ocupacion_site_mes"],
        "05_Detalle_SKU_Mes": results["detalle_sku_mes"],
        "06_Riesgos": results["riesgos_sobreocupacion"],
        "07_Rebalanceo": results["rebalanceo_sugerido"],
        "08_Editor_Reasignacion": results["editor"],
        "09_SKUs_PP_Asignadas": results["skus"],
        "10_Sites": results["sites"],
        "11_ABCXYZ": results["abcxyz"],
    }
    with pd.ExcelWriter(output, engine="xlsxwriter") as writer:
        workbook = writer.book
        header_fmt = workbook.add_format({"bold": True, "bg_color": "#D9EAF7", "border": 1, "font_color": "#1F2937"})
        int_fmt = workbook.add_format({"num_format": "#,##0"})
        text_fmt = workbook.add_format({"text_wrap": False})
        warn_fmt = workbook.add_format({"bg_color": "#FEE2E2", "font_color": "#991B1B"})
        for name, df in sheets.items():
            df2 = intify(df)
            if df2.empty:
                df2 = pd.DataFrame({"Mensaje": ["Sin registros para este criterio"]})
            sheet_name = name[:31]
            df2.to_excel(writer, index=False, sheet_name=sheet_name)
            ws = writer.sheets[sheet_name]
            for col_idx, col in enumerate(df2.columns):
                width = min(max(len(str(col)) + 3, 12), 42)
                ws.write(0, col_idx, col, header_fmt)
                if any(k.lower() in str(col).lower() for k in NUMERIC_KEYWORDS):
                    ws.set_column(col_idx, col_idx, width, int_fmt)
                else:
                    ws.set_column(col_idx, col_idx, width, text_fmt)
            rows, cols = df2.shape
            if rows > 0 and cols > 0:
                ws.autofilter(0, 0, rows, cols - 1)
                ws.freeze_panes(1, 0)
                for idx, col in enumerate(df2.columns):
                    if "Exceso" in str(col) or "Riesgo" in str(col) or "Estado" in str(col):
                        if "Exceso" in str(col):
                            ws.conditional_format(1, idx, rows, idx, {"type": "cell", "criteria": ">", "value": 0, "format": warn_fmt})
                    if "Utilizacion" in str(col):
                        ws.conditional_format(1, idx, rows, idx, {"type": "3_color_scale"})
    return output.getvalue()
