# tools/phenotype_tool.py
import json
import numpy as np
import pandas as pd
import joblib

from sklearn.impute import SimpleImputer, KNNImputer
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.cluster import KMeans

from .preprocess_tool import (
    standard_clean_df, drop_high_missing_cols, build_numeric_df, select_patient_rows
)


class PhenotypeTool:
    def __init__(self, artifacts_dir="models/phenotype"):
        self.artifacts_dir = artifacts_dir
        self.scaler = None
        self.pca = None
        self.kmeans = None
        self.numeric_cols = None
        self.dropped_cols = None

    def fit(self, df: pd.DataFrame, missing_threshold=0.60, knn_neighbors=5,
            pca_variance=0.80, n_clusters=3, random_state=42):
        df = standard_clean_df(df)
        df, dropped = drop_high_missing_cols(
            df, threshold=missing_threshold,
            protect={"patient_id", "visit_date_start",
                     "visit_date_end", "visit_date_start_dt"}
        )

        # Build numeric matrix (exclude IDs/text)
        exclude = {"patient_id", "visit_date_start", "visit_date_end", "visit_date_start_dt",
                   "preliminary_diagnosis", "final_diagnosis", "complaints_main", "echocg", "blood_biochem"}
        df_num, num_cols = build_numeric_df(df, exclude=exclude)

        # Blocks like your notebook (subset intersection)
        cardiac_block = [
            "lvef", "lvdd", "pro_bnp", "heart_rate", "pulse",
            "bp_arm_dex_upper", "bp_arm_dex_lower", "bp_arm_sin_upper", "bp_arm_sin_lower",
            "bp_leg_dex_upper", "bp_leg_dex_lower", "bp_leg_sin_upper", "bp_leg_sin_lower",
            "lpi_dex", "lpi_sin", "bmi", "weight_kg", "height_cm",
            "ldl", "hdl", "total_cholesterol", "triglycerides", "glucose", "creatinine", "urea", "gfr_ckd_epi"
        ]
        cardiac_block = [c for c in cardiac_block if c in df_num.columns]
        rest = [c for c in df_num.columns if c not in cardiac_block]

        # KNN for the correlated block, median for the rest
        if cardiac_block:
            df_num[cardiac_block] = KNNImputer(
                n_neighbors=knn_neighbors).fit_transform(df_num[cardiac_block])
        if rest:
            df_num[rest] = SimpleImputer(
                strategy="median").fit_transform(df_num[rest])

        # scale + PCA + KMeans
        self.scaler = StandardScaler().fit(df_num.values)
        X_scaled = self.scaler.transform(df_num.values)

        self.pca = PCA(n_components=pca_variance,
                       random_state=random_state).fit(X_scaled)
        X_pca = self.pca.transform(X_scaled)

        self.kmeans = KMeans(n_clusters=n_clusters, n_init=20,
                             random_state=random_state).fit(X_pca)

        self.numeric_cols = list(df_num.columns)
        self.dropped_cols = dropped
        return self

    def save(self):
        import os
        os.makedirs(self.artifacts_dir, exist_ok=True)
        joblib.dump(self.scaler, f"{self.artifacts_dir}/scaler.joblib")
        joblib.dump(self.pca, f"{self.artifacts_dir}/pca.joblib")
        joblib.dump(self.kmeans, f"{self.artifacts_dir}/kmeans.joblib")
        with open(f"{self.artifacts_dir}/numeric_cols.json", "w", encoding="utf-8") as f:
            json.dump(self.numeric_cols, f, ensure_ascii=False, indent=2)
        with open(f"{self.artifacts_dir}/dropped_cols.json", "w", encoding="utf-8") as f:
            json.dump(self.dropped_cols, f, ensure_ascii=False, indent=2)

    def load(self):
        self.scaler = joblib.load(f"{self.artifacts_dir}/scaler.joblib")
        self.pca = joblib.load(f"{self.artifacts_dir}/pca.joblib")
        self.kmeans = joblib.load(f"{self.artifacts_dir}/kmeans.joblib")
        with open(f"{self.artifacts_dir}/numeric_cols.json", "r", encoding="utf-8") as f:
            self.numeric_cols = json.load(f)
        with open(f"{self.artifacts_dir}/dropped_cols.json", "r", encoding="utf-8") as f:
            self.dropped_cols = json.load(f)
        return self

    def predict_cluster_for_patient(self, df_all: pd.DataFrame, patient_id: str, mode="latest"):
        """
        Returns exact phenotype cluster for a patient.
        mode: latest | majority
        """
        if any(x is None for x in [self.scaler, self.pca, self.kmeans, self.numeric_cols]):
            raise RuntimeError(
                "PhenotypeTool not loaded/fitted. Call load() or fit().")

        df = standard_clean_df(df_all)
        # drop columns that were dropped during training (to keep schema stable)
        df = df.drop(columns=[c for c in (
            self.dropped_cols or []) if c in df.columns], errors="ignore")

        idxs = select_patient_rows(df, patient_id, mode=mode)

        # Build numeric with fixed feature list
        X = pd.DataFrame(index=idxs, columns=self.numeric_cols, dtype=float)
        for c in self.numeric_cols:
            if c in df.columns:
                # robust numeric conversion happens during build_numeric_df,
                # but here we need same conversion again:
                from .preprocess_tool import to_float_safe
                X[c] = df.loc[idxs, c].map(to_float_safe)
            else:
                X[c] = np.nan

        # Simple impute with training mean (stable for inference)
        Xv = X.values.astype(float)
        means = getattr(self.scaler, "mean_", None)
        if means is not None:
            inds = np.where(np.isnan(Xv))
            Xv[inds] = np.take(means, inds[1])
        X_scaled = self.scaler.transform(Xv)
        X_pca = self.pca.transform(X_scaled)
        labels = self.kmeans.predict(X_pca).astype(int)

        if mode == "majority" and len(labels) > 1:
            vals, cnt = np.unique(labels, return_counts=True)
            cluster = int(vals[np.argmax(cnt)])
        else:
            cluster = int(labels[0])

        return {"patient_id": str(patient_id), "phenotype_cluster": cluster, "rows_used": idxs}
