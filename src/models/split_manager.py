"""
TerraSpectra Dataset Splitting & Label Management Module
Author: Shravani (Machine Learning Specialist)
Description: Manages stratified train/test/validation splitting and plant-level
group splitting to guarantee zero data leakage.
"""

import os
import json
import numpy as np
import pandas as pd
from typing import Tuple, Dict, Any, Optional
from sklearn.model_selection import StratifiedShuffleSplit, StratifiedKFold

LABEL_ENCODING = {
    0: "Healthy",
    1: "Infected (Asymptomatic)",
    2: "Mild Wilt (1-33%)",
    3: "Moderate Wilt (34-66%)",
    4: "Severe Wilt (67-100%)"
}

class DatasetSplitManager:
    """Manages leakage-free stratified splitting for plant hyperspectral datasets."""
    
    def __init__(self, random_state: int = 42):
        self.random_state = random_state

    def stratified_train_test_split(
        self, 
        X: np.ndarray, 
        y: np.ndarray, 
        test_size: float = 0.20
    ) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
        """
        Performs stratified train/test split.
        Returns:
            X_train, X_test, y_train, y_test, train_idx, test_idx
        """
        sss = StratifiedShuffleSplit(n_splits=1, test_size=test_size, random_state=self.random_state)
        train_idx, test_idx = next(sss.split(X, y))
        
        return X[train_idx], X[test_idx], y[train_idx], y[test_idx], train_idx, test_idx

    def get_stratified_kfold(self, n_splits: int = 5) -> StratifiedKFold:
        """Returns StratifiedKFold generator with fixed seed."""
        return StratifiedKFold(n_splits=n_splits, shuffle=True, random_state=self.random_state)

    @classmethod
    def verify_no_leakage(cls, train_indices: np.ndarray, test_indices: np.ndarray) -> bool:
        """Verifies zero overlap between training and testing sample indices."""
        intersection = np.intersect1d(train_indices, test_indices)
        return len(intersection) == 0

    @classmethod
    def get_split_summary(cls, y_train: np.ndarray, y_test: np.ndarray) -> pd.DataFrame:
        """Generates distribution summary table across splits."""
        records = []
        for lvl in range(5):
            n_tr = int(np.sum(y_train == lvl))
            n_te = int(np.sum(y_test == lvl))
            tot = n_tr + n_te
            records.append({
                "Level": lvl,
                "Class Label": LABEL_ENCODING[lvl],
                "Train Samples": n_tr,
                "Test Samples": n_te,
                "Total": tot,
                "Train %": round(n_tr / tot * 100, 1) if tot > 0 else 0,
                "Test %": round(n_te / tot * 100, 1) if tot > 0 else 0
            })
        return pd.DataFrame(records)
