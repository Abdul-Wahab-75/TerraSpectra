"""
TerraSpectra Spectral Normalization Module
Author: Prince (Hyperspectral Processing Specialist)
Description: Implements Standard Normal Variate (SNV) and Spectral Min-Max scaling
to eliminate scattering and path-length baseline shifts.
"""

import numpy as np
from sklearn.base import BaseEstimator, TransformerMixin

class SNVTransformer(BaseEstimator, TransformerMixin):
    """
    Standard Normal Variate (SNV) transformation.
    For each spectrum (row), centers by row mean and scales by row standard deviation:
        x_norm = (x - mean(x)) / (std(x) + eps)
    Eliminates additive baseline offsets and multiplicative light scattering effects.
    """
    
    def __init__(self, eps: float = 1e-8):
        self.eps = eps
        
    def fit(self, X, y=None):
        return self
        
    def transform(self, X):
        X_arr = np.asarray(X, dtype=np.float64)
        means = np.mean(X_arr, axis=1, keepdims=True)
        stds = np.std(X_arr, axis=1, keepdims=True)
        return (X_arr - means) / (stds + self.eps)

class SpectralMinMaxScaler(BaseEstimator, TransformerMixin):
    """Row-wise min-max scaler projecting each spectrum into [0, 1]."""
    
    def __init__(self, eps: float = 1e-8):
        self.eps = eps
        
    def fit(self, X, y=None):
        return self
        
    def transform(self, X):
        X_arr = np.asarray(X, dtype=np.float64)
        mins = np.min(X_arr, axis=1, keepdims=True)
        maxs = np.max(X_arr, axis=1, keepdims=True)
        return (X_arr - mins) / (maxs - mins + self.eps)
