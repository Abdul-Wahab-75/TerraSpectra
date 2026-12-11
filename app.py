"""
TerraSpectra Dashboard — Main Entry Point
Clean, beginner-friendly interface explaining hyperspectral crop disease detection
with minimal technical jargon.
"""

import os
import sys
import streamlit as st

ROOT_DIR = os.path.abspath(os.path.dirname(__file__))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)
if os.path.join(ROOT_DIR, "src") not in sys.path:
    sys.path.insert(0, os.path.join(ROOT_DIR, "src"))

from dashboard.components.ui_theme import apply_clean_theme

st.set_page_config(
    page_title="TerraSpectra — Smart Plant Health Check",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded"
)


def render_home():
    apply_clean_theme()
    st.markdown("""
    <div class="hero-card">
        <h1>🌿 TerraSpectra — Smart Plant Health Monitor</h1>
        <p>Detecting hidden bacterial wilt disease in tomato leaves before visible wilting starts.</p>
    </div>
    """, unsafe_allow_html=True)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Plants Studied", "293 Leaves", "5 health stages")
    c2.metric("Light Readings / Leaf", "180 Colors", "Visible + Invisible")
    c3.metric("Best Model Score", "83.1%", "Random Forest")
    c4.metric("Serious Mistakes", "0 / 59", "Never confuses Healthy & Severe")

    st.markdown("### How It Works (In 3 Simple Steps)")
    s1, s2, s3 = st.columns(3)
    with s1:
        st.markdown("""
        <div class="step-card">
            <h4>1. Scan Leaf Light</h4>
            <p>Special cameras measure 180 narrow light colors bouncing off a leaf — including invisible infrared light that human eyes cannot see.</p>
        </div>
        """, unsafe_allow_html=True)
    with s2:
        st.markdown("""
        <div class="step-card">
            <h4>2. Measure Plant Clues</h4>
            <p>We turn those 180 light readings into simple plant health signs like <strong>greenness</strong>, <strong>chlorophyll</strong>, <strong>water level</strong>, and <strong>early light stress</strong>.</p>
        </div>
        """, unsafe_allow_html=True)
    with s3:
        st.markdown("""
        <div class="step-card">
            <h4>3. Diagnose & Explain</h4>
            <p>Our Random Forest model predicts the exact disease stage (Level 0 to 4) in ~50 ms and clearly shows <strong>which clues caused that decision</strong>.</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("### Where to Look Next")
    st.info(
        "Use the left menu to walk through the project:\n"
        "- **Explore Data:** See how many healthy and sick plants we have and inspect any sample.\n"
        "- **Leaf Light Patterns:** Compare how healthy vs. sick leaves reflect light differently.\n"
        "- **Check a Plant:** Test a leaf live, see why the model gave its answer, and download a report.\n"
        "- **How Models Performed:** Compare all 7 models we tested and see why Random Forest won.\n"
        "- **Disease Over Time:** Explore a 36-day pine tree study showing early stress detection vs. future forecasting limits."
    )


pg = st.navigation([
    st.Page(render_home, title="Home Overview", icon="🌿", default=True),
    st.Page("dashboard/pages/01_Dataset_Overview.py", title="Explore Data", icon="📂"),
    st.Page("dashboard/pages/02_Spectral_Analysis.py", title="Leaf Light Patterns", icon="📈"),
    st.Page("dashboard/pages/03_Disease_Prediction.py", title="Check a Plant", icon="🧪"),
    st.Page("dashboard/pages/04_Model_Performance.py", title="How Models Performed", icon="📊"),
    st.Page("dashboard/pages/05_Temporal_Analysis.py", title="Disease Over Time", icon="⏳"),
])

with st.sidebar:
    st.markdown("### 🌿 **TerraSpectra**")
    st.caption("Plant Disease Monitoring using Hyperspectral Light")
    st.divider()
    st.caption("**Main Crop:** Tomato (293 plants)")
    st.caption("**Time Study:** Pine Wilt (11 dates)")
    st.caption("**Team:** Meet • Prince • Shravani • Abdul")

pg.run()
