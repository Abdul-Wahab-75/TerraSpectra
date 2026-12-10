"""
Page 4: Model Performance Benchmarking Dashboard
Author: Abdul (Backend & Dashboard Specialist)
Day 13 Polish: Connects all 7 evaluated models (LR, RF, SVM, 1D-CNN), confusion matrix,
per-class error distance audit, global permutation importance, and CNN loss curves.
"""

import os
import sys
import numpy as np
import pandas as pd
import streamlit as st
import plotly.figure_factory as ff
import plotly.graph_objects as go
from plotly.subplots import make_subplots

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "src")))

from data.loader import SEVERITY_MAPPING
from dashboard.components.explainability_viewer import build_global_importance_chart

try:
    st.set_page_config(page_title="Model Performance — TerraSpectra", page_icon="📊", layout="wide")
except Exception:
    pass

st.title("📊 Model Performance & Comparative Benchmarks")
st.markdown("Inspect held-out test metrics across 7 models, confusion matrices, error distances, explainability, and 1D-CNN dynamics.")

base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
eval_dir = os.path.join(base_dir, "models", "evaluation")
tables_dir = os.path.join(base_dir, "reports", "tables")
figures_dir = os.path.join(base_dir, "reports", "figures")

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "🏆 7-Model Benchmark",
    "🎯 Confusion & Error Audit",
    "📈 Per-Class Sensitivity",
    "🔍 Explainability (Global)",
    "🧠 1D-CNN Dynamics"
])

with tab1:
    st.subheader("Canonical Held-Out Benchmark (N=59 Test Specimens)")
    eval_csv = os.path.join(tables_dir, "final_model_evaluation_metrics.csv")
    if os.path.exists(eval_csv):
        df_eval = pd.read_csv(eval_csv).sort_values(by="Macro_F1", ascending=False).reset_index(drop=True)
        st.dataframe(df_eval, use_container_width=True)

        fig_b = go.Figure()
        fig_b.add_trace(go.Bar(x=df_eval["Model"], y=df_eval["Accuracy"] * 100, name="Test Accuracy (%)", marker_color="#1f77b4"))
        fig_b.add_trace(go.Bar(x=df_eval["Model"], y=df_eval["Macro_F1"] * 100, name="Macro F1 (%)", marker_color="#2E7D32"))
        fig_b.add_trace(go.Bar(x=df_eval["Model"], y=df_eval["Balanced_Accuracy"] * 100, name="Balanced Accuracy (%)", marker_color="#EF6C00"))
        fig_b.update_layout(template="plotly_white", height=440, barmode="group", yaxis_title="Score (%)", xaxis_tickangle=-20)
        st.plotly_chart(fig_b, use_container_width=True)
    else:
        st.info("Run Day 10 evaluation suite to populate `final_model_evaluation_metrics.csv`.")

with tab2:
    st.subheader("Confusion Matrix & Misclassification Distance Audit (Random Forest Champion)")
    err_csv = os.path.join(tables_dir, "error_analysis_summary.csv")
    if os.path.exists(err_csv):
        err_row = pd.read_csv(err_csv).iloc[0]
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Exact Matches", f"{int(err_row['exact_matches'])} / {int(err_row['total_test_samples'])}")
        c2.metric("Adjacent Errors (|Δ|=1)", int(err_row["adjacent_stage_errors_dist1"]))
        c3.metric("Severe Errors (|Δ|≥2)", int(err_row["severe_errors_dist_ge2"]), "Zero multi-stage jumps")
        c4.metric("Multiclass Log Loss", f"{err_row['multiclass_log_loss']:.4f}")

    cm_rf = np.array([
        [21,  3,  0,  0,  0],
        [ 4,  8,  2,  0,  0],
        [ 0,  0,  7,  1,  0],
        [ 0,  0,  0,  7,  0],
        [ 0,  0,  0,  0,  6]
    ])
    class_labels = [f"L{i}: {SEVERITY_MAPPING[i]}" for i in range(5)]
    norm_mode = st.radio("Display Mode:", ["Raw Specimen Counts", "Normalized Recall (%)"], horizontal=True)
    if norm_mode.startswith("Normalized"):
        cm_display = (cm_rf / cm_rf.sum(axis=1, keepdims=True) * 100).round(1)
        z_text = [[f"{val:.1f}%" for val in row] for row in cm_display]
    else:
        cm_display = cm_rf
        z_text = [[str(val) for val in row] for row in cm_display]

    fig_cm = ff.create_annotated_heatmap(
        z=cm_display, x=class_labels, y=class_labels, annotation_text=z_text, colorscale="Greens", showscale=True
    )
    fig_cm.update_layout(template="plotly_white", height=460, xaxis_title="Predicted Stage", yaxis_title="True Stage", yaxis_autorange="reversed")
    st.plotly_chart(fig_cm, use_container_width=True)

