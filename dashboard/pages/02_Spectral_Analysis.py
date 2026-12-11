"""
Page 2: Leaf Light Patterns — Healthy vs. Sick
Explains clearly how diseased leaves reflect light differently across wavelengths.
"""

import os
import sys
import numpy as np
import streamlit as st
import plotly.graph_objects as go

base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if base_dir not in sys.path:
    sys.path.insert(0, base_dir)
if os.path.join(base_dir, "src") not in sys.path:
    sys.path.insert(0, os.path.join(base_dir, "src"))

from data.loader import load_tomato_dataset_with_fallback, get_wavelength_grid
from dashboard.components.ui_theme import apply_clean_theme, plain_summary, FRIENDLY_STAGES

try:
    st.set_page_config(page_title="Leaf Light Patterns — TerraSpectra", page_icon="📈", layout="wide")
except Exception:
    pass

apply_clean_theme()
st.title("📈 Leaf Light Patterns: Healthy vs. Sick")
plain_summary(
    "<strong>Why this matters:</strong> Healthy leaves absorb red light for energy and bounce back strong invisible near-infrared light. "
    "As bacteria block water inside the leaf, brightness rises in yellow/red colors and drops in near-infrared."
)

X, y, df_meta, _ = load_tomato_dataset_with_fallback(base_dir)
wavelengths = get_wavelength_grid(180)
palette = ["#2E7D32", "#7CB342", "#FBC02D", "#FB8C00", "#D32F2F"]

tab1, tab2, tab3 = st.tabs(["🌈 Compare All 5 Health Stages", "🔍 Spot the Biggest Difference", "🖼️ Visual Light & Hotspot Maps"])

with tab1:
    fig = go.Figure()
    for lvl in range(5):
        lvl_data = X[y == lvl]
        fig.add_trace(go.Scatter(
            x=wavelengths, y=np.mean(lvl_data, axis=0), mode="lines",
            name=f"Level {lvl}: {FRIENDLY_STAGES[lvl]} ({len(lvl_data)})",
            line=dict(color=palette[lvl], width=2.8)
        ))

    fig.add_vrect(x0=400, x1=700, fillcolor="#FFF9C4", opacity=0.25, layer="below", line_width=0, annotation_text="Visible Colors (Pigments)")
    fig.add_vrect(x0=700, x1=750, fillcolor="#C8E6C9", opacity=0.3, layer="below", line_width=0, annotation_text="Transition Edge")
    fig.add_vrect(x0=750, x1=1000, fillcolor="#E3F2FD", opacity=0.3, layer="below", line_width=0, annotation_text="Invisible Infrared (Leaf Structure)")

    fig.update_layout(
        title="Average Light Reflected by Each Disease Stage",
        xaxis_title="Light Wavelength (nm) — Left = Visible Colors, Right = Invisible Infrared",
        yaxis_title="Reflected Light Amount",
        hovermode="x unified",
        height=470
    )
    st.plotly_chart(fig, width="stretch")

with tab2:
    c_a, c_b = st.columns(2)
    with c_a:
        lvl_a = st.selectbox("First Stage:", [0, 1, 2, 3, 4], index=0, format_func=lambda x: f"Level {x}: {FRIENDLY_STAGES[x]}")
    with c_b:
        lvl_b = st.selectbox("Compare With:", [0, 1, 2, 3, 4], index=4, format_func=lambda x: f"Level {x}: {FRIENDLY_STAGES[x]}")

    delta = np.mean(X[y == lvl_a], axis=0) - np.mean(X[y == lvl_b], axis=0)
    fig_d = go.Figure(go.Scatter(x=wavelengths, y=delta, mode="lines", line=dict(color="#1565C0", width=2.5)))
    fig_d.add_hline(y=0, line_dash="dash", line_color="#9CA3AF")
    max_idx = int(np.argmax(np.abs(delta)))
    fig_d.add_annotation(
        x=wavelengths[max_idx], y=delta[max_idx],
        text=f"Biggest gap at {wavelengths[max_idx]:.0f} nm",
        showarrow=True, arrowhead=2
    )
    fig_d.update_layout(
        title=f"Light Gap: {FRIENDLY_STAGES[lvl_a]} minus {FRIENDLY_STAGES[lvl_b]}",
        xaxis_title="Wavelength (nm)", yaxis_title="Difference in Reflected Light",
        height=420
    )
    st.plotly_chart(fig_d, width="stretch")

with tab3:
    fig_dir = os.path.join(base_dir, "reports", "figures")
    c_img1, c_img2 = st.columns(2)
    p_eda = os.path.join(fig_dir, "spectral_signatures_eda.png")
    p_imp = os.path.join(fig_dir, "wavelength_importance_profile.png")
    with c_img1:
        if os.path.exists(p_eda):
            st.image(p_eda, caption="Healthy vs. Sick Spectral Curves & Key Signal Zones", width="stretch")
    with c_img2:
        if os.path.exists(p_imp):
            st.image(p_imp, caption="Which Wavelengths Matter Most (Peak at 601 nm)", width="stretch")
