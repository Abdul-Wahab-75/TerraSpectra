"""
TerraSpectra Dimensionality Reduction Module
Author: Prince (Hyperspectral Processing Specialist)
Description: Implements Principal Component Analysis (PCA) tailored for
continuous hyperspectral signatures with loadings and scree metrics.
"""

import numpy as np
from sklearn.decomposition import PCA
from sklearn.base import BaseEstimator, TransformerMixin
from typing import Dict, Any, Tuple

class SpectralPCATransformer(BaseEstimator, TransformerMixin):
    """
    Applies PCA dimensionality reduction to hyperspectral vectors.
    Compresses high-dimensional collinear bands (180) into orthogonal
    principal components while capturing >= 95% of total variance.
    """
    
    def __init__(self, n_components: int = 8):
        self.n_components = n_components
        self.pca = PCA(n_components=self.n_components)
        self.explained_variance_ratio_ = None
        self.cumulative_variance_ = None
        
    def fit(self, X: np.ndarray, y=None):
        X_arr = np.asarray(X, dtype=np.float64)
        self.pca.fit(X_arr)
        self.explained_variance_ratio_ = self.pca.explained_variance_ratio_
        self.cumulative_variance_ = np.cumsum(self.explained_variance_ratio_)
        return self
        
    def transform(self, X: np.ndarray) -> np.ndarray:
        X_arr = np.asarray(X, dtype=np.float64)
        return self.pca.transform(X_arr)
        
    def get_loadings(self) -> np.ndarray:
        """Returns PCA eigenvectors (loadings) of shape (n_components, 180)."""
        return self.pca.components_

    def get_variance_summary(self) -> Dict[str, Any]:
        """Returns variance metrics per principal component."""
        return {
            "n_components": self.n_components,
            "individual_variance_pct": (self.explained_variance_ratio_ * 100).tolist(),
            "cumulative_variance_pct": (self.cumulative_variance_ * 100).tolist()
        }
