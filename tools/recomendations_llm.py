# tools/recomendations_llm.py
import os
import json
import re
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY", ""))


def make_json_safe(obj):
    if isinstance(obj, dict):
        return {k: make_json_safe(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [make_json_safe(v) for v in obj]
    elif hasattr(obj, "isoformat"):
        return obj.isoformat()
    elif hasattr(obj, "item"):
        return obj.item()
    else:
        return obj


SYSTEM_PROMPT = (
    "You are a cardiology assistant that provides EDUCATIONAL recommendations only. "
    "You do NOT diagnose and do NOT prescribe medications or dosing. "
    "Encourage clinician follow-up. If red flags exist, advise urgent care. "
    "Return ONLY valid JSON. No markdown. No code fences."
)


def _extract_json_from_text(text: str):

    if not text or not text.strip():
        return None

    t = text.strip()

    # Remove markdown code fences if present
    t = re.sub(r"^```json\s*", "", t, flags=re.IGNORECASE).strip()
    t = re.sub(r"^```\s*", "", t).strip()
    t = re.sub(r"\s*```$", "", t).strip()

    # If it's already JSON
    try:
        return json.loads(t)
    except Exception:
        pass

    # Try to find first {...} block
    start = t.find("{")
    end = t.rfind("}")
    if start != -1 and end != -1 and end > start:
        candidate = t[start:end + 1]
        try:
            return json.loads(candidate)
        except Exception:
            return None

    return None


def _build_user_prompt(patient_data, phenotype_result, hypertensia_result):
    patient_data = make_json_safe(patient_data)
    phenotype_result = make_json_safe(phenotype_result)
    hypertensia_result = make_json_safe(hypertensia_result)
    return f"""
Inputs:
patient_data = {json.dumps(patient_data, ensure_ascii=False)}
phenotype_result = {json.dumps(phenotype_result, ensure_ascii=False)}
hypertensia_result = {json.dumps(hypertensia_result, ensure_ascii=False)}

Task:
Give patient-friendly cardiology recommendations in Russian.
Include:
- summary (key findings)
- lifestyle
- monitoring (how to measure BP + home log)
- tests_to_discuss (things to discuss with doctor)
- cluster_description (description of the cluster)
- doctor_questions
- red_flags_urgent
- disclaimer

take a note that:
“Cluster 0 represents a low-risk cardiometabolic phenotype characterized by younger age, near-normal blood pressure, preserved cardiac and renal function, and minimal clinical symptoms. This group likely corresponds to patients at an early stage of cardiovascular risk development.”
“Cluster 1 corresponds to a high-risk hypertensive phenotype with obesity, insulin resistance, and dyslipidemia. Despite preserved systolic function, these patients demonstrate severe arterial hypertension and metabolic derangements consistent with metabolic syndrome.”
“Cluster 2 identifies a metabolically severe phenotype characterized by obesity, pronounced insulin resistance, reduced renal function, elevated natriuretic peptides, and early signs of cardiac dysfunction, suggesting evolving heart failure and systemic organ involvement.”


Rules:
- Do NOT prescribe drugs or dosing.
- Do NOT state a diagnosis as a fact.
- Output ONLY valid JSON (no markdown, no explanations).
""".strip()


def generate_recommendations(patient_data, phenotype_result, hypertensia_result, model="gpt-4o-mini"):
    user_prompt = _build_user_prompt(
        patient_data, phenotype_result, hypertensia_result)

    # 1) First try
    resp = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.2
    )

    content = (resp.choices[0].message.content or "").strip()

    parsed = _extract_json_from_text(content)
    if parsed is not None:
        return parsed

    # 2) Auto-repair: ask model to convert its last answer into JSON only
    repair_prompt = f"""
        Convert the following text into STRICT valid JSON ONLY.
        No markdown. No code fences.
        Return JSON with keys:
        summary, lifestyle, monitoring, tests_to_discuss, doctor_questions, red_flags_urgent, disclaimer.

        TEXT TO CONVERT:
        {content}
        """.strip()

    resp2 = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": "Return ONLY valid JSON. No markdown."},
            {"role": "user", "content": repair_prompt},
        ],
        temperature=0
    )

    content2 = (resp2.choices[0].message.content or "").strip()
    parsed2 = _extract_json_from_text(content2)
    if parsed2 is not None:
        return parsed2
