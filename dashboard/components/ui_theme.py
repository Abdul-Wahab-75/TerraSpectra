"""
Shared Adaptive UI Theme & Plain-English Labels for TerraSpectra Dashboard
Uses Streamlit's native theme CSS variables so contrast is crisp in BOTH
Dark Mode and Light Mode.
"""

import streamlit as st

FRIENDLY_STAGES = {
    0: "Healthy",
    1: "Early Hidden Stress",
    2: "Mild Wilting",
    3: "Moderate Wilting",
    4: "Severe Wilting",
}

FRIENDLY_FEATURE_NAMES = {
    "PRI": "Light Stress (PRI)",
    "NDVI": "Leaf Greenness (NDVI)",
    "NDRE": "Red-Edge Health (NDRE)",
    "CI_green": "Chlorophyll Level",
    "CI_rededge": "Red-Edge Chlorophyll",
    "WBI": "Water Content",
    "REP_nm": "Chlorophyll Shift Point",
    "Chl_Depth": "Pigment Absorption Depth",
    "Stat_Mean": "Average Leaf Brightness",
    "Stat_Std": "Brightness Contrast",
    "Stat_Skew": "Curve Tilt",
    "Stat_Kurt": "Curve Sharpness",
    "PC1": "Main Light Pattern #1",
    "PC2": "Light Pattern #2",
    "PC3": "Light Pattern #3",
    "PC4": "Light Pattern #4",
    "PC5": "Light Pattern #5",
    "PC6": "Light Pattern #6",
    "PC7": "Light Pattern #7",
    "PC8": "Light Pattern #8",
}


def friendly_feature_label(raw_name: str) -> str:
    return FRIENDLY_FEATURE_NAMES.get(raw_name, raw_name)


def apply_clean_theme():
    """Applies clean spacing and theme-adaptive card styling (works in Light & Dark mode)."""
    st.markdown("""
    <style>
        .block-container {
            padding-top: 1.5rem;
            padding-bottom: 2rem;
            max-width: 1180px;
        }
        .hero-card {
            background: linear-gradient(135deg, #1B5E20 0%, #2E7D32 100%);
            padding: 1.6rem 2rem;
            border-radius: 14px;
            color: #FFFFFF;
            margin-bottom: 1.4rem;
            box-shadow: 0 4px 14px rgba(0, 0, 0, 0.22);
        }
        .hero-card h1 {
            color: #FFFFFF !important;
            font-size: 1.95rem;
            font-weight: 700;
            margin: 0;
        }
        .hero-card p {
            color: #E8F5E9 !important;
            font-size: 1.02rem;
            margin: 0.4rem 0 0 0;
        }
        .plain-box {
            background-color: var(--secondary-background-color);
            color: var(--text-color);
            border: 1px solid rgba(128, 128, 128, 0.28);
            border-left: 5px solid #4CAF50;
            border-radius: 10px;
            padding: 0.95rem 1.2rem;
            margin-bottom: 1.2rem;
        }
        .plain-box strong {
            color: var(--text-color);
        }
        .step-card {
            background-color: var(--secondary-background-color);
            color: var(--text-color);
            border: 1px solid rgba(128, 128, 128, 0.28);
            border-radius: 12px;
            padding: 1.1rem 1.2rem;
            height: 100%;
        }
        .step-card h4 {
            color: #4CAF50 !important;
            margin-top: 0;
            margin-bottom: 0.5rem;
        }
        .step-card p {
            color: var(--text-color);
            margin-bottom: 0;
            line-height: 1.5;
        }
        div[data-testid="stMetric"] {
            background-color: var(--secondary-background-color);
            border: 1px solid rgba(128, 128, 128, 0.28);
            border-radius: 10px;
            padding: 0.75rem 1rem;
        }
    </style>
    """, unsafe_allow_html=True)


def plain_summary(text: str):
    """Displays a crisp 1-2 line plain-English summary card at the top of a page."""
    st.markdown(f'<div class="plain-box">{text}</div>', unsafe_allow_html=True)
