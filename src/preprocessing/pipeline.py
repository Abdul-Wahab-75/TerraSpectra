"""
TerraSpectra Integrated Spectral Preprocessing Pipeline
Author: Meet (Project Lead & Data Pipeline Lead)
Description: Modular Scikit-Learn Pipeline combining SNV Normalization and
Savitzky-Golay filtering with artifact serialization.
"""

import os
import joblib
import numpy as np
from sklearn.pipeline import Pipeline
from typing import Optional, Dict, Any

from preprocessing.normalization import SNVTransformer, SpectralMinMaxScaler
from preprocessing.filtering import SavitzkyGolayTransformer

class SpectralPreprocessingPipeline:
    """
    Unified end-to-end preprocessing pipeline for hyperspectral reflectance vectors.
    Available configurations:
    - 'snv_smooth': SNV -> Savitzky-Golay smoothing (default)
    - 'snv_deriv':  SNV -> Savitzky-Golay 1st derivative (for slope analysis)
    - 'smooth_only': Savitzky-Golay smoothing without SNV
    - 'raw': Pass-through
    """
    
    def __init__(self, mode: str = "snv_smooth", window_length: int = 11, polyorder: int = 2):
        self.mode = mode
        self.window_length = window_length
        self.polyorder = polyorder
        self.pipeline = self._build_pipeline()
        
    def _build_pipeline(self) -> Pipeline:
        if self.mode == "snv_smooth":
            return Pipeline([
                ("snv", SNVTransformer()),
                ("savgol", SavitzkyGolayTransformer(window_length=self.window_length, polyorder=self.polyorder, deriv=0))
            ])
        elif self.mode == "snv_deriv":
            return Pipeline([
                ("snv", SNVTransformer()),
                ("savgol_deriv", SavitzkyGolayTransformer(window_length=self.window_length, polyorder=self.polyorder, deriv=1))
            ])
        elif self.mode == "smooth_only":
            return Pipeline([
                ("savgol", SavitzkyGolayTransformer(window_length=self.window_length, polyorder=self.polyorder, deriv=0))
            ])
        elif self.mode == "raw":
            return Pipeline([
                ("passthrough", "passthrough")
            ])
        else:
            raise ValueError(f"Unknown preprocessing mode: {self.mode}")

    def fit(self, X: np.ndarray, y: Optional[np.ndarray] = None):
        """Fits pipeline on training spectra."""
        self.pipeline.fit(X, y)
        return self

    def transform(self, X: np.ndarray) -> np.ndarray:
        """Transforms input spectra."""
        return self.pipeline.transform(X)

    def fit_transform(self, X: np.ndarray, y: Optional[np.ndarray] = None) -> np.ndarray:
        """Fits and transforms input spectra."""
        return self.pipeline.fit_transform(X, y)

    def save(self, filepath: str):
        """Serializes fitted pipeline to disk."""
        os.makedirs(os.path.dirname(os.path.abspath(filepath)), exist_ok=True)
        joblib.dump(self, filepath)

    @classmethod
    def load(cls, filepath: str) -> "SpectralPreprocessingPipeline":
        """Loads serialized pipeline from disk."""
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Pipeline file not found: {filepath}")
        return joblib.load(filepath)
