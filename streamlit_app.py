import os
import json
import base64
import tempfile
from typing import Any, Dict

import pandas as pd
import streamlit as st

from agent import CardioAgent  # your existing agent


# -----------------------------
# JSON safety
# -----------------------------
def json_safe(obj: Any) -> Any:
    if isinstance(obj, dict):
        return {k: json_safe(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [json_safe(v) for v in obj]
    if hasattr(obj, "isoformat"):
        try:
            return obj.isoformat()
        except Exception:
            pass
    if hasattr(obj, "item"):
        try:
            return obj.item()
        except Exception:
            pass
    return obj


def pretty_json(obj: Any) -> str:
    return json.dumps(json_safe(obj), ensure_ascii=False, indent=2)


def kv_table(d: Dict[str, Any]) -> pd.DataFrame:
    rows = []
    for k, v in (d or {}).items():
        if isinstance(v, (dict, list)):
            v = json.dumps(json_safe(v), ensure_ascii=False)
        rows.append({"field": k, "value": v})
    return pd.DataFrame(rows)


# -----------------------------
# Image helper (optional hero image)
# -----------------------------
def img_to_base64(path: str) -> str:
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


# -----------------------------
# Agent (cached)
# -----------------------------
@st.cache_resource
def load_agent():
    return CardioAgent()


# -----------------------------
# UI Theme
# -----------------------------
def set_theme(hero_img_path: str | None = None):
    st.set_page_config(
        page_title="Cardio Assistant",
        page_icon="🫀",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    hero_img_css = ""
    if hero_img_path and os.path.exists(hero_img_path):
        b64 = img_to_base64(hero_img_path)
        hero_img_css = f"""
        .hero-img {{
            background-image: url("data:image/png;base64,{b64}");
            background-size: cover;
            background-position: center;
            border-radius: 22px;
            min-height: 320px;
            border: 1px solid rgba(2, 32, 71, 0.08);
        }}
        """

    st.markdown(
        f"""
        <style>
        :root {{
          --bg: #f6fbff;
          --card: rgba(255,255,255,0.85);
          --stroke: rgba(2, 32, 71, 0.10);
          --text: #0b1220;
          --muted: rgba(11,18,32,0.55);
          --blue1: #bfe3f6;
          --blue2: #78c3e8;
          --blue3: #2c8dbf;
          --accent: #2a7fb2;
        }}

        html, body, [class*="css"] {{
          font-family: ui-sans-serif, system-ui, -apple-system, Segoe UI, Roboto, Arial, "Noto Sans", "Liberation Sans", sans-serif;
        }}

        .stApp {{
          background: radial-gradient(1200px 600px at 20% 0%, rgba(191,227,246,0.85), rgba(246,251,255,1)),
                      radial-gradient(900px 500px at 80% 20%, rgba(120,195,232,0.28), rgba(246,251,255,0));
        }}

        /* Top navbar imitation */
        .nav {{
          display:flex; align-items:center; justify-content:space-between;
          padding: 14px 18px;
          border-radius: 18px;
          background: rgba(255,255,255,0.65);
          border: 1px solid var(--stroke);
          backdrop-filter: blur(10px);
          margin-bottom: 16px;
        }}
        .brand {{
          display:flex; align-items:center; gap:10px;
          font-weight: 800;
          color: var(--text);
        }}
        .brand-badge {{
          width:34px; height:34px; border-radius:12px;
          background: linear-gradient(135deg, var(--blue2), var(--blue3));
          display:flex; align-items:center; justify-content:center;
          color:white; font-weight:900;
          box-shadow: 0 10px 30px rgba(44,141,191,0.25);
        }}
        .navlinks {{
          display:flex; gap:18px; color: var(--muted); font-weight:600;
        }}
        .cta {{
          padding: 10px 14px;
          border-radius: 999px;
          background: white;
          border: 1px solid var(--stroke);
          font-weight: 700;
          color: var(--accent);
        }}

        /* Hero */
        .hero {{
          border-radius: 26px;
          border: 1px solid var(--stroke);
          background: linear-gradient(135deg, rgba(255,255,255,0.82), rgba(255,255,255,0.55));
          backdrop-filter: blur(10px);
          padding: 18px;
        }}
        .hero-title {{
          font-size: 2.1rem;
          font-weight: 900;
          line-height: 1.05;
          color: var(--text);
          margin-bottom: 10px;
        }}
        .hero-sub {{
          color: var(--muted);
          font-weight: 600;
          margin-bottom: 16px;
        }}
        .pill {{
          display:inline-flex; align-items:center; gap:8px;
          border: 1px solid var(--stroke);
          border-radius: 999px;
          padding: 8px 12px;
          background: rgba(255,255,255,0.7);
          font-weight: 700;
          color: rgba(11,18,32,0.78);
          margin-right: 8px;
          margin-bottom: 8px;
        }}

        /* Cards */
        .card {{
          border: 1px solid var(--stroke);
          border-radius: 18px;
          background: var(--card);
          padding: 14px 14px;
          box-shadow: 0 18px 40px rgba(2,32,71,0.06);
        }}
        .card h4 {{
          margin: 0 0 6px 0;
          color: var(--text);
        }}
        .muted {{
          color: var(--muted);
        }}

        /* Stats row */
        .stats {{
          display:grid;
          grid-template-columns: repeat(4, minmax(0, 1fr));
          gap: 12px;
          margin-top: 12px;
        }}
        .stat {{
          border: 1px solid var(--stroke);
          border-radius: 16px;
          background: rgba(255,255,255,0.7);
          padding: 12px 14px;
        }}
        .stat .num {{ font-size: 1.35rem; font-weight: 900; color: var(--text); }}
        .stat .lbl {{ color: var(--muted); font-weight: 650; }}

        /* Hide Streamlit default header/footer */
        header[data-testid="stHeader"] {{ display: none; }}
        footer {{ display: none; }}

        /* Buttons nicer */
        .stButton>button {{
          border-radius: 999px !important;
          padding: 0.65rem 1rem !important;
          border: 1px solid var(--stroke) !important;
          font-weight: 800 !important;
        }}

        /* Tabs look */
        button[data-baseweb="tab"] {{
          border-radius: 999px !important;
          padding: 8px 14px !important;
        }}

        {hero_img_css}
        </style>
        """,
        unsafe_allow_html=True,
    )


# -----------------------------
# App
# -----------------------------
def main():
    # Change this to your local asset path:
    # hero_img_path = "assets/hero.png"
    # If you want to use the image you showed (in this chat), copy it into assets/hero.png.
    hero_img_path = "assets/hero.png"

    set_theme(hero_img_path=hero_img_path)

    # Top navbar style
    st.markdown(
        """
        <div class="nav">
          <div class="brand">
            <div class="brand-badge">🫀</div>
            <div>
              <div style="font-size:0.95rem; font-weight:900;">Cardio Specialist Assistant</div>
              <div style="font-size:0.82rem; color:rgba(11,18,32,0.55); font-weight:650;">DOCX → ML → Recommendations</div>
            </div>
          </div>
          <div class="navlinks">
            <div>Home</div><div>Services</div><div>About</div><div>Docs</div>
          </div>
          <div class="cta">Run Consultation</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Sidebar settings
    with st.sidebar:
        st.header("⚙️ Settings")
        llm_model = st.selectbox(
            "LLM model",
            ["gpt-4o-mini", "gpt-4.1-mini", "gpt-4o"],
            index=0,
        )
        show_debug = st.toggle("Show debug", value=False)
        st.markdown("---")
        st.caption("UI inspired by a hospital landing-page style.")

    # Hero section
    left, right = st.columns([1.15, 1])

    with left:
        st.markdown(
            """
            <div class="hero">
              <div class="hero-title">Premium Cardiology<br/>Assistant for Clinical Summaries</div>
              <div class="hero-sub">
                Upload a consultation <b>.docx</b>, extract structured data, predict <b>phenotype</b> + <b>hypertension stage</b>,
                and generate patient-friendly recommendations.
              </div>
              <div>
                <span class="pill">✅ Structured extraction</span>
                <span class="pill">✅ Phenotype clustering</span>
                <span class="pill">✅ HT stage prediction</span>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            """
            <div class="stats">
              <div class="stat"><div class="num">4</div><div class="lbl">Pipeline steps</div></div>
              <div class="stat"><div class="num">2</div><div class="lbl">ML models</div></div>
              <div class="stat"><div class="num">1</div><div class="lbl">DOCX input</div></div>
              <div class="stat"><div class="num">JSON</div><div class="lbl">Structured output</div></div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown("")

        uploaded = st.file_uploader(
            "Upload cardiology consultation (.docx)", type=["docx"])
        run_btn = st.button("🚀 Run Agent", type="primary",
                            use_container_width=True, disabled=(uploaded is None))

    with right:
        if os.path.exists(hero_img_path):
            st.markdown('<div class="hero-img"></div>', unsafe_allow_html=True)
        else:
            st.markdown(
                """
                <div class="card">
                  <h4>Optional: add hero image</h4>
                  <div class="muted">
                    Create folder <code>assets/</code> and put an image as <code>assets/hero.png</code>.
                    It will appear here.
                  </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.markdown("")
        st.markdown(
            """
            <div class="card">
              <h4>Pipeline Overview</h4>
              <div class="muted">
                1) DOCX → extraction<br/>
                2) phenotype cluster<br/>
                3) hypertensia stage<br/>
                4) LLM recommendations
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    if uploaded is None:
        st.info("Upload a DOCX to start.")
        return

    # Save file for the agent (agent expects a path)
    with tempfile.TemporaryDirectory() as tmpdir:
        docx_path = os.path.join(tmpdir, uploaded.name)
        with open(docx_path, "wb") as f:
            f.write(uploaded.getbuffer())

        if run_btn:
            st.markdown("---")
            st.subheader("🧠 Running...")

            progress = st.progress(0)
            status = st.empty()

            try:
                status.write("Loading agent artifacts…")
                agent = load_agent()
                progress.progress(20)

                status.write(
                    "Processing DOCX → Extract → Predict → Recommend…")
                progress.progress(45)

                # ✅ Your agent should return something like:
                # {
                #   "patient_id": ...,
                #   "extracted": {...},
                #   "phenotype": {...},
                #   "hypertensia": {...},
                #   "recommendations": {...}
                # }
                result = agent.run_from_docx(docx_path, llm_model=llm_model)
                result = json_safe(result)

                progress.progress(90)
                status.success("✅ Done")
                progress.progress(100)

            except Exception as e:
                status.error("❌ Failed")
                st.exception(e)
                return

            # Results summary
            st.markdown("---")
            st.subheader("📌 Results Summary")

            phenotype = result.get("phenotype", {}) or {}
            hypertensia = result.get("hypertensia", {}) or {}

            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Patient ID", str(result.get("patient_id", "unknown")))
            c2.metric("Phenotype Cluster", str(
                phenotype.get("phenotype_cluster", "-")))
            c3.metric("Hypertensia Stage", str(
                hypertensia.get("hypertensia_stage", "-")))
            c4.metric("LLM model", llm_model)

            # Pretty tabs
            tab1, tab2, tab3, tab4 = st.tabs(
                ["📋 Extracted Table", "🧪 ML Outputs",
                    "📝 Recommendations", "🧾 Full JSON"]
            )

            with tab1:
                extracted = result.get("extracted", {}) or {}
                st.markdown("#### Structured data (key/value)")
                st.dataframe(kv_table(extracted),
                             use_container_width=True, height=520)

                st.download_button(
                    "⬇️ Download extracted.json",
                    data=pretty_json(extracted).encode("utf-8"),
                    file_name="extracted.json",
                    mime="application/json",
                    use_container_width=True,
                )

            with tab2:
                st.markdown("#### Phenotype tool output")
                st.json(phenotype, expanded=True)

                st.markdown("#### Hypertensia tool output")
                st.json(hypertensia, expanded=True)

                if hypertensia.get("stage_proba") is not None:
                    st.markdown("#### Stage probabilities")
                    proba = hypertensia["stage_proba"]
                    dfp = pd.DataFrame(
                        {"stage": list(range(len(proba))), "probability": proba})
                    st.dataframe(dfp, use_container_width=True)

            with tab3:
                rec = result.get("recommendations", {}) or {}
                st.markdown("#### Recommendations")
                if isinstance(rec, dict):
                    # show common sections if you return them
                    for k in ["summary", "lifestyle", "monitoring", "tests_to_discuss", "doctor_questions", "red_flags_urgent", "disclaimer"]:
                        if k in rec:
                            st.markdown(f"**{k}**")
                            st.write(rec[k])
                    st.markdown("---")
                    st.markdown("**Full recommendations JSON**")
                    st.json(rec, expanded=False)
                else:
                    st.write(rec)

                st.download_button(
                    "⬇️ Download recommendations.json",
                    data=pretty_json(rec).encode("utf-8"),
                    file_name="recommendations.json",
                    mime="application/json",
                    use_container_width=True,
                )

            with tab4:
                st.code(pretty_json(result), language="json")
                st.download_button(
                    "⬇️ Download full_output.json",
                    data=pretty_json(result).encode("utf-8"),
                    file_name="full_output.json",
                    mime="application/json",
                    use_container_width=True,
                )

            if show_debug:
                st.markdown("---")
                st.subheader("🧾 Debug")
                st.write("DOCX path:", docx_path)
                st.write("Keys:", list(result.keys()))


if __name__ == "__main__":
    main()
