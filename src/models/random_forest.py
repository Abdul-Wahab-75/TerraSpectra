"""
TerraSpectra Random Forest Classifier
Author: Shravani (Machine Learning Specialist)
Description: Random Forest ensemble with balanced subsample weights for hyperspectral disease classification.
"""

import os
import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.base import BaseEstimator, ClassifierMixin

class BaselineRandomForest(BaseEstimator, ClassifierMixin):
    """Random Forest Classifier tuned for low-dimensional spectral features."""
    
    def __init__(self, n_estimators: int = 150, max_depth: int = 8, min_samples_split: int = 3, random_state: int = 42):
        self.n_estimators = n_estimators
        self.max_depth = max_depth
        self.min_samples_split = min_samples_split
        self.random_state = random_state
        self.model = RandomForestClassifier(
            n_estimators=self.n_estimators,
            max_depth=self.max_depth,
            min_samples_split=self.min_samples_split,
            class_weight="balanced_subsample",
            random_state=self.random_state,
            n_jobs=-1
        )
        
    def fit(self, X: np.ndarray, y: np.ndarray):
        self.model.fit(X, y)
        self.classes_ = self.model.classes_
        self.feature_importances_ = self.model.feature_importances_
        return self
        
    def predict(self, X: np.ndarray) -> np.ndarray:
        return self.model.predict(X)
        
    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        return self.model.predict_proba(X)

    def save(self, filepath: str):
        os.makedirs(os.path.dirname(os.path.abspath(filepath)), exist_ok=True)
        joblib.dump(self, filepath)

    @classmethod
    def load(cls, filepath: str) -> "BaselineRandomForest":
        return joblib.load(filepath)
