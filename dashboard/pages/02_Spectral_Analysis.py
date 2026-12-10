"""
Page 2: Spectral Analysis & Physiological Explorer
Author: Abdul (Backend & Dashboard Specialist)
Day 4 Integration: Interactive Multi-Class Reflectance Curves & Variance Envelopes
"""

import os
import sys
import numpy as np
import pandas as pd
import streamlit as st
import plotly.graph_objects as go

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "src")))
from data.loader import load_tomato_dataset_with_fallback, SEVERITY_MAPPING, get_wavelength_grid

try:
    st.set_page_config(page_title="Spectral Analysis — TerraSpectra", page_icon="📈", layout="wide")
except Exception:
    pass

st.title("📈 Spectral Signatures & Physiological Analysis")
st.markdown("Explore mean reflectance signatures, standard deviation envelopes, and discriminative wavelengths across the 5 bacterial wilt stages.")

base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
X, y, df_meta, _ = load_tomato_dataset_with_fallback(base_dir)
wavelengths = get_wavelength_grid(180)

palette = ["#2E7D32", "#8BC34A", "#FBC02D", "#FB8C00", "#D32F2F"]

tab1, tab2, tab3 = st.tabs(["📊 Multi-Class Mean Signatures", "🔍 Class Variance Envelopes", "📉 Differential Spectrum (ΔR)"])

with tab1:
    st.subheader("Comparative Mean Reflectance Curves")
    st.markdown("Visualizing the continuous narrow-band trajectory from $400\text{ nm}$ to $1000\text{ nm}$.")
    
    fig = go.Figure()
    for lvl in range(5):
        lvl_data = X[y == lvl]
        mu = np.mean(lvl_data, axis=0)
        fig.add_trace(go.Scatter(
            x=wavelengths,
            y=mu,
            mode='lines',
            name=f"Level {lvl}: {SEVERITY_MAPPING[lvl]} (n={len(lvl_data)})",
            line=dict(color=palette[lvl], width=2.5)
        ))
        
    # Add physiological zones
    fig.add_vrect(x0=400, x1=700, fillcolor="gray", opacity=0.1, layer="below", line_width=0, annotation_text="Visible (Pigments)")
    fig.add_vrect(x0=700, x1=750, fillcolor="green", opacity=0.1, layer="below", line_width=0, annotation_text="Red Edge")
    fig.add_vrect(x0=750, x1=1000, fillcolor="red", opacity=0.08, layer="below", line_width=0, annotation_text="NIR Plateau")
    
    fig.update_layout(
        xaxis_title="Wavelength (nm)",
        yaxis_title="Reflectance Factor (0 - 1)",
        hovermode="x unified",
        template="plotly_white",
        height=520,
        legend=dict(yanchor="top", y=0.98, xanchor="left", x=0.02)
    )
    st.plotly_chart(fig, use_container_width=True)

with tab2:
    st.subheader("Class Variance & Standard Deviation Envelope")
    sel_lvl = st.selectbox(
        "Select Severity Stage to Inspect:",
        options=[0, 1, 2, 3, 4],
        format_func=lambda x: f"Level {x}: {SEVERITY_MAPPING[x]}"
    )
    
    data_sel = X[y == sel_lvl]
    mu_sel = np.mean(data_sel, axis=0)
    std_sel = np.std(data_sel, axis=0)
    
    fig_env = go.Figure()
    # Upper bound
    fig_env.add_trace(go.Scatter(
        x=wavelengths,
        y=mu_sel + std_sel,
        mode='lines',
        line=dict(width=0),
        showlegend=False,
        name='Upper 1σ'
    ))
    # Lower bound with fill
    fig_env.add_trace(go.Scatter(
        x=wavelengths,
        y=mu_sel - std_sel,
        mode='lines',
        line=dict(width=0),
        fill='tonexty',
        fillcolor='rgba(46, 125, 50, 0.2)' if sel_lvl == 0 else 'rgba(211, 47, 47, 0.2)',
        name='± 1σ Standard Deviation'
    ))
    # Mean line
    fig_env.add_trace(go.Scatter(
        x=wavelengths,
        y=mu_sel,
        mode='lines',
        name=f"Mean {SEVERITY_MAPPING[sel_lvl]}",
        line=dict(color=palette[sel_lvl], width=3)
    ))
    
    fig_env.update_layout(
        xaxis_title="Wavelength (nm)",
        yaxis_title="Reflectance Factor",
        hovermode="x unified",
        template="plotly_white",
        height=480
    )
    st.plotly_chart(fig_env, use_container_width=True)

with tab3:
    st.subheader("Differential Spectrum Analysis (ΔR)")
    st.markdown("Subtract the mean spectrum of Class B from Class A to quantify wavelength discriminability.")
    
    c_a, c_b = st.columns(2)
    with c_a:
        lvl_a = st.selectbox("Baseline Class A:", [0, 1, 2, 3, 4], index=0, format_func=lambda x: f"Level {x}: {SEVERITY_MAPPING[x]}")
    with c_b:
        lvl_b = st.selectbox("Comparison Class B:", [0, 1, 2, 3, 4], index=4, format_func=lambda x: f"Level {x}: {SEVERITY_MAPPING[x]}")
        
    mu_a = np.mean(X[y == lvl_a], axis=0)
    mu_b = np.mean(X[y == lvl_b], axis=0)
    delta = mu_a - mu_b
    
    fig_delta = go.Figure()
    fig_delta.add_trace(go.Scatter(
        x=wavelengths,
        y=delta,
        mode='lines',
        name=f"ΔR (Level {lvl_a} - Level {lvl_b})",
        line=dict(color="#1565C0", width=2.5)
    ))
    fig_delta.add_hline(y=0, line_dash="dash", line_color="black")
    
    max_d_idx = int(np.argmax(np.abs(delta)))
    fig_delta.add_annotation(
        x=wavelengths[max_d_idx],
        y=delta[max_d_idx],
        text=f"Peak |ΔR| = {abs(delta[max_d_idx]):.3f} at {wavelengths[max_d_idx]:.1f} nm",
        showarrow=True,
        arrowhead=2,
        arrowsize=1,
        arrowwidth=2,
        arrowcolor="#D32F2F"
    )
    
    fig_delta.update_layout(
        xaxis_title="Wavelength (nm)",
        yaxis_title="Reflectance Difference ΔR",
        template="plotly_white",
        height=480
    )
    st.plotly_chart(fig_delta, use_container_width=True)
