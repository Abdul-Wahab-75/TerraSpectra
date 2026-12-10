"""
TerraSpectra Model Explainability Engine
Author: Shravani (Machine Learning Specialist)
Description: Computes global Permutation Importance and exact local Tree-Path
Feature Attributions (Saabas/Tree-decomposition) for Random Forest models on the
20-D Hybrid feature space (8 PCA + 12 Physiological Biomarkers).
"""

import os
import numpy as np
import pandas as pd
from typing import Dict, Any, List, Tuple
from sklearn.inspection import permutation_importance

HYBRID_FEATURE_NAMES: List[str] = [
    "PC1", "PC2", "PC3", "PC4", "PC5", "PC6", "PC7", "PC8",
    "NDVI", "NDRE", "PRI", "CI_green", "CI_rededge", "WBI",
    "REP_nm", "Chl_Depth", "Stat_Mean", "Stat_Std", "Stat_Skew", "Stat_Kurt"
]


def _unwrap_rf_estimator(model: Any):
    """Extracts underlying sklearn RandomForestClassifier from wrapper or direct model."""
    if hasattr(model, "model") and hasattr(model.model, "estimators_"):
        return model.model
    if hasattr(model, "estimators_"):
        return model
    raise TypeError("Model must be a fitted RandomForestClassifier or BaselineRandomForest wrapper.")


def compute_local_tree_attributions(model: Any, X: np.ndarray, feature_names: List[str] = None) -> Tuple[np.ndarray, np.ndarray]:
    """
    Computes exact local additive feature contributions along decision tree paths
    for every sample in X across all classes:
        prior[c] + sum_j contributions[i, j, c] == predict_proba(X)[i, c]

    Args:
        model: Fitted RandomForestClassifier or BaselineRandomForest.
        X: Array of shape (N, F).
        feature_names: Optional list of feature names.

    Returns:
        contributions: ndarray of shape (N, F, C)
        base_prior: ndarray of shape (C,)
    """
    rf = _unwrap_rf_estimator(model)
    X_arr = np.asarray(X, dtype=np.float64)
    n_samples, n_features = X_arr.shape
    n_classes = len(rf.classes_)
    n_trees = len(rf.estimators_)

    contributions = np.zeros((n_samples, n_features, n_classes), dtype=np.float64)
    prior_sum = np.zeros(n_classes, dtype=np.float64)

    for tree in rf.estimators_:
        t = tree.tree_
        # Convert raw node class counts/weighted counts into probability distributions
        node_vals = t.value[:, 0, :]  # (n_nodes, n_classes)
        row_sums = np.maximum(node_vals.sum(axis=1, keepdims=True), 1e-12)
        node_probs = node_vals / row_sums

        prior_sum += node_probs[0]

        decision_path = tree.decision_path(X_arr)
        for i in range(n_samples):
            path_nodes = decision_path[i].indices
            for step in range(len(path_nodes) - 1):
                parent = path_nodes[step]
                child = path_nodes[step + 1]
                feat_idx = t.feature[parent]
                if feat_idx >= 0:
                    delta = node_probs[child] - node_probs[parent]
                    contributions[i, feat_idx, :] += delta

    contributions /= n_trees
    base_prior = prior_sum / n_trees
    return contributions, base_prior


def explain_single_sample(
    model: Any,
    x_hybrid: np.ndarray,
    target_class: int = None,
    feature_names: List[str] = None
) -> Dict[str, Any]:
    """
    Explains a single 20-D Hybrid sample by returning top positive and negative
    feature attributions for the predicted (or specified) class.
    """
    names = feature_names or HYBRID_FEATURE_NAMES
    x_2d = np.asarray(x_hybrid, dtype=np.float64).reshape(1, -1)
    rf = _unwrap_rf_estimator(model)
    probs = rf.predict_proba(x_2d)[0]
    classes = list(rf.classes_)

    if target_class is None:
        class_idx = int(np.argmax(probs))
        target_class = int(classes[class_idx])
    else:
        class_idx = classes.index(target_class)

    contribs, prior = compute_local_tree_attributions(rf, x_2d, names)
    sample_contribs = contribs[0, :, class_idx]

    df_attr = pd.DataFrame({
        "feature": names,
        "feature_value": x_2d[0],
        "contribution": sample_contribs,
        "abs_contribution": np.abs(sample_contribs)
    }).sort_values(by="abs_contribution", ascending=False).reset_index(drop=True)

    return {
        "target_class": target_class,
        "base_prior": float(prior[class_idx]),
        "predicted_probability": float(probs[class_idx]),
        "attribution_sum_check": float(prior[class_idx] + sample_contribs.sum()),
        "attributions": df_attr
    }


def compute_global_permutation_importance(
    model: Any,
    X_test: np.ndarray,
    y_test: np.ndarray,
    feature_names: List[str] = None,
    n_repeats: int = 25,
    random_state: int = 42
) -> pd.DataFrame:
    """Computes global permutation importance (Macro F1 drop) and MDI on held-out test set."""
    names = feature_names or HYBRID_FEATURE_NAMES
    rf = _unwrap_rf_estimator(model)

    perm = permutation_importance(
        rf,
        np.asarray(X_test, dtype=np.float64),
        np.asarray(y_test),
        scoring="f1_macro",
        n_repeats=n_repeats,
        random_state=random_state,
        n_jobs=-1
    )

    df_imp = pd.DataFrame({
        "feature": names,
        "mdi_importance": rf.feature_importances_,
        "perm_f1_mean": perm.importances_mean,
        "perm_f1_std": perm.importances_std
    }).sort_values(by="perm_f1_mean", ascending=False).reset_index(drop=True)

    return df_imp
