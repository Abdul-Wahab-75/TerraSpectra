"""
Page 3: Check a Plant — Live Diagnosis & Simple Explanation
Tests a leaf sample, shows the predicted disease stage, explains why in plain words,
logs check history, and exports a clean summary report.
"""

import os
import sys
import joblib
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if base_dir not in sys.path:
    sys.path.insert(0, base_dir)
if os.path.join(base_dir, "src") not in sys.path:
    sys.path.insert(0, os.path.join(base_dir, "src"))

from data.loader import load_tomato_dataset_with_fallback
from data.validator import DataValidator
from preprocessing.spectral_reader import SpectralReader
from models.pipeline import DiseasePredictionPipeline
from utils.report_exporter import append_prediction_history, format_diagnostic_markdown_report
from dashboard.components.explainability_viewer import build_local_attribution_chart
from dashboard.components.ui_theme import apply_clean_theme, plain_summary, FRIENDLY_STAGES

try:
    st.set_page_config(page_title="Check a Plant — TerraSpectra", page_icon="🧪", layout="wide")
except Exception:
    pass

apply_clean_theme()
st.title("🧪 Check a Plant Health Status")
plain_summary("Pick a leaf sample (or upload your own `.mat` file) to get an instant health check and see which leaf clues drove the answer.")

feat_pipe_path = os.path.join(base_dir, "models", "feature_pipeline.joblib")
model_path = os.path.join(base_dir, "models", "trained", "random_forest_baseline.joblib")
history_csv = os.path.join(base_dir, "models", "evaluation", "prediction_history.csv")


@st.cache_resource
def load_cached_system():
    X, y, df, _ = load_tomato_dataset_with_fallback(base_dir)
    feat_pipe = joblib.load(feat_pipe_path)
    rf_model = joblib.load(model_path)
    return X, df, DiseasePredictionPipeline(feature_pipeline=feat_pipe, model=rf_model)


try:
    X_catalog, df_meta, pred_pipe = load_cached_system()
    system_ready = True
except Exception as e:
    st.error(f"Could not start diagnostic model: {str(e)}")
    system_ready = False

if system_ready:
    tab_diag, tab_hist = st.tabs(["🔬 Test a Leaf", "📜 Past Checks"])

    with tab_diag:
        input_source = st.radio("Choose input:", ["Pick a Sample Leaf", "Upload Custom .mat File"], horizontal=True)
        spectrum_to_predict = None
        target_name = "Uploaded Leaf"
        actual_severity = None

        if input_source == "Pick a Sample Leaf":
            c1, c2 = st.columns(2)
            with c1:
                lvl_filter = st.selectbox("Group by Health Stage:", [0, 1, 2, 3, 4], format_func=lambda x: f"Level {x}: {FRIENDLY_STAGES[x]}")
            with c2:
                subset = df_meta[df_meta["severity_level"] == lvl_filter]
                chosen_id = st.selectbox("Pick a Plant ID:", subset["sample_id"].tolist())
            if chosen_id:
                row = df_meta[df_meta["sample_id"] == chosen_id].iloc[0]
                spectrum_to_predict = X_catalog[int(row["spectrum_index"])]
                target_name = chosen_id
                actual_severity = f"Level {int(row['severity_level'])}: {FRIENDLY_STAGES[int(row['severity_level'])]}"
        else:
            uploaded_file = st.file_uploader("Upload 180-reading leaf file (.mat)", type=["mat"])
            if uploaded_file is not None:
                try:
                    spectrum_to_predict = SpectralReader.load_from_mat(uploaded_file)
                    val_res = DataValidator.validate_spectrum(spectrum_to_predict)
                    if not val_res["valid"]:
                        st.error(f"File rejected: {val_res['issues']}")
                        spectrum_to_predict = None
                    else:
                        target_name = uploaded_file.name
                except Exception as e:
                    st.error(f"File error: {str(e)}")
                    spectrum_to_predict = None

        if spectrum_to_predict is not None:
            if st.button("🚀 Check Plant Health", type="primary"):
                with st.spinner("Checking leaf light pattern..."):
                    res = pred_pipe.explain_spectrum(spectrum_to_predict, top_k=8)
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
            friendly_pred = FRIENDLY_STAGES[pred_lvl]
            colors = ["#4CAF50", "#8BC34A", "#FDD835", "#FB8C00", "#EF5350"]
            color_choice = colors[pred_lvl]

            st.markdown(f"""
            <div style="background-color: var(--secondary-background-color); border: 1px solid rgba(128,128,128,0.28); border-left: 6px solid {color_choice}; padding: 16px 20px; border-radius: 10px; margin: 14px 0;">
                <h2 style="color: {color_choice}; margin: 0;">Result: Level {pred_lvl} — {friendly_pred}</h2>
                <p style="margin: 6px 0 0 0; font-size: 1.05rem; color: var(--text-color);">
                    Model Confidence: <strong>{conf*100:.0f}%</strong> &nbsp;|&nbsp; Leaf ID: <code>{diag['target_name']}</code>
                    {f' &nbsp;|&nbsp; Actual Label: <strong>{diag["actual_severity"]}</strong>' if diag['actual_severity'] else ''}
                </p>
            </div>
            """, unsafe_allow_html=True)

            left, right = st.columns(2)
            with left:
                st.subheader("How Sure Is the Model?")
                stage_names = [f"Level {i}: {FRIENDLY_STAGES[i]}" for i in range(len(res["class_probabilities"]))]
                probs_pct = [v * 100 for v in res["class_probabilities"].values()]
                fig_prob = go.Figure(go.Bar(
                    x=probs_pct, y=stage_names, orientation="h",
                    marker_color=colors[:len(probs_pct)],
                    text=[f"{p:.0f}%" for p in probs_pct], textposition="auto"
                ))
                fig_prob.update_layout(height=340, xaxis_title="Chance (%)", yaxis_autorange="reversed", margin=dict(l=10, r=20, t=20, b=40))
                st.plotly_chart(fig_prob, width="stretch")

            with right:
                st.subheader("What Clues Pushed This Result?")
                fig_attr = build_local_attribution_chart(
                    res["all_attributions"], target_label=friendly_pred,
                    base_prior=res["base_prior"], pred_prob=conf, top_n=7
                )
                st.plotly_chart(fig_attr, width="stretch")

            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Greenness (NDVI)", f"{indices['NDVI']:.2f}")
            m2.metric("Light Stress (PRI)", f"{indices['PRI']:.3f}")
            m3.metric("Chlorophyll", f"{indices['CI_green']:.2f}")
            m4.metric("Water Level", f"{indices['WBI']:.2f}")

            md_report = format_diagnostic_markdown_report(
                diag["target_name"], res, indices, res["top_attributions"], diag["actual_severity"]
            )
            st.download_button(
                label="📥 Download Check Summary (.md)",
                data=md_report,
                file_name=f"TerraSpectra_Report_{diag['target_name']}.md",
                mime="text/markdown"
            )
            st.caption("Note: This checks current leaf condition from today's light scan — it does not predict future weather spread.")

    with tab_hist:
        if os.path.exists(history_csv):
            df_hist = pd.read_csv(history_csv)
            st.dataframe(df_hist.iloc[::-1], width="stretch")
            st.download_button("📥 Download All Past Checks (.csv)", data=df_hist.to_csv(index=False), file_name="terraspectra_history.csv", mime="text/csv")
        else:
            st.info("No leaf checks saved yet. Test a leaf in the first tab to log history.")
