# agent.py
import pandas as pd
from typing import Dict, Any, Optional

from tools.phenotype_tool import PhenotypeTool
from tools.hypertensia_tool import HypertensiaTool
from tools.recomendations_llm import generate_recommendations
from tools.docx_extract_tool import extract_patient_from_docx


class CardioAgent:
    """
    Orchestrates:
      structured patient row -> phenotype cluster -> hypertensia stage -> LLM recommendations
    """

    def __init__(
        self,
        phenotype_artifacts_dir: str = "models/phenotype",
        hypertensia_artifacts_dir: str = "models/hypertensia",
    ):
        # load trained models/artifacts
        self.phenotype_tool = PhenotypeTool(
            artifacts_dir=phenotype_artifacts_dir).load()
        self.hypertensia_tool = HypertensiaTool(
            artifacts_dir=hypertensia_artifacts_dir).load()

    # -------------------------
    # Helpers
    # -------------------------

    @staticmethod
    def _get_patient_row_from_excel(
        df_all: pd.DataFrame,
        patient_id: str,
        mode: str = "latest"
    ) -> Dict[str, Any]:
        """
        Return ONE structured row dict for the patient.
        mode:
          - latest: latest visit_date_start
          - majority: (not used here, because LLM should see one clean row)
        """
        # Ensure patient_id comparable
        df = df_all.copy()
        df["patient_id"] = df["patient_id"].astype(str)

        rows = df[df["patient_id"] == str(patient_id)]
        if rows.empty:
            raise ValueError(f"patient_id={patient_id} not found")

        if mode == "latest" and "visit_date_start" in df.columns:
            # robust sort (works even if some dates are invalid)
            rows = rows.copy()
            rows["visit_date_start_dt"] = pd.to_datetime(
                rows["visit_date_start"], errors="coerce", dayfirst=True)
            rows = rows.sort_values("visit_date_start_dt")
            row = rows.iloc[-1]
        else:
            row = rows.iloc[-1]

        # Convert to plain dict for LLM/tool usage
        return row.to_dict()

    @staticmethod
    def make_json_safe(obj):
        """
        Convert non-JSON-serializable objects (datetime, Timestamp, numpy types)
        into safe Python primitives for LLM.
        """
        if isinstance(obj, dict):
            return {k: CardioAgent.make_json_safe(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [CardioAgent.make_json_safe(v) for v in obj]
        elif hasattr(obj, "isoformat"):  # datetime, Timestamp
            return obj.isoformat()
        elif hasattr(obj, "item"):  # numpy scalar
            return obj.item()
        else:
            return obj

    # -------------------------
    # Main agent run
    # -------------------------

    def run_for_patient(
        self,
        df_all: pd.DataFrame,
        patient_id: str,
        mode: str = "latest",
        llm_model: str = "gpt-4o-mini",
    ) -> Dict[str, Any]:
        """
        Returns final JSON with:
          - phenotype result
          - hypertensia result
          - LLM recommendations
        """
        # 1) take a single row to show the LLM "the consultation"
        patient_row = self._get_patient_row_from_excel(
            df_all, patient_id, mode=mode)
        patient_row = CardioAgent.make_json_safe(patient_row)

        # 2) ML tools (they internally handle latest/majority properly)
        phenotype_out = self.phenotype_tool.predict_cluster_for_patient(
            df_all, patient_id, mode=mode)
        hypertensia_out = self.hypertensia_tool.predict_stage_for_patient(
            df_all, patient_id, mode=mode)

        # 3) LLM recommendations (based on full row + model outputs)
        recommendations = generate_recommendations(
            patient_data=patient_row,
            phenotype_result=phenotype_out,
            hypertensia_result=hypertensia_out,
            model=llm_model
        )

        # 4) Final response
        return {
            "patient_id": str(patient_id),
            "mode": mode,
            "phenotype": phenotype_out,
            "hypertensia": hypertensia_out,
            "recommendations": recommendations
        }

    def run_from_docx(self, docx_path: str, llm_model: str = "gpt-4o-mini") -> dict:
        # 1) extract structured row from docx
        patient_row = extract_patient_from_docx(docx_path, model=llm_model)

        # 2) build a 1-row dataframe (so tools can use same interface)
        df_one = pd.DataFrame([patient_row])

        patient_id = str(df_one.loc[0, "patient_id"])

        # 3) phenotype + hypertensia (tools expect df)
        phenotype_out = self.phenotype_tool.predict_cluster_for_patient(
            df_one, patient_id, mode="latest")
        hypertensia_out = self.hypertensia_tool.predict_stage_for_patient(
            df_one, patient_id, mode="latest")

        # 4) LLM recommendations (make JSON safe!)
        patient_row_safe = CardioAgent.make_json_safe(patient_row)

        recommendations = generate_recommendations(
            patient_data=patient_row_safe,
            phenotype_result=phenotype_out,
            hypertensia_result=hypertensia_out,
            model=llm_model,
        )

        return {
            "patient_id": patient_id,
            "input_docx": docx_path,
            "extracted": patient_row_safe,
            "phenotype": phenotype_out,
            "hypertensia": hypertensia_out,
            "recommendations": recommendations,
        }

# -------------------------
# Example CLI usage
# -------------------------
# if __name__ == "__main__":
#     df = pd.read_excel("all_years_data.xlsx")
#     agent = CardioAgent()

#     result = agent.run_for_patient(df_all=df, patient_id="12", mode="latest")
#     print(result)
