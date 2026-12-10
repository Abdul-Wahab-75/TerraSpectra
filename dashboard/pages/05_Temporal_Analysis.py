"""
Page 5: Temporal Progression & Forecasting Boundaries (Pine Wilt Exploratory Module)
Author: Abdul (Backend & Dashboard Specialist)
Day 12 Integration: Visualizes longitudinal spectral trajectories, ATSI sensitivity,
and Sequential Mann-Kendall UFk/UBk abrupt change detection alongside scientific caveats.
"""

import os
import sys
import pandas as pd
import streamlit as st
import plotly.graph_objects as go

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "src")))
from forecasting.temporal_loader import get_temporal_feasibility_audit
from forecasting.trend_detector import sequential_mann_kendall_uf_ub, detect_first_crossing_day

try:
    st.set_page_config(page_title="Temporal Analysis — TerraSpectra", page_icon="⏳", layout="wide")
except Exception:
    pass

st.title("⏳ Temporal Disease Progression & Forecasting Boundary")
st.markdown("Longitudinal exploratory analysis of the secondary **Pine Wilt Disease** spectral time-series (11 dates, Day 0–36).")

audit = get_temporal_feasibility_audit()
st.warning(
    f"**Scientific Scope & Distinction:**\n"
    f"- **Primary Dataset ({audit['primary_dataset']}):** Cross-sectional snapshots — supports **disease classification**, NOT future forecasting.\n"
    f"- **Secondary Dataset ({audit['secondary_dataset']}):** {audit['domain_distinction']}. Contains {audit['temporal_sample_size']}.\n"
    f"- **Boundary:** {audit['forecasting_boundary']}"
)

tables_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "reports", "tables"))
temp_csv = os.path.join(tables_dir, "pine_wilt_temporal_indices.csv")
atsi_csv = os.path.join(tables_dir, "pine_wilt_atsi_ranking.csv")
mk_csv = os.path.join(tables_dir, "pine_wilt_mann_kendall_trends.csv")


def build_temporal_trajectory_figure(df_temp: pd.DataFrame, index_name: str) -> go.Figure:
    fig = go.Figure()
    palette = {"Young Needles (Specimen A)": "#2E7D32", "Mature Needles (Specimen B)": "#E65100"}
    for sp, grp in df_temp.groupby("specimen_name"):
        g = grp.sort_values("days_elapsed")
        fig.add_trace(go.Scatter(
            x=g["days_elapsed"], y=g[index_name],
            mode="lines+markers", name=sp,
            line=dict(color=palette.get(sp, "#1565C0"), width=2.5),
            text=g["date"], hovertemplate="Date: %{text}<br>Day %{x}<br>Value: %{y:.4f}<extra></extra>"
        ))
    fig.update_layout(
        title=f"Longitudinal Trajectory: {index_name} (Pine Wilt Days 0–36)",
        xaxis_title="Days Elapsed Since First Observation",
        yaxis_title=f"{index_name} Index",
        template="plotly_white", height=420
    )
    return fig


def build_sequential_mk_figure(df_temp: pd.DataFrame, specimen_name: str, index_name: str) -> go.Figure:
    g = df_temp[df_temp["specimen_name"] == specimen_name].sort_values("days_elapsed")
    days = g["days_elapsed"].to_numpy()
    ufk, ubk = sequential_mann_kendall_uf_ub(g[index_name].to_numpy())
    onset = detect_first_crossing_day(days, ufk, ubk)

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=days, y=ufk, mode="lines+markers", name="UFk (Forward)", line=dict(color="#D32F2F", width=2.5)))
    fig.add_trace(go.Scatter(x=days, y=ubk, mode="lines+markers", name="UBk (Backward)", line=dict(color="#1565C0", width=2.5, dash="dash")))
    fig.add_hline(y=1.96, line_dash="dot", line_color="gray", annotation_text="+1.96 (p=0.05)")
    fig.add_hline(y=-1.96, line_dash="dot", line_color="gray", annotation_text="-1.96 (p=0.05)")
    fig.add_vline(x=onset, line_dash="dashdot", line_color="#2E7D32", annotation_text=f"Crossing: Day {onset}")
    fig.update_layout(
        title=f"Sequential Mann-Kendall Abrupt Change ({index_name} — {specimen_name})",
        xaxis_title="Days Elapsed", yaxis_title="UFk / UBk Statistic",
        template="plotly_white", height=400
    )
    return fig


if os.path.exists(temp_csv) and os.path.exists(atsi_csv) and os.path.exists(mk_csv):
    df_temp = pd.read_csv(temp_csv)
    df_atsi = pd.read_csv(atsi_csv)
    df_mk = pd.read_csv(mk_csv)

    sel_index = st.selectbox("Select Optical Index to Explore:", df_atsi["spectral_index"].tolist())
    col1, col2 = st.columns([1.4, 1])
    with col1:
        st.plotly_chart(build_temporal_trajectory_figure(df_temp, sel_index), use_container_width=True)
    with col2:
        st.subheader("ATSI Temporal Sensitivity Leaderboard")
        st.dataframe(df_atsi, use_container_width=True)

    st.markdown("---")
    sel_specimen = st.radio("Select Specimen for Sequential Abrupt Change Detection:", df_temp["specimen_name"].unique().tolist(), horizontal=True)
    st.plotly_chart(build_sequential_mk_figure(df_temp, sel_specimen, sel_index), use_container_width=True)

    st.subheader("Mann-Kendall Monotonic Trend & Walk-Forward MAE Table")
    st.dataframe(df_mk, use_container_width=True)
else:
    st.info("Temporal analysis tables not yet generated. Run Prince and Shravani Day 12 scripts.")
