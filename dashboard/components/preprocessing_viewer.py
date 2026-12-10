"""
TerraSpectra Preprocessing Comparison Visualizer Component
Author: Abdul (Backend & Dashboard Specialist)
Description: Renders 4-stage before-and-after spectral preprocessing transformations.
"""

import numpy as np
import pandas as pd
import streamlit as st
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from preprocessing.normalization import SNVTransformer
from preprocessing.filtering import SavitzkyGolayTransformer
from data.loader import get_wavelength_grid

def render_preprocessing_comparison(spectrum: np.ndarray, sample_id: str, severity_name: str):
    """
    Renders 4 synchronized interactive plots comparing:
    1. Raw Reflectance
    2. SNV Normalized
    3. Savitzky-Golay Smoothed
    4. Savitzky-Golay 1st Derivative
    """
    wavelengths = get_wavelength_grid(180)
    spe_raw = np.asarray(spectrum).reshape(1, -1)
    
    # Transformations
    snv = SNVTransformer()
    spe_snv = snv.transform(spe_raw).flatten()
    
    savgol = SavitzkyGolayTransformer(window_length=11, polyorder=2, deriv=0)
    spe_smooth = savgol.transform(spe_raw).flatten()
    
    savgol_deriv = SavitzkyGolayTransformer(window_length=11, polyorder=2, deriv=1)
    spe_deriv = savgol_deriv.transform(spe_raw).flatten()
    
    fig = make_subplots(
        rows=2, cols=2,
        subplot_titles=(
            "(1) Raw Physical Reflectance",
            "(2) Standard Normal Variate (SNV)",
            "(3) Savitzky-Golay Smoothed",
            "(4) 1st Derivative (Red Edge Slope)"
        ),
        vertical_spacing=0.15,
        horizontal_spacing=0.08
    )
    
    # 1. Raw
    fig.add_trace(go.Scatter(x=wavelengths, y=spe_raw.flatten(), mode='lines', line=dict(color='#2E7D32', width=2), name='Raw'), row=1, col=1)
    # 2. SNV
    fig.add_trace(go.Scatter(x=wavelengths, y=spe_snv, mode='lines', line=dict(color='#1565C0', width=2), name='SNV'), row=1, col=2)
    # 3. Smooth
    fig.add_trace(go.Scatter(x=wavelengths, y=spe_smooth, mode='lines', line=dict(color='#FB8C00', width=2), name='Smoothed'), row=2, col=1)
    # 4. Derivative
    fig.add_trace(go.Scatter(x=wavelengths, y=spe_deriv, mode='lines', line=dict(color='#D32F2F', width=2), name='1st Deriv'), row=2, col=2)
    
    fig.update_layout(
        title_text=f"Preprocessing Progression for Specimen: {sample_id} ({severity_name})",
        height=620,
        template="plotly_white",
        showlegend=False
    )
    fig.update_xaxes(title_text="Wavelength (nm)")
    
    st.plotly_chart(fig, use_container_width=True)
