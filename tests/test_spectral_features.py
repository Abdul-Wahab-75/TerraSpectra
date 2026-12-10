"""
TerraSpectra Spectral Preprocessing & Feature Engineering Pytest Suite (Prince - Day 14)
"""

import os
import sys
import joblib
import numpy as np

MAIN_PROJ = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(MAIN_PROJ, "src"))

from preprocessing.normalization import SNVTransformer
from preprocessing.filtering import SavitzkyGolayTransformer
from features.spectral_features import SpectralFeatureExtractor


def test_snv_normalization_invariance():
    rng = np.random.default_rng(42)
    X = rng.uniform(0.1, 0.9, size=(10, 180))
    X_snv = SNVTransformer().fit_transform(X)
    assert np.allclose(np.mean(X_snv, axis=1), 0.0, atol=1e-6)
    assert np.allclose(np.std(X_snv, axis=1), 1.0, atol=1e-6)


def test_savgol_smooths_high_frequency_noise():
    rng = np.random.default_rng(0)
    x_grid = np.linspace(0, 3.14, 180)
    clean = np.sin(x_grid)[None, :]
    noisy = clean + rng.normal(0, 0.05, size=clean.shape)
    smoothed = SavitzkyGolayTransformer(window_length=11, polyorder=2).transform(noisy)
    assert np.mean((smoothed - clean) ** 2) < np.mean((noisy - clean) ** 2)


def test_composite_feature_pipeline_dimensions_and_pca_variance():
    feat_pipe = joblib.load(os.path.join(MAIN_PROJ, "models", "feature_pipeline.joblib"))
    X_test_raw = np.load(os.path.join(MAIN_PROJ, "data", "processed", "X_test_raw.npy"))
    feats = feat_pipe.transform(X_test_raw[:5])

    assert feats["full_bands"].shape == (5, 180)
    assert feats["pca"].shape == (5, 8)
    assert feats["biomarkers"].shape == (5, len(SpectralFeatureExtractor.FEATURE_NAMES))
    assert feats["hybrid"].shape == (5, 20)
    assert float(feat_pipe.pca.cumulative_variance_[-1]) >= 0.95
