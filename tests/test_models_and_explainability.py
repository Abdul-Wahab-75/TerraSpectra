"""
TerraSpectra ML Models, Explainability & Temporal Analysis Pytest Suite (Shravani - Day 14)
"""

import os
import sys
import joblib
import numpy as np
from sklearn.metrics import accuracy_score, f1_score

os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"
import torch

MAIN_PROJ = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(MAIN_PROJ, "src"))

from models.explainability import compute_local_tree_attributions
from models.cnn_model import Spectral1DCNN
from forecasting.trend_detector import mann_kendall_test, sequential_mann_kendall_uf_ub


def test_champion_rf_heldout_metrics_and_additivity():
    feat_pipe = joblib.load(os.path.join(MAIN_PROJ, "models", "feature_pipeline.joblib"))
    rf = joblib.load(os.path.join(MAIN_PROJ, "models", "trained", "random_forest_baseline.joblib"))
    X_test_raw = np.load(os.path.join(MAIN_PROJ, "data", "processed", "X_test_raw.npy"))
    y_test = np.load(os.path.join(MAIN_PROJ, "data", "processed", "y_test.npy"))

    X_hybrid = feat_pipe.transform(X_test_raw)["hybrid"]
    y_pred = rf.predict(X_hybrid)
    assert accuracy_score(y_test, y_pred) >= 0.80
    assert f1_score(y_test, y_pred, average="macro") >= 0.80
    assert int(np.sum(np.abs(y_test - y_pred) >= 2)) == 0

    contribs, priors = compute_local_tree_attributions(rf, X_hybrid)
    probs = rf.predict_proba(X_hybrid)
    recon = priors[None, :] + contribs.sum(axis=1)
    assert float(np.max(np.abs(probs - recon))) < 1e-6


def test_cnn_checkpoint_forward_pass():
    cnn = Spectral1DCNN(in_bands=180, num_classes=5)
    ckpt = torch.load(os.path.join(MAIN_PROJ, "models", "trained", "spectral_1d_cnn.pt"), map_location="cpu")
    cnn.load_state_dict(ckpt["model_state_dict"] if "model_state_dict" in ckpt else ckpt)
    cnn.eval()
    with torch.no_grad():
        out = cnn(torch.randn(3, 1, 180))
    assert out.shape == (3, 5)


def test_mann_kendall_synthetic_trend():
    dec = np.linspace(1.0, 0.1, 12)
    res = mann_kendall_test(dec)
    assert res["significant_alpha_05"] is True
    assert res["trend_direction"] == "Decreasing"
    ufk, ubk = sequential_mann_kendall_uf_ub(dec)
    assert len(ufk) == len(dec) and len(ubk) == len(dec)
