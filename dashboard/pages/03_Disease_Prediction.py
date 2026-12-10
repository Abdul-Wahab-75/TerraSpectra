"""
Page 3: Disease Prediction Diagnostic Engine
Author: Abdul (Backend & Dashboard Specialist)
Day 13 Polish: Connects Meet's Explainable DiseasePredictionPipeline, Shravani's
Tree-Path attribution, and persistent Prediction History + Markdown Report Export.
"""

import os
import sys
import joblib
import numpy as np
import pandas as pd
import streamlit as st
import plotly.graph_objects as go

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "src")))

from data.loader import load_tomato_dataset_with_fallback, SEVERITY_MAPPING
from data.validator import DataValidator
from preprocessing.spectral_reader import SpectralReader
from models.pipeline import DiseasePredictionPipeline
from utils.report_exporter import append_prediction_history, format_diagnostic_markdown_report
from dashboard.components.explainability_viewer import build_local_attribution_chart

try:
    st.set_page_config(page_title="Disease Prediction — TerraSpectra", page_icon="🧪", layout="wide")
except Exception:
    pass

st.title("🧪 Real-Time Disease Severity Diagnostic Engine")
st.markdown("Run explainable diagnostic classification on 180-band reflectance signatures using the champion Random Forest model.")

base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
data_dir = os.path.join(base_dir, "data", "raw", "tomato_wilt", "Tomato bacterial wilt dataset")
feat_pipe_path = os.path.join(base_dir, "models", "feature_pipeline.joblib")
model_path = os.path.join(base_dir, "models", "trained", "random_forest_baseline.joblib")
history_csv = os.path.join(base_dir, "models", "evaluation", "prediction_history.csv")


@st.cache_resource
def load_cached_system():
    X, y, df, source_mode = load_tomato_dataset_with_fallback(base_dir)
    feat_pipe = joblib.load(feat_pipe_path)
    rf_model = joblib.load(model_path)
    pred_pipe = DiseasePredictionPipeline(feature_pipeline=feat_pipe, model=rf_model)
    return X, df, pred_pipe, source_mode


try:
    X_catalog, df_meta, pred_pipe, source_mode = load_cached_system()
    system_ready = True
except Exception as e:
    st.error(f"Failed to initialize diagnostic pipeline: {str(e)}")
    system_ready = False

