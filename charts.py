import numpy as np
import plotly.graph_objects as go
from models import SimulationResult, PRODUCTS, COMPONENTS, BOM_MATRIX

MONTH_LABELS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

COLOR = "#636EFA"


def compute_percentiles(
    data_1d: np.ndarray,  # (n_iter, 12)
    ci_width: float,
    cumulative: bool,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    if cumulative:
        data_1d = np.cumsum(data_1d, axis=1)
    lower_pct = (1 - ci_width) / 2 * 100
    upper_pct = (1 + ci_width) / 2 * 100
    median = np.percentile(data_1d, 50, axis=0)
    lower = np.percentile(data_1d, lower_pct, axis=0)
    upper = np.percentile(data_1d, upper_pct, axis=0)
    return median, lower, upper


def get_series(result: SimulationResult, category: str, item: str) -> np.ndarray:
    """Extract a single (n_iter, 12) series from the result."""
    if category == "Total Units":
        # Sum across all models
        return result.product_demand.sum(axis=2)  # (n_iter, 12)
    elif category == "Units by Model":
        idx = PRODUCTS.index(item)
        return result.product_demand[:, :, idx]
    else:  # Components
        idx = COMPONENTS.index(item)
        return result.component_demand[:, :, idx]


def make_fan_chart(
    result: SimulationResult,
    category: str,
    item: str,
    cumulative: bool,
    ci_width: float,
) -> go.Figure:
    data = get_series(result, category, item)
    median, lower, upper = compute_percentiles(data, ci_width, cumulative)

    r, g, b = int(COLOR[1:3], 16), int(COLOR[3:5], 16), int(COLOR[5:7], 16)
    fig = go.Figure()

    # Upper bound (visible line)
    fig.add_trace(go.Scatter(
        x=MONTH_LABELS, y=upper,
        mode='lines',
        line=dict(color=f'rgba({r},{g},{b},0.4)', width=1, dash='dash'),
        name=f'P{(1 + ci_width) / 2 * 100:.0f}',
    ))
    # Lower bound with fill to upper
    fig.add_trace(go.Scatter(
        x=MONTH_LABELS, y=lower,
        mode='lines',
        line=dict(color=f'rgba({r},{g},{b},0.4)', width=1, dash='dash'),
        fill='tonexty',
        fillcolor=f'rgba({r},{g},{b},0.15)',
        name=f'P{(1 - ci_width) / 2 * 100:.0f}',
    ))
    # Median line
    fig.add_trace(go.Scatter(
        x=MONTH_LABELS, y=median,
        mode='lines+markers',
        line=dict(color=COLOR, width=2.5),
        marker=dict(size=5),
        name='Median',
    ))

    cum_label = "Cumulative" if cumulative else "Per Month"
    title_item = item if category != "Total Units" else "Total Units"
    fig.update_layout(
        template='plotly_white',
        title=f"{title_item} — {cum_label} ({ci_width:.0%} CI)",
        xaxis_title="Month",
        yaxis_title="Units",
        yaxis_rangemode="tozero",
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        height=500,
    )
    return fig
