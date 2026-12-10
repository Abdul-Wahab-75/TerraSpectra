"""
TerraSpectra Support Vector Machine Classifier
Author: Shravani (Machine Learning Specialist)
Description: Support Vector Machine with Radial Basis Function (RBF) kernel
and calibrated class probability outputs.
"""

import os
import joblib
import numpy as np
from sklearn.svm import SVC
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.base import BaseEstimator, ClassifierMixin

class BaselineSVM(BaseEstimator, ClassifierMixin):
    """SVM Classifier with RBF kernel and balanced class loss weighting."""
    
    def __init__(self, C: float = 2.0, gamma: str = "scale", random_state: int = 42):
        self.C = C
        self.gamma = gamma
        self.random_state = random_state
        self.model = Pipeline([
            ("scaler", StandardScaler()),
            ("svm", SVC(
                C=self.C,
                gamma=self.gamma,
                kernel="rbf",
                probability=True,
                class_weight="balanced",
                random_state=self.random_state
            ))
        ])
        
    def fit(self, X: np.ndarray, y: np.ndarray):
        self.model.fit(X, y)
        self.classes_ = self.model.named_steps["svm"].classes_
        return self
        
    def predict(self, X: np.ndarray) -> np.ndarray:
        return self.model.predict(X)
        
    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        return self.model.predict_proba(X)

    def save(self, filepath: str):
        os.makedirs(os.path.dirname(os.path.abspath(filepath)), exist_ok=True)
        joblib.dump(self, filepath)

    @classmethod
    def load(cls, filepath: str) -> "BaselineSVM":
        return joblib.load(filepath)