if system_ready:
    tab_diag, tab_hist = st.tabs(["🔬 Live Spectrum Diagnosis", "📜 Prediction History Log"])

    with tab_diag:
        input_source = st.radio("Select Input Mode:", ["Catalog Specimen", "Upload Custom .mat Spectrum"], horizontal=True)
        spectrum_to_predict = None
        target_name = "Custom Upload"
        actual_severity = None

        if input_source == "Catalog Specimen":
            col_s1, col_s2 = st.columns(2)
            with col_s1:
                lvl_filter = st.selectbox("Filter by Severity Stage:", [0, 1, 2, 3, 4], format_func=lambda x: f"Level {x}: {SEVERITY_MAPPING[x]}")
            with col_s2:
                subset = df_meta[df_meta["severity_level"] == lvl_filter]
                chosen_id = st.selectbox("Select Plant Sample:", subset["sample_id"].tolist())

            if chosen_id:
                row = df_meta[df_meta["sample_id"] == chosen_id].iloc[0]
                spectrum_to_predict = X_catalog[int(row["spectrum_index"])]
                target_name = chosen_id
                actual_severity = row["severity_name"]
        else:
            uploaded_file = st.file_uploader("Upload 180-band Hyperspectral File (.mat)", type=["mat"])
            if uploaded_file is not None:
                try:
                    spectrum_to_predict = SpectralReader.load_from_mat(uploaded_file)
                    val_res = DataValidator.validate_spectrum(spectrum_to_predict)
                    if not val_res["valid"]:
                        st.error(f"Input validation rejected file: {val_res['issues']}")
                        spectrum_to_predict = None
                    else:
                        target_name = uploaded_file.name
                except Exception as e:
                    st.error(f"File loading error: {str(e)}")
                    spectrum_to_predict = None

        if spectrum_to_predict is not None:
            st.markdown("---")
            if st.button("🚀 Run Explainable Hyperspectral Diagnosis", type="primary"):
                with st.spinner("Computing 20-D Hybrid features and Tree-Path attributions..."):
                    res = pred_pipe.explain_spectrum(spectrum_to_predict, top_k=10)
                    indices = SpectralReader.calculate_vegetation_indices(spectrum_to_predict)
                    append_prediction_history(history_csv, target_name, res, indices, actual_severity or "Custom Upload")
                    st.session_state["last_diagnosis"] = {
                        "target_name": target_name,
                        "actual_severity": actual_severity,
                        "res": res,
                        "indices": indices,
                    }

        if "last_diagnosis" in st.session_state:
            diag = st.session_state["last_diagnosis"]
            res = diag["res"]
            indices = diag["indices"]
            pred_lvl = res["predicted_level"]
            conf = res["confidence"]
            colors = ["#2E7D32", "#8BC34A", "#FBC02D", "#FB8C00", "#D32F2F"]
            color_choice = colors[pred_lvl]

            st.markdown(f"""
            <div style="background-color: {color_choice}15; border-left: 6px solid {color_choice}; padding: 18px; border-radius: 8px; margin-bottom: 20px;">
                <h2 style="color: {color_choice}; margin: 0;">Predicted Diagnosis: Level {pred_lvl} — {res['severity_label']}</h2>
                <p style="margin: 6px 0 0 0; font-size: 1.1rem; color: #333333;">
                    Classification Confidence: <strong>{conf*100:.1f}%</strong> | Specimen: <code>{diag['target_name']}</code>
                </p>
                {f'<p style="margin: 4px 0 0 0; color: #666666;">Ground Truth Label: <strong>{diag["actual_severity"]}</strong></p>' if diag['actual_severity'] else ''}
            </div>
            """, unsafe_allow_html=True)

            res_c1, res_c2 = st.columns([1, 1])
            with res_c1:
                st.subheader("Calibrated Class Probability Distribution")
                prob_data = pd.DataFrame({
                    "Stage": list(res["class_probabilities"].keys()),
                    "Probability": list(res["class_probabilities"].values())
                })
                fig_prob = go.Figure(go.Bar(
                    x=prob_data["Probability"],
                    y=prob_data["Stage"],
                    orientation="h",
                    marker_color=colors[:len(prob_data)],
                    text=[f"{p*100:.1f}%" for p in prob_data["Probability"]],
                    textposition="auto"
                ))
                fig_prob.update_layout(template="plotly_white", height=320, xaxis_title="Calibrated Probability", yaxis_autorange="reversed")
                st.plotly_chart(fig_prob, use_container_width=True)

            with res_c2:
                st.subheader("Local Tree-Path Feature Attribution")
                fig_attr = build_local_attribution_chart(
                    res["all_attributions"],
                    target_label=f"Level {pred_lvl}",
                    base_prior=res["base_prior"],
                    pred_prob=conf,
                    top_n=8
                )
                st.plotly_chart(fig_attr, use_container_width=True)

            st.subheader("Physiological Biomarkers & Report Export")
            bm_c1, bm_c2, bm_c3, bm_c4 = st.columns(4)
            bm_c1.metric("NDVI", f"{indices['NDVI']:.3f}")
            bm_c2.metric("PRI (Efficiency)", f"{indices['PRI']:.3f}")
            bm_c3.metric("Chlorophyll Index", f"{indices['CI_green']:.2f}")
            bm_c4.metric("Water Band Index", f"{indices['WBI']:.3f}")

            md_report = format_diagnostic_markdown_report(
                diag["target_name"], res, indices, res["top_attributions"], diag["actual_severity"]
            )
            st.download_button(
                label="📥 Download Diagnostic Report (.md)",
                data=md_report,
                file_name=f"TerraSpectra_Report_{diag['target_name']}.md",
                mime="text/markdown"
            )

            st.warning(
                "**Scientific Limitation Notice:** This diagnostic prediction represents **current disease severity classification** "
                "based on instantaneous foliar optical properties. It is NOT a temporal forecast of future disease progression."
            )

    with tab_hist:
        st.subheader("Diagnostic Prediction History")
        if os.path.exists(history_csv):
            df_hist = pd.read_csv(history_csv)
            st.dataframe(df_hist.iloc[::-1], use_container_width=True)
            st.download_button(
                label="📥 Export Prediction History (.csv)",
                data=df_hist.to_csv(index=False),
                file_name="terraspectra_prediction_history.csv",
                mime="text/csv"
            )
        else:
            st.info("No predictions logged yet. Run a diagnosis in the first tab to populate history.")
