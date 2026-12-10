"""
TerraSpectra End-to-End Prediction Pipeline
Author: Meet (Project Lead & Data Pipeline Lead)
Description: Production inference pipeline connecting raw spectral vectors
to feature extraction and trained classification models.
"""

import os
import joblib
import numpy as np
from typing import Dict, Any, Union

from data.loader import SEVERITY_MAPPING
from features.pipeline import CompositeFeaturePipeline
from models.random_forest import BaselineRandomForest
from models.explainability import explain_single_sample, HYBRID_FEATURE_NAMES

class DiseasePredictionPipeline:
    """
    End-to-end inference pipeline for real-time disease diagnosis.
    Accepts raw 180-band spectrum, computes 20-D Hybrid features,
    and returns calibrated disease severity predictions.
    """
    
    def __init__(self, feature_pipeline: CompositeFeaturePipeline, model: Any):
        self.feature_pipeline = feature_pipeline
        self.model = model
        
    def predict_spectrum(self, spectrum: np.ndarray) -> Dict[str, Any]:
        """
        Runs full inference on a single 180-band spectrum.
        Returns:
            predicted_level: int (0 to 4)
            severity_label: str
            confidence: float (0.0 - 1.0)
            class_probabilities: Dict[str, float]
        """
        spe_arr = np.asarray(spectrum, dtype=np.float64).reshape(1, -1)
        if spe_arr.shape[1] != 180:
            raise ValueError(f"Expected 180 spectral bands, got {spe_arr.shape[1]}")
            
        # Extract 20-D hybrid features
        feat_dict = self.feature_pipeline.transform(spe_arr)
        X_hybrid = feat_dict["hybrid"]
        
        pred_level = int(self.model.predict(X_hybrid)[0])
        probs = self.model.predict_proba(X_hybrid)[0]
        confidence = float(np.max(probs))
        
        prob_dict = {}
        classes = getattr(self.model, "classes_", np.arange(len(probs)))
        for idx, lvl in enumerate(classes):
            prob_dict[f"Level {int(lvl)}: {SEVERITY_MAPPING[int(lvl)]}"] = round(float(probs[idx]), 4)
            
        return {
            "predicted_level": pred_level,
            "severity_label": SEVERITY_MAPPING[pred_level],
            "confidence": round(confidence, 4),
            "class_probabilities": prob_dict,
            "hybrid_features": X_hybrid.flatten().tolist()
        }

    def explain_spectrum(self, spectrum: np.ndarray, top_k: int = 8) -> Dict[str, Any]:
        """
        Runs prediction plus exact local Tree-Path feature attribution on a 180-band spectrum.
        """
        pred = self.predict_spectrum(spectrum)
        x_hybrid = np.asarray(pred["hybrid_features"], dtype=np.float64)
        exp = explain_single_sample(
            self.model,
            x_hybrid,
            target_class=pred["predicted_level"],
            feature_names=HYBRID_FEATURE_NAMES
        )
        pred["base_prior"] = round(exp["base_prior"], 4)
        pred["attribution_sum_check"] = round(exp["attribution_sum_check"], 4)
        pred["top_attributions"] = exp["attributions"].head(top_k).to_dict(orient="records")
        pred["all_attributions"] = exp["attributions"]
        return pred

    def save(self, filepath: str):
        os.makedirs(os.path.dirname(os.path.abspath(filepath)), exist_ok=True)
        joblib.dump(self, filepath)

    @classmethod
    def load(cls, filepath: str) -> "DiseasePredictionPipeline":
        return joblib.load(filepath)
