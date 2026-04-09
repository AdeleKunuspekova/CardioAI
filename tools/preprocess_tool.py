# tools/preprocess_tool.py
import re
import numpy as np
import pandas as pd

MISSING_TOKENS = {
    "", " ", "unknown", "Unknown", "UNKNOWN",
    "нет данных", "не указано", "неизвестно",
    "-", "—", "n/a", "na", "null", "None"
}


def normalize_missing(x):
    if x is None:
        return np.nan
    if isinstance(x, float) and np.isnan(x):
        return np.nan
    s = str(x).strip()
    if s in MISSING_TOKENS:
        return np.nan
    return x


def to_float_safe(x):

    if x is None or (isinstance(x, float) and np.isnan(x)):
        return np.nan
    s = str(x).strip()
    if s in MISSING_TOKENS:
        return np.nan
    s = s.replace(",", ".")

    m = re.match(r"^\s*(-?\d+(?:\.\d+)?)\s*[-–—]\s*(-?\d+(?:\.\d+)?)\s*$", s)
    if m:
        return (float(m.group(1)) + float(m.group(2))) / 2.0

    m2 = re.search(r"-?\d+(?:\.\d+)?", s)
    if not m2:
        return np.nan
    try:
        return float(m2.group(0))
    except ValueError:
        return np.nan


def parse_date_safe(x):
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return pd.NaT
    s = str(x).strip()
    if s in MISSING_TOKENS:
        return pd.NaT
    return pd.to_datetime(s, errors="coerce", dayfirst=True)


def drop_high_missing_cols(df: pd.DataFrame, threshold: float = 0.60, protect=None):
    protect = set(protect or [])
    miss = df.isna().mean()
    drop_cols = [c for c in df.columns if (
        miss[c] > threshold and c not in protect)]
    return df.drop(columns=drop_cols, errors="ignore"), drop_cols


def ensure_patient_id_str(df: pd.DataFrame):
    if "patient_id" in df.columns:
        df["patient_id"] = (
            df["patient_id"].astype(str)
            .str.extract(r"(\d+)", expand=False)
            .fillna(df["patient_id"].astype(str))
        )
    return df


def standard_clean_df(df: pd.DataFrame):
    df = df.copy()
    ddf = df.apply(lambda col: col.map(normalize_missing))
    df = ensure_patient_id_str(df)
    if "visit_date_start" in df.columns:
        df["visit_date_start_dt"] = df["visit_date_start"].map(parse_date_safe)
    else:
        df["visit_date_start_dt"] = pd.NaT
    return df


def build_numeric_df(df: pd.DataFrame, min_numeric_fraction: float = 0.20, exclude=None):

    exclude = set(exclude or [])
    num_cols = []
    out = {}

    for c in df.columns:
        if c in exclude:
            continue
        ser = df[c].map(to_float_safe)
        if ser.notna().mean() >= min_numeric_fraction:
            num_cols.append(c)
            out[c] = ser

    df_num = pd.DataFrame(out, index=df.index)
    return df_num, num_cols


def select_patient_rows(df: pd.DataFrame, patient_id: str, mode="latest"):
    pid = str(patient_id)
    if "patient_id" not in df.columns:
        raise ValueError("patient_id column not found.")
    idxs = df.index[df["patient_id"].astype(str) == pid].tolist()
    if not idxs:
        raise ValueError(f"patient_id={patient_id} not found.")

    if mode == "majority":
        return idxs

    sub = df.loc[idxs, ["visit_date_start_dt"]].copy()
    if sub["visit_date_start_dt"].notna().any():
        best = sub.sort_values("visit_date_start_dt").index[-1]
        return [best]
    return [idxs[-1]]
