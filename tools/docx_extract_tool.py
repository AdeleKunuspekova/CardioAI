# tools/docx_extract_tool.py
from tools.prompts_extract import SYSTEM_PROMPT, USER_PROMPT_TEMPLATE  # see section 2
import os
import re
import json
from typing import Dict, Any, List

from docx import Document
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

# ----- CONFIG -----
LLM_MODEL_NAME = "gpt-4o-mini"
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY", ""))

FIELDS: List[str] = [
    "patient_id", "age", "gender", "nationality", "visit_date_start", "visit_date_end",
    "complaints_main", "bp_max",
    "on_d_register", "d_register_place", "visit_type",
    "tbs", "botkin_disease", "hemotransfusions", "blood_donation", "bad_habits",
    "heredity", "allergy_history",
    "height_cm", "weight_kg", "bmi", "ppt",
    "radial_pulse", "a_dorsalis_pedis", "peripheral_edema", "breath", "rales",
    "respiratory_rate", "palpation_tenderness",
    "heart_dullness_boundaries", "heart_sounds", "systolic_murmur", "heart_rate", "pulse",
    "bp_arm_dex_upper", "bp_arm_dex_lower",
    "bp_arm_sin_upper", "bp_arm_sin_lower",
    "bp_leg_dex_upper", "bp_leg_dex_lower",
    "bp_leg_sin_upper", "bp_leg_sin_lower",
    "lpi_dex", "lpi_sin",
    "stool", "urination",
    "echocg", "lvef", "lvdd", "rsdla", "pericardium",
    "blood_biochem",
    "total_protein", "ldl", "hdl", "alt", "ast", "de_ritis_index",
    "total_cholesterol", "triglycerides", "glucose", "urea", "creatinine", "bilirubin_total",
    "tsh", "t3_free", "anti_tpo", "insulin", "pro_bnp", "fibrinogen", "inr", "pti",
    "gfr_ckd_epi", "creatinine_clearance_cg", "homa_ir", "homa_beta", "quicki",
    "preliminary_diagnosis", "final_diagnosis"
]


def docx_to_text(docx_path: str) -> str:
    doc = Document(docx_path)
    return "\n".join(p.text for p in doc.paragraphs if p.text.strip())


def filename_to_patient_id(file_name: str) -> str:
    m = re.findall(r"\d+", file_name)
    return m[0] if m else "unknown"


def _normalize_schema(data: Dict[str, Any], patient_id: str) -> Dict[str, str]:
    normalized = {}
    for field in FIELDS:
        if field == "patient_id":
            normalized[field] = str(patient_id)
            continue
        v = data.get(field, "unknown")
        if v is None or v == "":
            normalized[field] = "unknown"
        else:
            normalized[field] = str(v)
    return normalized


def call_extract_llm(consultation_text: str, file_name: str, model: str = LLM_MODEL_NAME) -> Dict[str, str]:
    user_prompt = USER_PROMPT_TEMPLATE.format(
        file_name=file_name,
        consultation_text=consultation_text
    )

    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0,
    )

    content = response.choices[0].message.content.strip()

    try:
        data = json.loads(content)
    except json.JSONDecodeError:
        start, end = content.find("{"), content.rfind("}")
        if start != -1 and end != -1:
            data = json.loads(content[start:end + 1])
        else:
            raise ValueError(f"LLM returned non-JSON:\n{content}")

    pid = filename_to_patient_id(file_name)
    return _normalize_schema(data, patient_id=pid)


def extract_patient_from_docx(docx_path: str, model: str = LLM_MODEL_NAME) -> Dict[str, str]:

    file_name = os.path.basename(docx_path)
    text = docx_to_text(docx_path)
    return call_extract_llm(text, file_name, model=model)
