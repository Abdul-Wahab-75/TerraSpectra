"""
TerraSpectra Temporal Hyperspectral Data Loader (Pine Wilt Secondary Dataset)
Author: Meet (Project Lead & Data Pipeline Lead)
Description: Parses longitudinal inoculated pine branch reflectance sheets
(11 observation dates, 2024.07.03 to 2024.08.08) across 350-2400 nm.
Explicitly documents forestry pathology vs agricultural crop distinction.
"""

import os
from datetime import datetime
from typing import Dict, Tuple, List
import numpy as np
import pandas as pd


PINE_WILT_XLSX_REL = os.path.join(
    "data", "raw", "pine_wilt", "Early Monitoring Dataset for Pine Wilt Disease (PW",
    "Data", "接种枝条光谱预处理数据.xlsx"
)

SPECIMEN_LABEL_MAP = {
    "示例-嫩": "Young Needles (Specimen A)",
    "示例-老": "Mature Needles (Specimen B)"
}


def get_pine_wilt_excel_path(main_project_dir: str) -> str:
    return os.path.join(os.path.abspath(main_project_dir), PINE_WILT_XLSX_REL)


def load_pine_wilt_longitudinal_spectra(xlsx_path: str) -> Tuple[pd.DataFrame, np.ndarray, Dict[str, np.ndarray]]:
    """
    Loads the 11 longitudinal observation dates from the Pine Wilt Excel workbook.
    Aligns all dates onto the common 350-2400 nm wavelength grid (2051 bands).

    Returns:
        meta_df: DataFrame with date, days_since_start, specimen_raw, specimen_name
        wavelengths: 1D array [350..2400]
        spectra_by_specimen: Dict mapping specimen_name -> ndarray of shape (11, 2051)
    """
    if not os.path.exists(xlsx_path):
        raise FileNotFoundError(f"Pine Wilt workbook not found: {xlsx_path}")

    xl = pd.ExcelFile(xlsx_path)
    common_wl = np.arange(350, 2401, dtype=int)  # 2051 continuous bands (350-2400 nm)
    wl_cols = list(common_wl)

    base_date = datetime.strptime(xl.sheet_names[0], "%Y.%m.%d")
    records = []
    specimen_arrays: Dict[str, List[np.ndarray]] = {v: [] for v in SPECIMEN_LABEL_MAP.values()}

    for sheet in xl.sheet_names:
        obs_date = datetime.strptime(sheet, "%Y.%m.%d")
        days_elapsed = (obs_date - base_date).days
        df = pd.read_excel(xlsx_path, sheet_name=sheet)
        id_col = df.columns[0]

        for raw_key, clean_name in SPECIMEN_LABEL_MAP.items():
            row = df[df[id_col].astype(str).str.strip() == raw_key]
            if row.empty:
                raise ValueError(f"Expected specimen '{raw_key}' missing in sheet '{sheet}'")
            spectrum = row[wl_cols].iloc[0].to_numpy(dtype=np.float64)
            specimen_arrays[clean_name].append(spectrum)
            records.append({
                "date": sheet,
                "days_elapsed": days_elapsed,
                "specimen_raw": raw_key,
                "specimen_name": clean_name,
                "mean_reflectance": float(np.mean(spectrum)),
                "max_reflectance": float(np.max(spectrum)),
            })

    meta_df = pd.DataFrame(records)
    spectra_dict = {k: np.vstack(v) for k, v in specimen_arrays.items()}
    return meta_df, common_wl.astype(np.float64), spectra_dict


def get_temporal_feasibility_audit() -> Dict[str, str]:
    """Documents the strict scientific boundary for forecasting vs trend monitoring."""
    return {
        "primary_dataset": "Tomato Bacterial Wilt (N=293 plants, 400-1000 nm, cross-sectional)",
        "primary_capability": "Disease Severity Classification & Pre-Symptomatic Detection (no repeated time-series)",
        "secondary_dataset": "Pine Wilt Disease Early Monitoring (11 longitudinal dates, Day 0-36, 350-2400 nm)",
        "domain_distinction": "Forestry pathology (Bursaphelenchus xylophilus in pine needles), NOT annual agricultural crop disease",
        "temporal_sample_size": "2 longitudinal branch trajectories (Young vs Mature needles) across 11 dates",
        "forecasting_boundary": "Supports statistical trend analysis (Mann-Kendall), ATSI sensitivity ranking, and abrupt change detection; N=2 trajectories is insufficient to train supervised multi-plant future disease forecasting models."
    }
