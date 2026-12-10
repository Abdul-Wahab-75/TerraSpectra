"""
TerraSpectra Dashboard Explainability Viewer Component
Author: Abdul (Backend & Dashboard Specialist)
Day 11 Integration: Interactive Plotly charts for local single-specimen attribution
and global permutation importance.
"""

import pandas as pd
import plotly.graph_objects as go


def build_local_attribution_chart(df_attr: pd.DataFrame, target_label: str, base_prior: float, pred_prob: float, top_n: int = 10) -> go.Figure:
    """Renders horizontal diverging bar chart of top positive/negative tree-path feature attributions."""
    top_df = df_attr.head(top_n).iloc[::-1]
    colors = ["#D32F2F" if v >= 0 else "#1976D2" for v in top_df["contribution"]]

    fig = go.Figure(go.Bar(
        x=top_df["contribution"],
        y=top_df["feature"],
        orientation="h",
        marker_color=colors,
        text=[f"{v:+.3f}" for v in top_df["contribution"]],
        textposition="outside",
        hovertemplate="Feature: %{y}<br>Value: %{customdata:.3f}<br>Probability Impact: %{x:+.4f}<extra></extra>",
        customdata=top_df["feature_value"]
    ))
    fig.add_vline(x=0, line_color="black", line_width=1)
    fig.update_layout(
        title=f"Why Predicted {target_label}? (Prior: {base_prior:.2f} → Prob: {pred_prob:.2f})",
        xaxis_title="Additive Probability Contribution (ΔP)",
        yaxis_title="20-D Hybrid Feature",
        template="plotly_white",
        height=400,
        margin=dict(l=40, r=50, t=55, b=40)
    )
    return fig


def build_global_importance_chart(df_perm: pd.DataFrame, top_n: int = 12) -> go.Figure:
    """Renders global permutation importance chart with error bars."""
    top_df = df_perm.head(top_n).iloc[::-1]
    fig = go.Figure(go.Bar(
        x=top_df["perm_f1_mean"],
        y=top_df["feature"],
        orientation="h",
        error_x=dict(type="data", array=top_df["perm_f1_std"]),
        marker_color="#2E7D32",
        text=[f"{v:.3f}" for v in top_df["perm_f1_mean"]],
        textposition="outside"
    ))
    fig.update_layout(
        title="Global Permutation Importance (Held-out Test Macro F1 Drop)",
        xaxis_title="Mean Macro F1 Decrease When Shuffled",
        yaxis_title="Hybrid Feature",
        template="plotly_white",
        height=420,
        margin=dict(l=40, r=40, t=55, b=40)
    )
    return fig
