"""
TerraSpectra Temporal Spectral Indices & ATSI Calculator
Author: Prince (Hyperspectral Processing Specialist)
Description: Computes narrow-band longitudinal optical indices across the 350-2400 nm
Pine Wilt trajectories and ranks temporal sensitivity using the ATSI metric.
"""

import numpy as np
import pandas as pd
from typing import Dict, List


def _band(wl: np.ndarray, spe: np.ndarray, target_nm: float) -> float:
    idx = int(np.argmin(np.abs(wl - target_nm)))
    return float(spe[idx])


def compute_pine_indices(wavelengths: np.ndarray, spectrum: np.ndarray) -> Dict[str, float]:
    """Computes key physiological optical indices from a 350-2400 nm spectrum."""
    r531 = _band(wavelengths, spectrum, 531.0)
    r550 = _band(wavelengths, spectrum, 550.0)
    r570 = _band(wavelengths, spectrum, 570.0)
    r670 = _band(wavelengths, spectrum, 670.0)
    r680 = _band(wavelengths, spectrum, 680.0)
    r705 = _band(wavelengths, spectrum, 705.0)
    r750 = _band(wavelengths, spectrum, 750.0)
    r800 = _band(wavelengths, spectrum, 800.0)
    r900 = _band(wavelengths, spectrum, 900.0)
    r970 = _band(wavelengths, spectrum, 970.0)
    r1600 = _band(wavelengths, spectrum, 1600.0)

    eps = 1e-8
    return {
        "NDVI": (r800 - r670) / (r800 + r670 + eps),
        "NDRE": (r750 - r705) / (r750 + r705 + eps),
        "PRI": (r531 - r570) / (r531 + r570 + eps),
        "PSRI": (r680 - r550) / (r750 + eps),
        "CI_green": (r750 / (r550 + eps)) - 1.0,
        "WBI": r900 / (r970 + eps),
        "MSI_SWIR": r1600 / (r800 + eps),
        "NDWI_SWIR": (r800 - r1600) / (r800 + r1600 + eps),
    }


def compute_temporal_index_table(meta_df: pd.DataFrame, wavelengths: np.ndarray, spectra_by_specimen: Dict[str, np.ndarray]) -> pd.DataFrame:
    """Builds longitudinal dataframe of all physiological indices across observation dates."""
    rows = []
    dates_df = meta_df[["date", "days_elapsed"]].drop_duplicates().sort_values("days_elapsed").reset_index(drop=True)

    for specimen_name, mat in spectra_by_specimen.items():
        for t_idx in range(len(dates_df)):
            idx_vals = compute_pine_indices(wavelengths, mat[t_idx])
            row = {
                "specimen_name": specimen_name,
                "date": dates_df.loc[t_idx, "date"],
                "days_elapsed": int(dates_df.loc[t_idx, "days_elapsed"]),
            }
            row.update(idx_vals)
            rows.append(row)

    return pd.DataFrame(rows)


def compute_atsi_ranking(temporal_df: pd.DataFrame) -> pd.DataFrame:
    """
    Computes Average Temporal Sensitivity Index (ATSI) across specimens:
        TSI = 0.5 * std(norm_series) + 0.5 * mean(|diff(norm_series)|)
    Higher ATSI indicates stronger longitudinal sensitivity to disease progression.
    """
    index_cols = ["NDVI", "NDRE", "PRI", "PSRI", "CI_green", "WBI", "MSI_SWIR", "NDWI_SWIR"]
    results = []

    for col in index_cols:
        tsi_list: List[float] = []
        for _, grp in temporal_df.groupby("specimen_name"):
            s = grp.sort_values("days_elapsed")[col].to_numpy(dtype=np.float64)
            s_min, s_max = np.min(s), np.max(s)
            norm_s = np.full_like(s, 0.5) if np.isclose(s_max, s_min) else (s - s_min) / (s_max - s_min)
            nsd = float(np.std(norm_s))
            masd = float(np.mean(np.abs(np.diff(norm_s)))) if len(norm_s) > 1 else 0.0
            tsi_list.append(0.5 * nsd + 0.5 * masd)
        results.append({
            "spectral_index": col,
            "atsi_score": round(float(np.mean(tsi_list)), 4),
            "young_needle_tsi": round(float(tsi_list[0]), 4),
            "mature_needle_tsi": round(float(tsi_list[1]), 4) if len(tsi_list) > 1 else round(float(tsi_list[0]), 4),
        })

    return pd.DataFrame(results).sort_values(by="atsi_score", ascending=False).reset_index(drop=True)
