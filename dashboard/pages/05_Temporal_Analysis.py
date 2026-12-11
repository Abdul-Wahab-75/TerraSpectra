"""
Page 5: Disease Over Time — Pine Wilt 36-Day Study
Explains longitudinal tracking clearly and honestly separates classification vs. forecasting.
"""

import os
import sys
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if base_dir not in sys.path:
    sys.path.insert(0, base_dir)
if os.path.join(base_dir, "src") not in sys.path:
    sys.path.insert(0, os.path.join(base_dir, "src"))

from forecasting.trend_detector import sequential_mann_kendall_uf_ub, detect_first_crossing_day
from dashboard.components.ui_theme import apply_clean_theme, plain_summary

try:
    st.set_page_config(page_title="Disease Over Time — TerraSpectra", page_icon="⏳", layout="wide")
except Exception:
    pass

apply_clean_theme()
st.title("⏳ Tracking Disease Over Time (36-Day Pine Study)")
plain_summary(
    "<strong>Why we included this page:</strong> Our main tomato dataset only has <strong>one photo per plant</strong>, so it tells us today's condition rather than predicting tomorrow. "
    "To test how light signals change <strong>over multiple days</strong>, we analyzed a second pine tree dataset tracked across <strong>11 dates (36 days)</strong>."
)

tables_dir = os.path.join(base_dir, "reports", "tables")
temp_csv = os.path.join(tables_dir, "pine_wilt_temporal_indices.csv")
atsi_csv = os.path.join(tables_dir, "pine_wilt_atsi_ranking.csv")
mk_csv = os.path.join(tables_dir, "pine_wilt_mann_kendall_trends.csv")

FRIENDLY_INDICES = {
    "MSI_SWIR": "Water Stress Signal (MSI)",
    "NDWI_SWIR": "Leaf Moisture Level (NDWI)",
    "NDVI": "Leaf Greenness (NDVI)",
    "PSRI": "Yellowing / Aging Stress (PSRI)",
    "CI_green": "Chlorophyll Amount",
    "WBI": "Water Balance (WBI)",
    "PRI": "Early Light Stress (PRI)",
    "NDRE": "Red-Edge Health (NDRE)",
}


def build_temporal_trajectory_figure(df_temp: pd.DataFrame, index_name: str) -> go.Figure:
    fig = go.Figure()
    palette = {"Young Needles (Specimen A)": "#2E7D32", "Mature Needles (Specimen B)": "#E65100"}
    friendly_sp = {"Young Needles (Specimen A)": "Young Needles", "Mature Needles (Specimen B)": "Mature Needles"}
    for sp, grp in df_temp.groupby("specimen_name"):
        g = grp.sort_values("days_elapsed")
        fig.add_trace(go.Scatter(
            x=g["days_elapsed"], y=g[index_name], mode="lines+markers",
            name=friendly_sp.get(sp, sp),
            line=dict(color=palette.get(sp, "#1565C0"), width=2.8),
            text=g["date"], hovertemplate="Date: %{text}<br>Day %{x}<br>Value: %{y:.3f}<extra></extra>"
        ))
    fig.update_layout(
        title=f"How {FRIENDLY_INDICES.get(index_name, index_name)} Changed Over 36 Days",
        xaxis_title="Days Since Study Started (Day 0 to Day 36)",
        yaxis_title="Signal Reading",
        height=390
    )
    return fig


def build_sequential_mk_figure(df_temp: pd.DataFrame, specimen_name: str, index_name: str) -> go.Figure:
    g = df_temp[df_temp["specimen_name"] == specimen_name].sort_values("days_elapsed")
    days = g["days_elapsed"].to_numpy()
    ufk, ubk = sequential_mann_kendall_uf_ub(g[index_name].to_numpy())
    onset = detect_first_crossing_day(days, ufk, ubk)

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=days, y=ufk, mode="lines+markers", name="Forward Trend", line=dict(color="#D32F2F", width=2.5)))
    fig.add_trace(go.Scatter(x=days, y=ubk, mode="lines+markers", name="Backward Reference", line=dict(color="#1565C0", width=2.5, dash="dash")))
    fig.add_vline(x=onset, line_dash="dashdot", line_color="#2E7D32", annotation_text=f"Change Starts: Day {onset}")
    fig.update_layout(
        title=f"Early Warning Shift Point — {FRIENDLY_INDICES.get(index_name, index_name)}",
        xaxis_title="Days Elapsed", yaxis_title="Trend Shift Score",
        height=360
    )
    return fig


if os.path.exists(temp_csv) and os.path.exists(atsi_csv) and os.path.exists(mk_csv):
    df_temp = pd.read_csv(temp_csv)
    df_atsi = pd.read_csv(atsi_csv)
    df_mk = pd.read_csv(mk_csv)

    c1, c2, c3 = st.columns(3)
    c1.metric("Dates Observed", "11 Visits", "Day 0 to Day 36")
    c2.metric("Fastest Changing Clue", "Water Stress (MSI)", "Sensitivity: 0.313")
    c3.metric("Strongest Clear Drop", "Greenness & Light Stress", "Mature needles (p = 0.003)")

    sel_index = st.selectbox(
        "Pick a plant clue to watch over time:",
        df_atsi["spectral_index"].tolist(),
        format_func=lambda k: FRIENDLY_INDICES.get(k, k)
    )

    col1, col2 = st.columns([1.4, 1])
    with col1:
        st.plotly_chart(build_temporal_trajectory_figure(df_temp, sel_index), width="stretch")
    with col2:
        st.subheader("Which Clues Changed Most Over Time?")
        atsi_clean = pd.DataFrame({
            "Plant Clue": [FRIENDLY_INDICES.get(x, x) for x in df_atsi["spectral_index"]],
            "Change Score": df_atsi["atsi_score"].round(3)
        })
        st.dataframe(atsi_clean, width="stretch")

    st.divider()
    sel_specimen = st.radio(
        "Which branch sample do you want to check for early shift?",
        df_temp["specimen_name"].unique().tolist(),
        horizontal=True,
        format_func=lambda s: "Young Needles" if "Young" in s else "Mature Needles"
    )
    st.plotly_chart(build_sequential_mk_figure(df_temp, sel_specimen, sel_index), width="stretch")

    st.caption(
        "Note: Because Pine Wilt is a forest tree disease with only 2 tracked branch samples in this public file, "
        "we use statistical trend tests rather than training a deep future forecaster."
    )

    photo_cmp = os.path.join(base_dir, "reports", "figures", "pine_wilt_visual_progression.png")
    if os.path.exists(photo_cmp):
        st.divider()
        st.subheader("📷 Real Camera Comparison: Why Normal Photos Miss Early Stress")
        st.image(photo_cmp, width="stretch")
        st.caption(
            "Pine Sample #77 on Day 15 vs. Day 30: to a normal RGB camera the needles still look green, "
            "while narrow-band hyperspectral readings already catch internal water/greenness drops."
        )
else:
    st.info("Time-series tables not generated yet.")
