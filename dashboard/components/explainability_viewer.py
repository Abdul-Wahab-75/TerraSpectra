"""
TerraSpectra Dashboard Explainability Viewer Component
Renders clean, plain-English bar charts showing what clues pushed a plant diagnosis
and which clues matter most overall.
"""

import pandas as pd
import plotly.graph_objects as go
from dashboard.components.ui_theme import friendly_feature_label


def build_local_attribution_chart(df_attr: pd.DataFrame, target_label: str, base_prior: float, pred_prob: float, top_n: int = 8) -> go.Figure:
    """Renders horizontal bar chart of top clues pushing or pulling the prediction."""
    top_df = df_attr.head(top_n).iloc[::-1].copy()
    labels = [friendly_feature_label(f) for f in top_df["feature"]]
    colors = ["#2E7D32" if v >= 0 else "#C62828" for v in top_df["contribution"]]

    fig = go.Figure(go.Bar(
        x=top_df["contribution"] * 100,
        y=labels,
        orientation="h",
        marker_color=colors,
        text=[f"{v*100:+.1f}%" for v in top_df["contribution"]],
        textposition="outside",
        hovertemplate="Clue: %{y}<br>Score Change: %{x:+.1f}%<extra></extra>",
    ))
    fig.add_vline(x=0, line_color="#9CA3AF", line_width=1)
    fig.update_layout(
        title=f"Why the Model Chose '{target_label}' (Confidence: {pred_prob*100:.0f}%)",
        xaxis_title="Impact on Confidence (%) — Green = Supports, Red = Against",
        yaxis_title="",
        height=370,
        margin=dict(l=20, r=45, t=50, b=40),
    )
    return fig


def build_global_importance_chart(df_perm: pd.DataFrame, top_n: int = 10) -> go.Figure:
    """Renders clean horizontal bar chart of the most important leaf clues overall."""
    top_df = df_perm.head(top_n).iloc[::-1].copy()
    labels = [friendly_feature_label(f) for f in top_df["feature"]]
    fig = go.Figure(go.Bar(
        x=top_df["perm_f1_mean"] * 100,
        y=labels,
        orientation="h",
        marker_color="#4CAF50",
        text=[f"{v*100:.1f}%" for v in top_df["perm_f1_mean"]],
        textposition="outside",
    ))
    fig.update_layout(
        title="Most Useful Clues Across All Plant Checks",
        xaxis_title="Accuracy Drop If Clue Is Removed (%)",
        yaxis_title="",
        height=390,
        margin=dict(l=20, r=45, t=50, b=40),
    )
    return fig
