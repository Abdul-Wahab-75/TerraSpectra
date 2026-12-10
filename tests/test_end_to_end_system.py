"""
TerraSpectra Integrated End-to-End Pytest Suite (Meet - Day 14)
Tests full data loading, input validation guardrails, pipeline inference,
and explainability contracts.
"""

import os
import sys
import time
import joblib
import numpy as np
import pytest

MAIN_PROJ = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(MAIN_PROJ, "src"))

from data.loader import load_tomato_dataset_with_fallback
from data.validator import DataValidator
from models.pipeline import DiseasePredictionPipeline


def test_dataset_scan_and_load():
    X, y, df, mode = load_tomato_dataset_with_fallback(MAIN_PROJ)
    assert len(df) == 293
    assert X.shape == (293, 180)
    assert y.shape == (293,)
    assert mode in {"raw_mat", "processed_cache"}
    assert DataValidator.validate_spectrum(X[0])["valid"] is True


def test_validator_rejects_corrupt_spectra():
    bad_nan = np.ones(180)
    bad_nan[10] = np.nan
    assert DataValidator.validate_spectrum(bad_nan)["valid"] is False

    bad_len = np.ones(120)
    assert DataValidator.validate_spectrum(bad_len)["valid"] is False


def test_end_to_end_explain_spectrum_and_latency():
    feat_pipe = joblib.load(os.path.join(MAIN_PROJ, "models", "feature_pipeline.joblib"))
    rf = joblib.load(os.path.join(MAIN_PROJ, "models", "trained", "random_forest_baseline.joblib"))
    pipe = DiseasePredictionPipeline(feat_pipe, rf)

    X_test_raw = np.load(os.path.join(MAIN_PROJ, "data", "processed", "X_test_raw.npy"))
    t0 = time.perf_counter()
    res = pipe.explain_spectrum(X_test_raw[0], top_k=5)
    elapsed_ms = (time.perf_counter() - t0) * 1000.0

    assert 0 <= res["predicted_level"] <= 4
    assert 0.0 <= res["confidence"] <= 1.0
    assert len(res["top_attributions"]) == 5
    assert abs(res["confidence"] - res["attribution_sum_check"]) < 1e-3
    assert elapsed_ms < 5000.0

    with pytest.raises(ValueError):
        pipe.predict_spectrum(np.ones(100))
