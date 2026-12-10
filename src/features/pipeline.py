"""
TerraSpectra Feature Engineering Pipeline Module
Author: Meet (Project Lead & Data Pipeline Lead)
Description: Generates candidate feature sets for model training:
Full Bands, PCA Components, Domain Biomarkers, and Hybrid Representation.
"""

import numpy as np
from typing import Dict, Any, Tuple
from sklearn.base import BaseEstimator, TransformerMixin

from preprocessing.dimensionality_reduction import SpectralPCATransformer
from features.spectral_features import SpectralFeatureExtractor
from preprocessing.pipeline import SpectralPreprocessingPipeline

class CompositeFeaturePipeline:
    """
    Constructs 4 distinct ML-ready feature representations from raw spectra:
    1. 'full_bands': 180 SNV-smoothed spectral bands
    2. 'pca': 8 Orthogonal Principal Components
    3. 'biomarkers': 12 Domain Physiological Features
    4. 'hybrid': 20 Features (8 PCA + 12 Biomarkers)
    """
    
    def __init__(self, n_pca_components: int = 8):
        self.n_pca_components = n_pca_components
        self.preprocessor = SpectralPreprocessingPipeline(mode="snv_smooth")
        self.pca = SpectralPCATransformer(n_components=n_pca_components)
        self.biomarkers = SpectralFeatureExtractor()
        self.fitted = False
        
    def fit(self, X: np.ndarray, y=None):
        X_proc = self.preprocessor.fit_transform(X)
        self.pca.fit(X_proc)
        self.biomarkers.fit(X)
        self.fitted = True
        return self
        
    def transform(self, X: np.ndarray) -> Dict[str, np.ndarray]:
        """Transforms input spectra into all 4 representations."""
        X_proc = self.preprocessor.transform(X)
        X_pca = self.pca.transform(X_proc)
        X_bio = self.biomarkers.transform(X)
        X_hybrid = np.hstack([X_pca, X_bio])
        
        return {
            "full_bands": X_proc,
            "pca": X_pca,
            "biomarkers": X_bio,
            "hybrid": X_hybrid
        }
        
    def fit_transform(self, X: np.ndarray, y=None) -> Dict[str, np.ndarray]:
        return self.fit(X, y).transform(X)
