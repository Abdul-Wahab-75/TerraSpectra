"""
TerraSpectra Experiment Tracking & Model Governance Module
Author: Meet (Project Lead & Data Pipeline Lead)
Description: Lightweight experiment tracking logging parameters, features,
and multi-class performance metrics into structured JSON and CSV leaderboards.
"""

import os
import json
import time
import pandas as pd
from typing import Dict, Any, Optional

class ExperimentTracker:
    """Manages experiment logging, artifact tracking, and metric leaderboards."""
    
    def __init__(self, log_dir: str):
        self.log_dir = os.path.abspath(log_dir)
        os.makedirs(self.log_dir, exist_ok=True)
        self.json_log_path = os.path.join(self.log_dir, "experiment_history.json")
        self.csv_leaderboard_path = os.path.join(self.log_dir, "model_leaderboard.csv")
        
    def log_run(
        self,
        model_name: str,
        feature_space: str,
        hyperparameters: Dict[str, Any],
        metrics: Dict[str, float],
        artifacts: Optional[Dict[str, str]] = None
    ) -> str:
        """Logs a single experiment run."""
        run_id = f"run_{int(time.time())}_{model_name.lower().replace(' ', '_')}"
        
        entry = {
            "run_id": run_id,
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "model_name": model_name,
            "feature_space": feature_space,
            "hyperparameters": hyperparameters,
            "metrics": metrics,
            "artifacts": artifacts or {}
        }
        
        # Update JSON log
        history = []
        if os.path.exists(self.json_log_path):
            try:
                with open(self.json_log_path, "r") as f:
                    history = json.load(f)
            except Exception:
                history = []
        history.append(entry)
        with open(self.json_log_path, "w") as f:
            json.dump(history, f, indent=2)
            
        # Update CSV Leaderboard
        flat_records = []
        for r in history:
            rec = {
                "run_id": r["run_id"],
                "model_name": r["model_name"],
                "feature_space": r["feature_space"],
                "accuracy": r["metrics"].get("accuracy", 0.0),
                "macro_f1": r["metrics"].get("macro_f1", 0.0),
                "weighted_f1": r["metrics"].get("weighted_f1", 0.0),
                "balanced_accuracy": r["metrics"].get("balanced_accuracy", 0.0),
                "timestamp": r["timestamp"]
            }
            flat_records.append(rec)
            
        leaderboard_df = pd.DataFrame(flat_records).sort_values(by="macro_f1", ascending=False)
        leaderboard_df.to_csv(self.csv_leaderboard_path, index=False)
        
        return run_id
        
    def get_leaderboard(self) -> pd.DataFrame:
        """Returns the current model performance leaderboard."""
        if os.path.exists(self.csv_leaderboard_path):
            return pd.read_csv(self.csv_leaderboard_path)
        return pd.DataFrame()
