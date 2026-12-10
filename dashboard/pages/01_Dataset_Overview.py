"""
Page 1: Dataset Overview & Upload
"""
import os
import sys
import pandas as pd
import streamlit as st

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "src")))
from data.loader import load_tomato_dataset_with_fallback, get_wavelength_grid
from data.validator import DataValidator
from preprocessing.spectral_reader import SpectralReader

try:
    st.set_page_config(page_title="Dataset Overview — TerraSpectra", page_icon="📂", layout="wide")
except Exception:
    pass

st.title("📂 Dataset Overview & Specimen Catalog")
st.markdown("Explore verified tomato plant specimens from the Specim IQ hyperspectral sensor.")

base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

try:
    X, y, df_meta, source_mode = load_tomato_dataset_with_fallback(base_dir)
    if source_mode == "processed_cache":
        st.info("Running on portable GitHub processed cache (`data/processed/`, 293 verified specimens). Place raw `.mat` files in `data/raw/` for pixel-level cubes.")

    tab1, tab2, tab3 = st.tabs(["📊 Class Distribution", "🔍 Specimen Inspector", "⬆️ Upload .mat Spectrum"])

    with tab1:
        st.subheader("Foliar Wilt Severity Breakdown")
        counts = df_meta["severity_name"].value_counts()
        st.bar_chart(counts)
        display_cols = [c for c in ["sample_id", "severity_level", "severity_name", "split"] if c in df_meta.columns]
        st.dataframe(df_meta[display_cols], use_container_width=True)

    with tab2:
        st.subheader("Inspect Specimen Spectral Signature")
        sample_choice = st.selectbox("Select Specimen:", df_meta["sample_id"].tolist())
        if sample_choice:
            sample_row = df_meta[df_meta["sample_id"] == sample_choice].iloc[0]
            spe = X[int(sample_row["spectrum_index"])]
            indices = SpectralReader.calculate_vegetation_indices(spe)

            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Clinical Severity", sample_row["severity_name"])
            c2.metric("NDVI", f"{indices['NDVI']:.3f}")
            c3.metric("PRI", f"{indices['PRI']:.3f}")
            c4.metric("Chlorophyll Index", f"{indices['CI_green']:.2f}")

            chart_df = pd.DataFrame({
                "Wavelength (nm)": get_wavelength_grid(180),
                "Reflectance": spe
            })
            st.line_chart(chart_df, x="Wavelength (nm)", y="Reflectance")

    with tab3:
        st.subheader("Upload Custom Hyperspectral Vector (.mat)")
        u_file = st.file_uploader("Choose a .mat file containing 180 bands", type=["mat"])
        if u_file is not None:
            try:
                u_spe = SpectralReader.load_from_mat(u_file)
                u_val = DataValidator.validate_spectrum(u_spe)
                if u_val["valid"]:
                    st.success("Valid 180-band hyperspectral signature loaded!")
                    u_ind = SpectralReader.calculate_vegetation_indices(u_spe)
                    st.json(u_ind)
                    u_chart = pd.DataFrame({
                        "Wavelength (nm)": get_wavelength_grid(180),
                        "Reflectance": u_spe
                    })
                    st.line_chart(u_chart, x="Wavelength (nm)", y="Reflectance")
                else:
                    st.error(f"Validation failed: {u_val['issues']}")
            except Exception as e:
                st.error(f"Could not read .mat file: {str(e)}")
except Exception as e:
    st.error(f"Dataset could not be loaded: {str(e)}")
