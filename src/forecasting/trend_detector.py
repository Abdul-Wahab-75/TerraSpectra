"""
TerraSpectra Non-Parametric Trend & Sequential Abrupt Change Detector
Author: Shravani (Machine Learning Specialist)
Description: Implements Mann-Kendall trend test, Sen's slope estimator, Sequential
Mann-Kendall (UFk / UBk) abrupt change detection, and naive/AR(1) walk-forward checks.
"""

import numpy as np
import pandas as pd
from scipy.stats import norm
from typing import Dict, Any, List, Tuple


def mann_kendall_test(series: np.ndarray, alpha: float = 0.05) -> Dict[str, Any]:
    """
    Performs the Mann-Kendall non-parametric monotonic trend test and computes Sen's slope.
    """
    s = np.asarray(series, dtype=np.float64)
    n = len(s)
    S = 0
    slopes: List[float] = []
    for i in range(n - 1):
        for j in range(i + 1, n):
            diff = s[j] - s[i]
            if diff > 0:
                S += 1
            elif diff < 0:
                S -= 1
            slopes.append(diff / (j - i))

    sen_slope = float(np.median(slopes)) if slopes else 0.0

    # Variance with tie correction
    _, counts = np.unique(s, return_counts=True)
    var_s = (n * (n - 1) * (2 * n + 5) - np.sum(counts * (counts - 1) * (2 * counts + 5))) / 18.0
    if var_s <= 0:
        Z = 0.0
    elif S > 0:
        Z = (S - 1.0) / np.sqrt(var_s)
    elif S < 0:
        Z = (S + 1.0) / np.sqrt(var_s)
    else:
        Z = 0.0

    p_value = float(2.0 * (1.0 - norm.cdf(abs(Z))))
    tau = float(S / (0.5 * n * (n - 1))) if n > 1 else 0.0
    significant = bool(p_value < alpha)
    direction = "No Significant Trend" if not significant else ("Increasing" if Z > 0 else "Decreasing")

    return {
        "S": int(S),
        "Z": round(float(Z), 4),
        "kendall_tau": round(tau, 4),
        "p_value": round(p_value, 5),
        "sen_slope_per_step": round(sen_slope, 5),
        "significant_alpha_05": significant,
        "trend_direction": direction
    }


def sequential_mann_kendall_uf_ub(series: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    """
    Computes forward (UFk) and backward (UBk) sequential Mann-Kendall statistics
    for abrupt regime/stress-onset change detection.
    """
    def _uf(seq: np.ndarray) -> np.ndarray:
        n = len(seq)
        uf = np.zeros(n, dtype=np.float64)
        for k in range(2, n + 1):
            sk = 0
            for i in range(k):
                for j in range(i):
                    if seq[i] > seq[j]:
                        sk += 1
            e_sk = k * (k - 1) / 4.0
            v_sk = k * (k - 1) * (2 * k + 5) / 72.0
            uf[k - 1] = (sk - e_sk) / np.sqrt(v_sk) if v_sk > 0 else 0.0
        return uf

    s = np.asarray(series, dtype=np.float64)
    ufk = _uf(s)
    ubk = -_uf(s[::-1])[::-1]
    return ufk, ubk


def detect_first_crossing_day(days: np.ndarray, ufk: np.ndarray, ubk: np.ndarray) -> int:
    """Finds the earliest observation day where UFk and UBk cross inside significance bounds."""
    diff = ufk - ubk
    for i in range(1, len(diff)):
        if diff[i - 1] * diff[i] <= 0 and (abs(ufk[i]) < 1.96):
            return int(days[i])
    return int(days[np.argmax(np.abs(ufk))])


def evaluate_walk_forward_persistence_vs_linear(series: np.ndarray) -> Dict[str, float]:
    """
    Compares 1-step-ahead walk-forward Linear Drift vs Persistence baseline on a short sequence.
    Strictly uses past points (0..t) to forecast t+1 (min_train=4).
    """
    s = np.asarray(series, dtype=np.float64)
    errs_persist, errs_linear = [], []
    for t in range(4, len(s)):
        y_true = s[t]
        y_persist = s[t - 1]
        x_past = np.arange(t, dtype=np.float64)
        slope, intercept = np.polyfit(x_past, s[:t], 1)
        y_lin = slope * t + intercept
        errs_persist.append(abs(y_true - y_persist))
        errs_linear.append(abs(y_true - y_lin))
    return {
        "n_eval_steps": len(errs_persist),
        "persistence_mae": round(float(np.mean(errs_persist)), 5),
        "linear_trend_mae": round(float(np.mean(errs_linear)), 5),
    }
