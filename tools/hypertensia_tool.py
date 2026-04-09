# tools/hypertensia_tool.py
import json
import numpy as np
import pandas as pd
import joblib

from sklearn.impute import SimpleImputer
from sklearn.decomposition import PCA
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.feature_extraction import FeatureHasher

from .preprocess_tool import (
    standard_clean_df, drop_high_missing_cols, build_numeric_df, select_patient_rows, to_float_safe
)


def extract_hypertensia_stage_from_text(s: str) -> int:

    if s is None:
        return 0
    t = str(s).lower()
    m = pd.Series([t]).str.extract(
        r"гипертенз\w*\s*(\d)", expand=False).iloc[0]
    try:
        v = int(m) if pd.notna(m) else 0
    except Exception:
        v = 0
    return v if v in (1, 2, 3) else 0


class HypertensiaTool:
    def __init__(self, artifacts_dir="models/hypertensia"):
        self.artifacts_dir = artifacts_dir
        self.scaler = None
        self.pca = None
        self.hasher = None
        self.rf = None
        self.numeric_cols = None
        self.categorical_cols = None
        self.dropped_cols = None

    def fit(self, df: pd.DataFrame,
            missing_threshold=0.60,
            pca_variance=0.95,
            hash_dim=128,
            random_state=42):
        df = standard_clean_df(df)
        df, dropped = drop_high_missing_cols(
            df, threshold=missing_threshold,
            protect={"patient_id", "visit_date_start", "visit_date_end", "visit_date_start_dt",
                     "preliminary_diagnosis", "final_diagnosis"}
        )

        y = df["preliminary_diagnosis"].map(
            extract_hypertensia_stage_from_text).astype(int)

        # Numeric features (robust conversion)
        exclude = {"patient_id", "visit_date_start", "visit_date_end", "visit_date_start_dt",
                   "preliminary_diagnosis", "final_diagnosis"}
        df_num, num_cols = build_numeric_df(df, exclude=exclude)

        # Impute numeric (median)
        df_num = pd.DataFrame(SimpleImputer(strategy="median").fit_transform(df_num),
                              columns=df_num.columns, index=df_num.index)

        # Scale + PCA on numeric
        self.scaler = StandardScaler().fit(df_num.values)
        X_scaled = self.scaler.transform(df_num.values)

        self.pca = PCA(n_components=pca_variance,
                       random_state=random_state).fit(X_scaled)
        X_num_pca = self.pca.transform(X_scaled)

        # Categorical columns: remaining object columns excluding target/leakage
        cat_cols = [c for c in df.columns if df[c].dtype == "object"]
        # keep only true categoricals
        cat_cols = [c for c in cat_cols if c not in exclude]
        for c in cat_cols:
            df[c] = df[c].fillna("unknown").astype(str).str.strip()

        # Embedding for categorical columns using hashing (fixed-dim)
        self.hasher = FeatureHasher(n_features=hash_dim, input_type="string")
        cat_tokens = df[cat_cols].apply(
            lambda r: [f"{k}={v}" for k, v in r.items()], axis=1)
        X_cat = self.hasher.transform(cat_tokens).toarray()

        # Final X
        X = np.hstack([X_num_pca, X_cat])

        # RandomForest
        self.rf = RandomForestClassifier(
            n_estimators=600,
            random_state=random_state,
            class_weight="balanced",
            max_depth=None,
            min_samples_split=2,
            n_jobs=-1
        )
        self.rf.fit(X, y)

        self.numeric_cols = list(df_num.columns)
        self.categorical_cols = cat_cols
        self.dropped_cols = dropped
        return self

    def save(self):
        import os
        os.makedirs(self.artifacts_dir, exist_ok=True)
        joblib.dump(self.scaler, f"{self.artifacts_dir}/scaler.joblib")
        joblib.dump(self.pca, f"{self.artifacts_dir}/pca.joblib")
        joblib.dump(self.hasher, f"{self.artifacts_dir}/hasher.joblib")
        joblib.dump(self.rf, f"{self.artifacts_dir}/rf.joblib")
        with open(f"{self.artifacts_dir}/numeric_cols.json", "w", encoding="utf-8") as f:
            json.dump(self.numeric_cols, f, ensure_ascii=False, indent=2)
        with open(f"{self.artifacts_dir}/categorical_cols.json", "w", encoding="utf-8") as f:
            json.dump(self.categorical_cols, f, ensure_ascii=False, indent=2)
        with open(f"{self.artifacts_dir}/dropped_cols.json", "w", encoding="utf-8") as f:
            json.dump(self.dropped_cols, f, ensure_ascii=False, indent=2)

    def load(self):
        self.scaler = joblib.load(f"{self.artifacts_dir}/scaler.joblib")
        self.pca = joblib.load(f"{self.artifacts_dir}/pca.joblib")
        self.hasher = joblib.load(f"{self.artifacts_dir}/hasher.joblib")
        self.rf = joblib.load(f"{self.artifacts_dir}/rf.joblib")
        with open(f"{self.artifacts_dir}/numeric_cols.json", "r", encoding="utf-8") as f:
            self.numeric_cols = json.load(f)
        with open(f"{self.artifacts_dir}/categorical_cols.json", "r", encoding="utf-8") as f:
            self.categorical_cols = json.load(f)
        with open(f"{self.artifacts_dir}/dropped_cols.json", "r", encoding="utf-8") as f:
            self.dropped_cols = json.load(f)
        return self

    def predict_stage_for_patient(self, df_all: pd.DataFrame, patient_id: str, mode="latest"):
        if any(x is None for x in [self.scaler, self.pca, self.hasher, self.rf, self.numeric_cols, self.categorical_cols]):
            raise RuntimeError(
                "HypertensiaTool not loaded/fitted. Call load() or fit().")

        df = standard_clean_df(df_all)
        df = df.drop(columns=[c for c in (
            self.dropped_cols or []) if c in df.columns], errors="ignore")

        idxs = select_patient_rows(df, patient_id, mode=mode)

        # Numeric fixed schema
        Xn = pd.DataFrame(index=idxs, columns=self.numeric_cols, dtype=float)
        for c in self.numeric_cols:
            if c in df.columns:
                Xn[c] = df.loc[idxs, c].map(to_float_safe)
            else:
                Xn[c] = np.nan
        # median impute using training means as fallback (stable)
        Xnv = Xn.values.astype(float)
        # fill NaN with scaler mean (ok since PCA uses scaled values)
        means = getattr(self.scaler, "mean_", None)
        if means is not None:
            inds = np.where(np.isnan(Xnv))
            Xnv[inds] = np.take(means, inds[1])

        X_scaled = self.scaler.transform(Xnv)
        X_num_pca = self.pca.transform(X_scaled)

        # Categorical hashing
        cat_df = pd.DataFrame(index=idxs)
        for c in self.categorical_cols:
            cat_df[c] = df.loc[idxs, c].fillna("unknown").astype(
                str).str.strip() if c in df.columns else "unknown"
        cat_tokens = cat_df.apply(
            lambda r: [f"{k}={v}" for k, v in r.items()], axis=1)
        X_cat = self.hasher.transform(cat_tokens).toarray()

        X = np.hstack([X_num_pca, X_cat])

        preds = self.rf.predict(X).astype(int)

        if mode == "majority" and len(preds) > 1:
            vals, cnt = np.unique(preds, return_counts=True)
            stage = int(vals[np.argmax(cnt)])
        else:
            stage = int(preds[0])

        proba = None
        if hasattr(self.rf, "predict_proba"):
            p = self.rf.predict_proba(X)
            # return proba for the selected output row (or majority row 0)
            proba = [float(x) for x in p[0]]

        return {"patient_id": str(patient_id), "hypertensia_stage": stage, "stage_proba": proba, "rows_used": idxs}
