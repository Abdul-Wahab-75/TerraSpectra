"""
TerraSpectra Logistic Regression Baseline Model
Author: Shravani (Machine Learning Specialist)
Description: Multinomial Logistic Regression baseline with balanced class weights.
"""

import os
import joblib
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.base import BaseEstimator, ClassifierMixin

class BaselineLogisticRegression(BaseEstimator, ClassifierMixin):
    """Multinomial Logistic Regression with L2 regularization and balanced weights."""
    
    def __init__(self, C: float = 1.0, max_iter: int = 1000, random_state: int = 42):
        self.C = C
        self.max_iter = max_iter
        self.random_state = random_state
        self.model = Pipeline([
            ("scaler", StandardScaler()),
            ("lr", LogisticRegression(
                C=self.C,
                max_iter=self.max_iter,
                class_weight="balanced",
                random_state=self.random_state
            ))
        ])
        
    def fit(self, X: np.ndarray, y: np.ndarray):
        self.model.fit(X, y)
        self.classes_ = self.model.named_steps["lr"].classes_
        return self
        
    def predict(self, X: np.ndarray) -> np.ndarray:
        return self.model.predict(X)
        
    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        return self.model.predict_proba(X)

    def save(self, filepath: str):
        os.makedirs(os.path.dirname(os.path.abspath(filepath)), exist_ok=True)
        joblib.dump(self, filepath)

    @classmethod
    def load(cls, filepath: str) -> "BaselineLogisticRegression":
        return joblib.load(filepath)
