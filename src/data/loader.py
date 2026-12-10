"""
TerraSpectra Data Loader Module
Author: Meet (Project Lead & Data Pipeline Lead)
Description: Loads hyperspectral data from the Tomato Bacterial Wilt dataset
into structured NumPy matrices and metadata DataFrames.
"""

import os
import glob
import scipy.io as sio
import numpy as np
import pandas as pd
from typing import Tuple, Dict, Any, Optional

SEVERITY_MAPPING = {
    0: "Healthy",
    1: "Infected (Asymptomatic)",
    2: "Mild Wilt (1-33%)",
    3: "Moderate Wilt (34-66%)",
    4: "Severe Wilt (67-100%)"
}

def get_wavelength_grid(n_bands: int = 180, start_nm: float = 400.0, end_nm: float = 1000.0) -> np.ndarray:
    """Returns continuous linear wavelength grid across the Specim IQ VNIR range."""
    return np.linspace(start_nm, end_nm, n_bands)

class HyperspectralDataLoader:
    """
    DataLoader for Tomato Bacterial Wilt Specim IQ Hyperspectral Dataset.
    Loads both plant-level integrated average spectra and pixel-level spatial samples.
    """
    
    def __init__(self, data_dir: str):
        self.data_dir = os.path.abspath(data_dir)
        self.wavelengths = get_wavelength_grid(180)
        self.samples_meta = []
        
    def scan_dataset(self) -> pd.DataFrame:
        """Scans the dataset folder and extracts all sample metadata."""
        if not os.path.exists(self.data_dir):
            raise FileNotFoundError(f"Dataset directory not found: {self.data_dir}")
            
        records = []
        for d in sorted(os.listdir(self.data_dir)):
            dir_path = os.path.join(self.data_dir, d)
            if not os.path.isdir(dir_path):
                continue
                
            severity = None
            for lvl in range(5):
                if d.startswith(f"Level{lvl}_"):
                    severity = lvl
                    break
                    
            if severity is None:
                continue
                
            avg_files = glob.glob(os.path.join(dir_path, "*Ave_spe.mat"))
            pix_files = glob.glob(os.path.join(dir_path, "*Pixel_spe.mat"))
            
            if avg_files and pix_files:
                records.append({
                    "sample_id": d,
                    "severity_level": severity,
                    "severity_name": SEVERITY_MAPPING[severity],
                    "dir_path": dir_path,
                    "avg_file": avg_files[0],
                    "pix_file": pix_files[0]
                })
                
        df = pd.DataFrame(records)
        self.samples_meta = records
        return df

    def load_average_spectra(self) -> Tuple[np.ndarray, np.ndarray, pd.DataFrame]:
        """
        Loads all 293 plant-level average spectra.
        Returns:
            X: np.ndarray of shape (N_samples, 180)
            y: np.ndarray of shape (N_samples,)
            meta_df: pd.DataFrame with metadata for each sample
        """
        df = self.scan_dataset()
        if len(df) == 0:
            raise ValueError(f"No valid sample directories found in {self.data_dir}")
            
        X = np.zeros((len(df), 180), dtype=np.float64)
        y = df["severity_level"].values.astype(np.int64)
        
        for idx, row in df.iterrows():
            mat = sio.loadmat(row["avg_file"])
            spe = mat["Average_spe"].flatten()
            if len(spe) != 180:
                raise ValueError(f"Sample {row['sample_id']} has {len(spe)} bands, expected 180")
            X[idx] = spe
            
        return X, y, df

    def load_pixel_spectra(self, sample_id: str) -> np.ndarray:
        """
        Loads the 500 pixel spectra for a specific sample specimen.
        Returns:
            pixels: np.ndarray of shape (500, 180)
        """
        sample_dir = os.path.join(self.data_dir, sample_id)
        pix_files = glob.glob(os.path.join(sample_dir, "*Pixel_spe.mat"))
        if not pix_files:
            raise FileNotFoundError(f"Pixel spectrum not found for {sample_id}")
            
        mat = sio.loadmat(pix_files[0])
        return mat["pretrain_pixel_ran_500"].astype(np.float64)


def load_tomato_dataset_with_fallback(main_project_dir: str) -> Tuple[np.ndarray, np.ndarray, pd.DataFrame, str]:
    """
    Loads Tomato Bacterial Wilt spectra (N=293, 180 bands) from data/raw/ if present,
    or falls back cleanly to the lightweight committed cache in data/processed/
    so GitHub clones without the 864 MB raw dataset run seamlessly.
    """
    base = os.path.abspath(main_project_dir)
    raw_dir = os.path.join(base, "data", "raw", "tomato_wilt", "Tomato bacterial wilt dataset")
    if os.path.exists(raw_dir):
        loader = HyperspectralDataLoader(raw_dir)
        X, y, df = loader.load_average_spectra()
        if len(df) > 0:
            df = df.copy()
            df["spectrum_index"] = np.arange(len(df))
            return X, y, df, "raw_mat"

    proc_dir = os.path.join(base, "data", "processed")
    x_tr_path = os.path.join(proc_dir, "X_train_raw.npy")
    x_te_path = os.path.join(proc_dir, "X_test_raw.npy")
    y_tr_path = os.path.join(proc_dir, "y_train.npy")
    y_te_path = os.path.join(proc_dir, "y_test.npy")

    if not all(os.path.exists(p) for p in [x_tr_path, x_te_path, y_tr_path, y_te_path]):
        raise FileNotFoundError(
            f"Neither raw dataset ({raw_dir}) nor processed cache ({proc_dir}) found."
        )

    X_tr = np.load(x_tr_path)
    X_te = np.load(x_te_path)
    y_tr = np.load(y_tr_path)
    y_te = np.load(y_te_path)
    X = np.vstack([X_tr, X_te]).astype(np.float64)
    y = np.concatenate([y_tr, y_te]).astype(np.int64)
    splits = ["Train"] * len(y_tr) + ["Test"] * len(y_te)

    counters = {lvl: 0 for lvl in range(5)}
    records = []
    for idx, (lvl, sp) in enumerate(zip(y, splits)):
        lvl_int = int(lvl)
        counters[lvl_int] += 1
        sid = f"Level{lvl_int}_{counters[lvl_int]:03d}" if lvl_int == 0 else f"Level{lvl_int}_{counters[lvl_int]:02d}"
        records.append({
            "sample_id": sid,
            "severity_level": lvl_int,
            "severity_name": SEVERITY_MAPPING[lvl_int],
            "split": sp,
            "spectrum_index": idx,
        })
    df = pd.DataFrame(records)
    return X, y, df, "processed_cache"


if __name__ == "__main__":
    loader = HyperspectralDataLoader(r"../../data/raw/tomato_wilt/Tomato bacterial wilt dataset")
    X, y, df = loader.load_average_spectra()
    print(f"Loaded matrix X shape: {X.shape}, y shape: {y.shape}")
    print(f"Reflectance min: {X.min():.4f}, max: {X.max():.4f}, mean: {X.mean():.4f}")
