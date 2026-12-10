"""
TerraSpectra Diagnostic Report Exporter & Prediction History Manager
Author: Abdul (Backend & Dashboard Specialist)
Day 13 Integration: Logs single-specimen diagnoses to session/CSV history and
exports structured Markdown / CSV diagnostic reports for agronomic review.
"""

import os
import time
import pandas as pd
from typing import Dict, Any, List


def append_prediction_history(
    history_csv_path: str,
    specimen_id: str,
    prediction_result: Dict[str, Any],
    indices: Dict[str, float],
    ground_truth: str = "Unknown"
) -> pd.DataFrame:
    """Appends a diagnostic prediction record to persistent CSV prediction history."""
    os.makedirs(os.path.dirname(os.path.abspath(history_csv_path)), exist_ok=True)
    record = {
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "specimen_id": specimen_id,
        "predicted_level": int(prediction_result["predicted_level"]),
        "severity_label": prediction_result["severity_label"],
        "confidence_pct": round(float(prediction_result["confidence"]) * 100.0, 2),
        "ground_truth": ground_truth,
        "NDVI": round(float(indices.get("NDVI", 0.0)), 4),
        "PRI": round(float(indices.get("PRI", 0.0)), 4),
        "CI_green": round(float(indices.get("CI_green", 0.0)), 4),
        "WBI": round(float(indices.get("WBI", 0.0)), 4),
    }
    if os.path.exists(history_csv_path):
        df = pd.read_csv(history_csv_path)
        df = pd.concat([df, pd.DataFrame([record])], ignore_index=True)
    else:
        df = pd.DataFrame([record])
    df.to_csv(history_csv_path, index=False)
    return df


def format_diagnostic_markdown_report(
    specimen_id: str,
    prediction_result: Dict[str, Any],
    indices: Dict[str, float],
    top_attributions: List[Dict[str, Any]] = None,
    ground_truth: str = None
) -> str:
    """Formats a downloadable clinical hyperspectral diagnosis report in Markdown."""
    lines = [
        f"# TerraSpectra Diagnostic Report — `{specimen_id}`",
        f"**Generated:** {time.strftime('%Y-%m-%d %H:%M:%S')}  ",
        f"**Predicted Condition:** Level {prediction_result['predicted_level']} — {prediction_result['severity_label']}  ",
        f"**Confidence:** {prediction_result['confidence'] * 100:.1f}%  ",
    ]
    if ground_truth:
        lines.append(f"**Ground Truth Label:** {ground_truth}  ")

    lines.extend([
        "",
        "## Class Probability Breakdown",
        "| Severity Stage | Calibrated Probability |",
        "|---|---|",
    ])
    for stage, prob in prediction_result["class_probabilities"].items():
        lines.append(f"| {stage} | {prob * 100:.1f}% |")

    lines.extend([
        "",
        "## Physiological Optical Indices",
        "| Index | Value |",
        "|---|---|",
    ])
    for k, v in indices.items():
        lines.append(f"| {k} | {v:.4f} |")

    if top_attributions:
        lines.extend([
            "",
            "## Top Tree-Path Feature Attributions",
            "| Feature | Value | Probability Contribution (ΔP) |",
            "|---|---|---|",
        ])
        for row in top_attributions:
            lines.append(f"| `{row['feature']}` | {row['feature_value']:.4f} | {row['contribution']:+.4f} |")

    lines.extend([
        "",
        "---",
        "*Scientific Notice: Represents instantaneous foliar disease severity classification, not temporal future forecasting.*",
    ])
    return "\n".join(lines)
