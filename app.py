"""
TerraSpectra Dashboard — Main Entry Point
Supports running directly from `main project/` via `streamlit run app.py` using
st.navigation so all 5 pages inside `dashboard/pages/` load seamlessly.
"""

import os
import sys
import streamlit as st

ROOT_DIR = os.path.abspath(os.path.dirname(__file__))
sys.path.insert(0, os.path.join(ROOT_DIR, "src"))

st.set_page_config(
    page_title="TerraSpectra — Hyperspectral Crop Disease Forecasting",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded"
)


def render_home():
    st.markdown("""
    <style>
        .main-header {
            background: linear-gradient(135deg, #1B5E20 0%, #2E7D32 100%);
            padding: 24px;
            border-radius: 12px;
            color: white;
            margin-bottom: 24px;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        }
        .main-header h1 { color: #FFFFFF !important; font-size: 2.2rem; font-weight: 700; margin: 0; }
        .main-header p { color: #C8E6C9; font-size: 1.05rem; margin-top: 6px; margin-bottom: 0; }
    </style>
    <div class="main-header">
        <h1>TerraSpectra: Hyperspectral Crop Disease Forecasting</h1>
        <p>Predictive Plant Pathology via Continuous Narrow-Band Spectroscopy (VNIR 400–1000 nm & SWIR 350–2400 nm)</p>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Specimens Audited", "293 Plants", "100% Verified")
    col2.metric("Spectral Bands", "180 Bands", "400.0 - 1000.0 nm")
    col3.metric("Champion Model Acc", "83.05%", "Macro F1: 0.8508")
    col4.metric("Severe Errors (|Δ|≥2)", "0 / 59", "Zero Multi-Stage Misses")

    st.markdown("### **Project Architectural Navigation**")
    st.info("""
    Use the sidebar navigation to explore all 5 interactive modules:
    - **01 Dataset Overview:** Specimen catalog, metadata, and `.mat` upload validation.
    - **02 Spectral Analysis:** Multi-class reflectance curves, variance envelopes, and differential spectra.
    - **03 Disease Prediction:** Explainable real-time severity diagnosis, Tree-Path feature attributions, history log, and Markdown report export.
    - **04 Model Performance:** 7-model benchmark leaderboard, confusion matrix, error-distance audit, permutation importance, and 1D-CNN dynamics.
    - **05 Temporal Analysis:** Pine Wilt longitudinal monitoring, ATSI sensitivity, Mann-Kendall $UF_k/UB_k$ abrupt change detection, and forecasting boundaries.
    """)


pg = st.navigation([
    st.Page(render_home, title="Home Overview", icon="🌿", default=True),
    st.Page("dashboard/pages/01_Dataset_Overview.py", title="Dataset Overview", icon="📂"),
    st.Page("dashboard/pages/02_Spectral_Analysis.py", title="Spectral Analysis", icon="📈"),
    st.Page("dashboard/pages/03_Disease_Prediction.py", title="Disease Prediction", icon="🧪"),
    st.Page("dashboard/pages/04_Model_Performance.py", title="Model Performance", icon="📊"),
    st.Page("dashboard/pages/05_Temporal_Analysis.py", title="Temporal Analysis", icon="⏳"),
])

with st.sidebar:
    st.markdown("### **TerraSpectra**")
    st.markdown("*Intelligent Hyperspectral Plant Health Monitoring*")
    st.markdown("---")
    st.caption("• Primary: **Tomato Bacterial Wilt (N=293)**")
    st.caption("• Secondary: **Pine Wilt Time-Series (11 dates)**")
    st.caption("• Team: **Meet | Prince | Shravani | Abdul**")

pg.run()
