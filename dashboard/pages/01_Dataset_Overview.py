"""
Page 1: Explore Data — Plant Samples & Upload
Simple, clean explorer for the 293 Tomato Bacterial Wilt leaf samples.
"""

import os
import sys
import pandas as pd
import plotly.express as px
import streamlit as st

base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if base_dir not in sys.path:
    sys.path.insert(0, base_dir)
if os.path.join(base_dir, "src") not in sys.path:
    sys.path.insert(0, os.path.join(base_dir, "src"))

from data.loader import load_tomato_dataset_with_fallback, get_wavelength_grid
from data.validator import DataValidator
from preprocessing.spectral_reader import SpectralReader
from dashboard.components.ui_theme import apply_clean_theme, plain_summary, FRIENDLY_STAGES

try:
    st.set_page_config(page_title="Explore Data — TerraSpectra", page_icon="📂", layout="wide")
except Exception:
    pass

apply_clean_theme()
st.title("📂 Explore the Plant Dataset")
plain_summary("We studied <strong>293 tomato plants</strong> across <strong>5 stages</strong> — from completely Healthy (Level 0) to Severe Wilting (Level 4), including hidden early infection (Level 1).")

try:
    X, y, df_meta, source_mode = load_tomato_dataset_with_fallback(base_dir)
    df_meta = df_meta.copy()
    df_meta["Stage"] = df_meta["severity_level"].map(lambda k: f"Level {k}: {FRIENDLY_STAGES[k]}")

    tab1, tab2, tab3 = st.tabs(["📊 How Many Plants?", "🔍 Inspect One Leaf", "⬆️ Upload Your Own File"])

    with tab1:
        counts_df = df_meta["Stage"].value_counts().sort_index().reset_index()
        counts_df.columns = ["Health Stage", "Number of Plants"]
        fig = px.bar(
            counts_df, x="Health Stage", y="Number of Plants",
            color="Health Stage", text="Number of Plants",
            color_discrete_sequence=["#2E7D32", "#7CB342", "#FBC02D", "#FB8C00", "#D32F2F"]
        )
        fig.update_layout(showlegend=False, height=360, yaxis_title="Plant Count", xaxis_title="")
        st.plotly_chart(fig, width="stretch")

        cols = [c for c in ["sample_id", "Stage", "split"] if c in df_meta.columns]
        st.dataframe(df_meta[cols].rename(columns={"sample_id": "Sample ID", "split": "Data Split"}), width="stretch")

    with tab2:
        sample_choice = st.selectbox("Choose a plant sample:", df_meta["sample_id"].tolist())
        if sample_choice:
            row = df_meta[df_meta["sample_id"] == sample_choice].iloc[0]
            spe = X[int(row["spectrum_index"])]
            ind = SpectralReader.calculate_vegetation_indices(spe)

            c1, c2, c3, c4 = st.columns(4)
            c1.metric("True Stage", FRIENDLY_STAGES[int(row["severity_level"])])
            c2.metric("Greenness (NDVI)", f"{ind['NDVI']:.2f}")
            c3.metric("Light Stress (PRI)", f"{ind['PRI']:.3f}")
            c4.metric("Water Content", f"{ind['WBI']:.2f}")

            chart_df = pd.DataFrame({"Light Color Wavelength (nm)": get_wavelength_grid(180), "Reflected Light": spe})
            fig_s = px.line(chart_df, x="Light Color Wavelength (nm)", y="Reflected Light", title=f"Light Signature for {sample_choice}")
            fig_s.update_traces(line_color="#4CAF50", line_width=2.5)
            fig_s.update_layout(height=350)
            st.plotly_chart(fig_s, width="stretch")

    with tab3:
        st.markdown("Upload a `.mat` leaf spectrum file with 180 light readings to validate its format.")
        u_file = st.file_uploader("Choose a .mat file", type=["mat"])
        if u_file is not None:
            try:
                u_spe = SpectralReader.load_from_mat(u_file)
                u_val = DataValidator.validate_spectrum(u_spe)
                if u_val["valid"]:
                    st.success("Valid 180-reading leaf file loaded!")
                    u_ind = SpectralReader.calculate_vegetation_indices(u_spe)
                    m1, m2, m3 = st.columns(3)
                    m1.metric("Greenness (NDVI)", f"{u_ind['NDVI']:.2f}")
                    m2.metric("Light Stress (PRI)", f"{u_ind['PRI']:.3f}")
                    m3.metric("Chlorophyll", f"{u_ind['CI_green']:.2f}")
                else:
                    st.error(f"File rejected: {u_val['issues']}")
            except Exception as e:
                st.error(f"Could not read file: {str(e)}")
except Exception as e:
    st.error(f"Could not load dataset: {str(e)}")