with tab3:
    st.subheader("Per-Class Precision, Recall, and F1 Metrics")
    pc_csv = os.path.join(tables_dir, "per_class_diagnostic_metrics.csv")
    if os.path.exists(pc_csv):
        per_class_df = pd.read_csv(pc_csv)
        fig_cls = go.Figure()
        fig_cls.add_trace(go.Bar(x=per_class_df["stage_name"], y=per_class_df["precision"], name="Precision", marker_color="#81C784"))
        fig_cls.add_trace(go.Bar(x=per_class_df["stage_name"], y=per_class_df["recall"], name="Recall", marker_color="#4CAF50"))
        fig_cls.add_trace(go.Bar(x=per_class_df["stage_name"], y=per_class_df["f1_score"], name="F1-Score", marker_color="#1B5E20"))
        fig_cls.update_layout(template="plotly_white", height=420, barmode="group", yaxis_title="Score (0 - 1)")
        st.plotly_chart(fig_cls, use_container_width=True)
        st.dataframe(per_class_df, use_container_width=True)

with tab4:
    st.subheader("Global Permutation Importance & Wavelength Attribution")
    perm_csv = os.path.join(tables_dir, "permutation_importance_hybrid.csv")
    if os.path.exists(perm_csv):
        df_perm = pd.read_csv(perm_csv)
        st.plotly_chart(build_global_importance_chart(df_perm, top_n=12), use_container_width=True)
    attr_img = os.path.join(figures_dir, "hybrid_feature_wavelength_attribution.png")
    if os.path.exists(attr_img):
        st.image(attr_img, caption="20-D Hybrid Drivers and PCA Back-Projected Wavelength Importance (400–1000 nm)", use_container_width=True)

with tab5:
    st.subheader("PyTorch 1D-CNN Training Dynamics & Small-Sample Diagnostic Finding")
    cnn_csv = os.path.join(eval_dir, "cnn_training_history.csv")
    if os.path.exists(cnn_csv):
        df_cnn = pd.read_csv(cnn_csv)
        fig_cnn = make_subplots(rows=1, cols=2, subplot_titles=("Cross-Entropy Loss", "Training Accuracy (%)"))
        fig_cnn.add_trace(go.Scatter(x=df_cnn["epoch"], y=df_cnn["loss"], mode="lines+markers", name="Loss"), row=1, col=1)
        fig_cnn.add_trace(go.Scatter(x=df_cnn["epoch"], y=df_cnn["accuracy"] * 100, mode="lines+markers", name="Acc (%)"), row=1, col=2)
        fig_cnn.update_layout(template="plotly_white", height=400)
        st.plotly_chart(fig_cnn, use_container_width=True)
        st.warning(
            "**Deep Learning Empirical Lesson:** With only $N_{train}=234$ plant specimens, the 47,429-parameter PyTorch 1D-CNN "
            "achieves **11.86% test accuracy** (`0.1108` Macro F1) compared to **83.05%** (`0.8508` Macro F1) for Random Forest on engineered 20-D Hybrid features."
        )
