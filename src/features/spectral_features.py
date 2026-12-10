"""
TerraSpectra Feature Extraction Module
Author: Prince (Hyperspectral Processing Specialist)
Description: Extracts domain-specific physiological biomarkers from hyperspectral signatures:
vegetation indices, Red Edge Position (REP), and curve shape metrics.
"""

import numpy as np
import pandas as pd
from scipy.stats import skew, kurtosis
from sklearn.base import BaseEstimator, TransformerMixin

from preprocessing.spectral_reader import SpectralReader
from preprocessing.filtering import SavitzkyGolayTransformer
from data.loader import get_wavelength_grid

class SpectralFeatureExtractor(BaseEstimator, TransformerMixin):
    """
    Extracts a 12-dimensional engineered feature vector per spectrum:
    - 6 Optical Indices: NDVI, NDRE, PRI, CI_green, CI_rededge, WBI
    - 1 Red Edge Position (REP): Wavelength of max dR/dlambda in 700-750 nm
    - 1 Chlorophyll Absorption Depth: (R550 - R670) / (R550 + R670)
    - 4 Statistical Moments: Mean, Std, Skewness, Kurtosis
    """
    
    FEATURE_NAMES = [
        "NDVI", "NDRE", "PRI", "CI_green", "CI_rededge", "WBI",
        "REP_nm", "Chl_Depth", "Stat_Mean", "Stat_Std", "Stat_Skew", "Stat_Kurt"
    ]
    
    def __init__(self):
        self.wavelengths = get_wavelength_grid(180)
        self.deriv_filter = SavitzkyGolayTransformer(window_length=11, polyorder=2, deriv=1)
        self.re_mask = (self.wavelengths >= 690.0) & (self.wavelengths <= 750.0)
        self.re_wavelengths = self.wavelengths[self.re_mask]
        
    def fit(self, X, y=None):
        return self
        
    def transform(self, X: np.ndarray) -> np.ndarray:
        X_arr = np.asarray(X, dtype=np.float64)
        N = X_arr.shape[0]
        feats = np.zeros((N, len(self.FEATURE_NAMES)), dtype=np.float64)
        
        # Compute 1st derivatives across batch for REP extraction
        X_deriv = self.deriv_filter.transform(X_arr)
        
        for i in range(N):
            spe = X_arr[i]
            # 1-6. Optical indices
            ind = SpectralReader.calculate_vegetation_indices(spe)
            feats[i, 0] = ind["NDVI"]
            feats[i, 1] = ind["NDRE"]
            feats[i, 2] = ind["PRI"]
            feats[i, 3] = ind["CI_green"]
            feats[i, 4] = ind["CI_rededge"]
            feats[i, 5] = ind["WBI"]
            
            # 7. Red Edge Position (REP)
            deriv_re = X_deriv[i, self.re_mask]
            max_re_idx = np.argmax(deriv_re)
            feats[i, 6] = self.re_wavelengths[max_re_idx]
            
            # 8. Chlorophyll Depth
            r550 = spe[SpectralReader.get_band_index(550.0)]
            r670 = spe[SpectralReader.get_band_index(670.0)]
            feats[i, 7] = (r550 - r670) / (r550 + r670 + 1e-8)
            
            # 9-12. Statistical Moments
            feats[i, 8] = np.mean(spe)
            feats[i, 9] = np.std(spe)
            feats[i, 10] = skew(spe)
            feats[i, 11] = kurtosis(spe)
            
        return feats
        
    def transform_to_df(self, X: np.ndarray) -> pd.DataFrame:
        """Transforms and returns formatted DataFrame with human-readable column names."""
        arr = self.transform(X)
        return pd.DataFrame(arr, columns=self.FEATURE_NAMES)
