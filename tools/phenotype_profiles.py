import json
import numpy as np
import pandas as pd

from scipy.stats import zscore
from collections import defaultdict

from .phenotype_tool import PhenotypeTool
from .preprocess_tool import standard_clean_df, to_float_safe


# -----------------------------
# Helper: clean numeric again
# -----------------------------
def rebuild_numeric_matrix(df, numeric_cols):
    X = pd.DataFrame(index=df.index, columns=numeric_cols, dtype=float)
    for c in numeric_cols:
        if c in df.columns:
            X[c] = df[c].map(to_float_safe)
        else:
            X[c] = np.nan
    return X


# -----------------------------
# Main profiling function
# -----------------------------
def generate_phenotype_profiles(
    df_all: pd.DataFrame,
    phenotype_tool: PhenotypeTool,
    top_k_features: int = 6,
    z_threshold: float = 0.8
) -> dict:
    """
    Returns a dict:
      cluster_id -> {
        label,
        key_features,
        summary
      }
    """

    # 1) Clean base dataframe
    df = standard_clean_df(df_all)

    # 2) Drop columns dropped during training
    if phenotype_tool.dropped_cols:
        df = df.drop(
            columns=[c for c in phenotype_tool.dropped_cols if c in df.columns],
            errors="ignore"
        )

    # 3) Rebuild numeric matrix (exact same columns)
    X = rebuild_numeric_matrix(df, phenotype_tool.numeric_cols)

    # 4) Impute using training scaler means
    Xv = X.values.astype(float)
    means = phenotype_tool.scaler.mean_
    inds = np.where(np.isnan(Xv))
    Xv[inds] = np.take(means, inds[1])

    # 5) Scale → PCA → clusters
    X_scaled = phenotype_tool.scaler.transform(Xv)
    X_pca = phenotype_tool.pca.transform(X_scaled)
    clusters = phenotype_tool.kmeans.predict(X_pca)

    df_num = pd.DataFrame(
        Xv, columns=phenotype_tool.numeric_cols, index=df.index)
    df_num["cluster"] = clusters

    # 6) Per-cluster medians
    cluster_medians = df_num.groupby("cluster").median()

    # 7) Global medians (baseline)
    global_median = df_num.drop(columns="cluster").median()

    # 8) Z-score differences to find distinguishing features
    profiles = {}

    for cluster_id in sorted(cluster_medians.index):
        diffs = cluster_medians.loc[cluster_id] - global_median
        diffs_z = pd.Series(
            zscore(diffs.fillna(0)),
            index=diffs.index
        )

        important = diffs_z[diffs_z.abs() >= z_threshold]
        important = important.reindex(
            important.abs().sort_values(ascending=False).index
        )

        top_features = important.head(top_k_features)

        # human-readable feature descriptions
        key_features = []
        for f, z in top_features.items():
            direction = "Повышен" if z > 0 else "Снижен"
            key_features.append(f"{direction}: {humanize_feature_name(f)}")

        profiles[int(cluster_id)] = {
            "raw_features": top_features.to_dict(),
            "key_features": key_features,
        }

    # 9) Convert to LLM-friendly text
    llm_profiles = build_llm_profiles(profiles)

    return llm_profiles


# -----------------------------
# Human-readable names
# -----------------------------
def humanize_feature_name(col):
    mapping = {
        "bmi": "ИМТ",
        "bp_arm_dex_upper": "Систолическое АД",
        "bp_arm_dex_lower": "Диастолическое АД",
        "lvef": "Фракция выброса ЛЖ",
        "pro_bnp": "proBNP",
        "ldl": "LDL холестерин",
        "hdl": "HDL холестерин",
        "glucose": "Глюкоза",
        "heart_rate": "ЧСС",
    }
    return mapping.get(col, col.replace("_", " "))


# -----------------------------
# LLM-readable summaries
# -----------------------------
def build_llm_profiles(raw_profiles):
    """
    Turns numeric findings into short clinical-style explanations.
    """
    output = {}

    for cluster_id, data in raw_profiles.items():
        feats = data["key_features"]

        if any("ИМТ" in f or "LDL" in f for f in feats):
            label = "Метаболический фенотип"
            summary = (
                "Пациенты данного фенотипа чаще имеют признаки метаболических нарушений "
                "и факторов сердечно-сосудистого риска."
            )
        elif any("Фракция выброса" in f or "proBNP" in f for f in feats):
            label = "Кардиальный структурный фенотип"
            summary = (
                "Фенотип характеризуется изменениями насосной функции сердца "
                "и возможными признаками сердечной недостаточности."
            )
        else:
            label = "Функциональный / аритмический фенотип"
            summary = (
                "Пациенты чаще имеют функциональные или ритмологические жалобы "
                "без выраженных структурных изменений сердца."
            )

        output[str(cluster_id)] = {
            "label": label,
            "key_features": feats,
            "summary": summary
        }

    return output
