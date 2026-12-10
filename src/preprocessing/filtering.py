"""
TerraSpectra Spectral Filtering Module
Author: Prince (Hyperspectral Processing Specialist)
Description: Implements Savitzky-Golay smoothing and first/second derivative
filtering to enhance inflection points and remove high-frequency sensor noise.
"""

import numpy as np
from scipy.signal import savgol_filter
from sklearn.base import BaseEstimator, TransformerMixin

class SavitzkyGolayTransformer(BaseEstimator, TransformerMixin):
    """
    Savitzky-Golay digital filter for spectral vectors.
    Fits local polynomials to remove noise while preserving peak heights and widths.
    Can also compute 1st or 2nd numerical derivatives.
    """
    
    def __init__(self, window_length: int = 11, polyorder: int = 2, deriv: int = 0):
        if window_length % 2 == 0:
            raise ValueError("window_length must be an odd positive integer")
        if polyorder >= window_length:
            raise ValueError("polyorder must be strictly less than window_length")
        self.window_length = window_length
        self.polyorder = polyorder
        self.deriv = deriv
        
    def fit(self, X, y=None):
        return self
        
    def transform(self, X):
        X_arr = np.asarray(X, dtype=np.float64)
        return savgol_filter(
            X_arr, 
            window_length=self.window_length, 
            polyorder=self.polyorder, 
            deriv=self.deriv, 
            axis=1
        )
