"""
TerraSpectra PCA Visualization Component
Author: Abdul (Backend & Dashboard Specialist)
Description: Renders interactive 2D/3D PCA projection manifolds, scree plots,
and wavelength loading profiles using Plotly.
"""

import numpy as np
import pandas as pd
import streamlit as st
import plotly.graph_objects as go
import plotly.express as px

from preprocessing.dimensionality_reduction import SpectralPCATransformer
from data.loader import SEVERITY_MAPPING, get_wavelength_grid

def render_pca_analytics(X: np.ndarray, y: np.ndarray, sample_ids: list):
    """Renders comprehensive interactive PCA exploratory dashboard."""
    st.subheader("🧬 Hyperspectral Manifold Dimensionality (PCA)")
    
    pca_tf = SpectralPCATransformer(n_components=8)
    X_pca = pca_tf.fit_transform(X)
    var_metrics = pca_tf.get_variance_summary()
    wavelengths = get_wavelength_grid(180)
    loadings = pca_tf.get_loadings()
    
    tab1, tab2, tab3 = st.tabs(["📉 Scree Variance Plot", "🌌 2D / 3D Latent Manifold", "🔍 Spectral Loadings Profile"])
    
    with tab1:
        st.markdown("#### Cumulative Explained Variance by Principal Component")
        pcs = [f"PC{i+1}" for i in range(8)]
        ind_var = var_metrics["individual_variance_pct"]
        cum_var = var_metrics["cumulative_variance_pct"]
        
        fig_scree = go.Figure()
        fig_scree.add_trace(go.Bar(x=pcs, y=ind_var, name="Individual Variance %", marker_color="#4CAF50"))
        fig_scree.add_trace(go.Scatter(x=pcs, y=cum_var, name="Cumulative Variance %", mode="lines+markers", line=dict(color="#1B5E20", width=3)))
        fig_scree.add_hline(y=95.0, line_dash="dash", line_color="red", annotation_text="95% Threshold")
        fig_scree.update_layout(template="plotly_white", height=420, yaxis_title="Variance Explained (%)")
        st.plotly_chart(fig_scree, use_container_width=True)
        
    with tab2:
        st.markdown("#### Latent Manifold Clustering by Wilt Severity")
        df_pca = pd.DataFrame({
            "PC1": X_pca[:, 0],
            "PC2": X_pca[:, 1],
            "PC3": X_pca[:, 2],
            "Severity Level": [f"Level {l}: {SEVERITY_MAPPING[l]}" for l in y],
            "Sample ID": sample_ids
        })
        
        view_mode = st.radio("Manifold Projection Mode:", ["2D Scatter (PC1 vs PC2)", "3D Scatter (PC1 vs PC2 vs PC3)"], horizontal=True)
        color_map = {
            f"Level 0: {SEVERITY_MAPPING[0]}": "#2E7D32",
            f"Level 1: {SEVERITY_MAPPING[1]}": "#8BC34A",
            f"Level 2: {SEVERITY_MAPPING[2]}": "#FBC02D",
            f"Level 3: {SEVERITY_MAPPING[3]}": "#FB8C00",
            f"Level 4: {SEVERITY_MAPPING[4]}": "#D32F2F"
        }
        
        if view_mode.startswith("2D"):
            fig_scatter = px.scatter(
                df_pca, x="PC1", y="PC2", color="Severity Level", hover_data=["Sample ID"],
                color_discrete_map=color_map, title="2D Spectral Feature Space (PC1 vs PC2)"
            )
            fig_scatter.update_layout(template="plotly_white", height=500)
            st.plotly_chart(fig_scatter, use_container_width=True)
        else:
            fig_3d = px.scatter_3d(
                df_pca, x="PC1", y="PC2", z="PC3", color="Severity Level", hover_data=["Sample ID"],
                color_discrete_map=color_map, title="3D Rotatable Latent Manifold (PC1 vs PC2 vs PC3)"
            )
            fig_3d.update_layout(height=600)
            st.plotly_chart(fig_3d, use_container_width=True)
            
    with tab3:
        st.markdown("#### Wavelength Loadings (Feature Contribution per Eigenvector)")
        fig_load = go.Figure()
        fig_load.add_trace(go.Scatter(x=wavelengths, y=loadings[0], mode='lines', name='PC1 Loading (Albedo / Baseline)', line=dict(color="#1B5E20", width=2)))
        fig_load.add_trace(go.Scatter(x=wavelengths, y=loadings[1], mode='lines', name='PC2 Loading (Red Edge / Chlorophyll)', line=dict(color="#1565C0", width=2)))
        fig_load.add_trace(go.Scatter(x=wavelengths, y=loadings[2], mode='lines', name='PC3 Loading (NIR Water Band)', line=dict(color="#D32F2F", width=2)))
        fig_load.update_layout(template="plotly_white", height=450, xaxis_title="Wavelength (nm)", yaxis_title="Eigenvector Coefficient")
        st.plotly_chart(fig_load, use_container_width=True)
