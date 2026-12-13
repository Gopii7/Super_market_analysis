"""Reusable Plotly chart builders with enterprise dark-navy BI styling and INR formatting."""

from typing import List, Optional

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

ACCENT_PALETTE: List[str] = [
    "#00D4FF",  # Cyan
    "#F5B041",  # Gold
    "#10B981",  # Emerald
    "#8B5CF6",  # Violet
    "#F43F5E",  # Coral
    "#38BDF8",  # Sky
    "#FBBF24",  # Amber
]

BG_CARD = "rgba(17, 24, 39, 0.0)"
TEXT_PRIMARY = "#E2E8F0"
TEXT_MUTED = "#94A3B8"
GRID_COLOR = "rgba(148, 163, 184, 0.12)"


def _apply_theme(fig: go.Figure, title: str = "", height: int = 380) -> go.Figure:
    """Apply consistent GOPI dark-navy BI styling, spacing, and clean tooltips."""
    fig.update_layout(
        title={
            "text": title,
            "x": 0.01,
            "xanchor": "left",
            "font": {"size": 15, "color": "#F8FAFC", "family": "Inter, Segoe UI, sans-serif"},
        }
        if title
        else None,
        height=height,
        margin=dict(l=20, r=24, t=54 if title else 24, b=24),
        paper_bgcolor=BG_CARD,
        plot_bgcolor=BG_CARD,
        font=dict(color=TEXT_PRIMARY, family="Inter, Segoe UI, sans-serif", size=12),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.01,
            xanchor="right",
            x=1.0,
            bgcolor="rgba(15, 23, 42, 0.55)",
            bordercolor="rgba(148, 163, 184, 0.18)",
            borderwidth=1,
            font=dict(color=TEXT_PRIMARY, size=11),
        ),
        hoverlabel=dict(
            bgcolor="#0F172A",
            bordercolor="#00D4FF",
            font=dict(color="#F8FAFC", size=12),
        ),
    )
    fig.update_xaxes(
        showgrid=False,
        zeroline=False,
        automargin=True,
        tickfont=dict(color=TEXT_MUTED, size=11),
        title_font=dict(color=TEXT_MUTED, size=12),
    )
    fig.update_yaxes(
        gridcolor=GRID_COLOR,
        zeroline=False,
        automargin=True,
        tickfont=dict(color=TEXT_MUTED, size=11),
        title_font=dict(color=TEXT_MUTED, size=12),
    )
    return fig


def empty_chart(message: str = "No data matches the current filters.", height: int = 360) -> go.Figure:
    """Return a clean empty-state Plotly figure."""
    fig = go.Figure()
    fig.add_annotation(
        text=message,
        xref="paper",
        yref="paper",
        x=0.5,
        y=0.5,
        showarrow=False,
        font=dict(size=14, color=TEXT_MUTED),
    )
    return _apply_theme(fig, height=height)


def bar_chart(
    df: pd.DataFrame,
    x: str,
    y: str,
    title: str = "",
    color: Optional[str] = None,
    horizontal: bool = False,
    text_format: str = ",.0f",
    is_currency: bool = False,
    height: int = 380,
) -> go.Figure:
    """Create a styled vertical or horizontal bar chart with optional INR prefix."""
    if df.empty:
        return empty_chart(height=height)

    orientation = "h" if horizontal else "v"
    fig = px.bar(
        df,
        x=y if horizontal else x,
        y=x if horizontal else y,
        color=color,
        orientation=orientation,
        color_discrete_sequence=ACCENT_PALETTE,
        text=y,
    )
    prefix = "₹" if is_currency else ""
    fig.update_traces(
        texttemplate=f"{prefix}%{{text:{text_format}}}",
        textposition="outside",
        marker_line_width=0,
        cliponaxis=False,
    )
    if not color:
        fig.update_traces(marker_color=ACCENT_PALETTE[0])
    axis_label = f"{y.replace('_', ' ').title()} (₹)" if is_currency else y.replace("_", " ").title()
    if horizontal:
        fig.update_yaxes(autorange="reversed", title="")
        fig.update_xaxes(title=axis_label, tickprefix=prefix)
    else:
        fig.update_xaxes(title="")
        fig.update_yaxes(title=axis_label, tickprefix=prefix)
    return _apply_theme(fig, title=title, height=height)


def grouped_bar_chart(
    df: pd.DataFrame,
    x: str,
    y: str,
    color: str,
    title: str = "",
    barmode: str = "group",
    is_currency: bool = False,
    height: int = 390,
) -> go.Figure:
    """Create a grouped or stacked bar chart."""
    if df.empty:
        return empty_chart(height=height)

    fig = px.bar(
        df,
        x=x,
        y=y,
        color=color,
        barmode=barmode,
        color_discrete_sequence=ACCENT_PALETTE,
    )
    prefix = "₹" if is_currency else ""
    axis_label = f"{y.replace('_', ' ').title()} (₹)" if is_currency else y.replace("_", " ").title()
    fig.update_xaxes(title="")
    fig.update_yaxes(title=axis_label, tickprefix=prefix)
    return _apply_theme(fig, title=title, height=height)


def line_area_chart(
    df: pd.DataFrame,
    x: str,
    y: str,
    title: str = "",
    rolling_col: Optional[str] = None,
    area: bool = True,
    is_currency: bool = False,
    height: int = 380,
) -> go.Figure:
    """Create a styled line or area trend chart with optional rolling average overlay."""
    if df.empty:
        return empty_chart(height=height)

    prefix = "₹" if is_currency else ""
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=df[x],
            y=df[y],
            mode="lines+markers",
            name=y.replace("_", " ").title(),
            line=dict(color=ACCENT_PALETTE[0], width=2.2),
            marker=dict(size=4, color=ACCENT_PALETTE[0]),
            fill="tozeroy" if area else None,
            fillcolor="rgba(0, 212, 255, 0.12)" if area else None,
            hovertemplate=f"%{{x}}<br>Value: {prefix}%{{y:,.2f}}<extra></extra>",
        )
    )
    if rolling_col and rolling_col in df.columns:
        fig.add_trace(
            go.Scatter(
                x=df[x],
                y=df[rolling_col],
                mode="lines",
                name="7-Day Avg",
                line=dict(color=ACCENT_PALETTE[1], width=2.2, dash="dash"),
                hovertemplate=f"%{{x}}<br>7-Day Avg: {prefix}%{{y:,.2f}}<extra></extra>",
            )
        )
    axis_label = f"{y.replace('_', ' ').title()} (₹)" if is_currency else y.replace("_", " ").title()
    fig.update_xaxes(title="")
    fig.update_yaxes(title=axis_label, tickprefix=prefix)
    return _apply_theme(fig, title=title, height=height)


def donut_chart(
    df: pd.DataFrame,
    names: str,
    values: str,
    title: str = "",
    is_currency: bool = False,
    height: int = 380,
) -> go.Figure:
    """Create a styled donut chart with percentage and value tooltips."""
    if df.empty:
        return empty_chart(height=height)

    prefix = "₹" if is_currency else ""
    fig = px.pie(
        df,
        names=names,
        values=values,
        hole=0.58,
        color_discrete_sequence=ACCENT_PALETTE,
    )
    fig.update_traces(
        textposition="inside",
        textinfo="percent+label",
        insidetextorientation="radial",
        marker=dict(line=dict(color="#0B1426", width=2)),
        hovertemplate=f"<b>%{{label}}</b><br>Value: {prefix}%{{value:,.2f}}<br>Share: %{{percent}}<extra></extra>",
    )
    return _apply_theme(fig, title=title, height=height)


def scatter_chart(
    df: pd.DataFrame,
    x: str,
    y: str,
    color: Optional[str] = None,
    size: Optional[str] = None,
    title: str = "",
    is_y_currency: bool = False,
    height: int = 380,
) -> go.Figure:
    """Create a styled scatter plot for correlation or segmentation analysis."""
    if df.empty:
        return empty_chart(height=height)

    fig = px.scatter(
        df,
        x=x,
        y=y,
        color=color,
        size=size,
        color_discrete_sequence=ACCENT_PALETTE,
        opacity=0.85,
    )
    if is_y_currency:
        fig.update_yaxes(tickprefix="₹", title=f"{y.replace('_', ' ').title()} (₹)")
    return _apply_theme(fig, title=title, height=height)


def heatmap_chart(
    pivot_df: pd.DataFrame,
    title: str = "",
    color_scale: str = "Teal",
    height: int = 420,
) -> go.Figure:
    """Create a styled heatmap from a pivoted DataFrame."""
    if pivot_df.empty:
        return empty_chart(height=height)

    fig = px.imshow(
        pivot_df,
        text_auto=",.0f",
        aspect="auto",
        color_continuous_scale=color_scale,
    )
    return _apply_theme(fig, title=title, height=height)


def forecast_chart(
    historical_df: pd.DataFrame,
    test_eval_df: pd.DataFrame,
    forecast_df: pd.DataFrame,
    title: str = "Historical Revenue vs Test Validation & Forward Forecast (₹)",
    height: int = 420,
) -> go.Figure:
    """Plot historical revenue, test-set predictions, and future forecast with 95% CI in INR."""
    fig = go.Figure()

    hist_view = historical_df.tail(120)
    fig.add_trace(
        go.Scatter(
            x=hist_view["date"],
            y=hist_view["revenue"],
            mode="lines",
            name="Historical Actuals",
            line=dict(color="#00D4FF", width=2.0),
            hovertemplate="%{x|%d-%m-%Y}<br>Actual: ₹%{y:,.2f}<extra></extra>",
        )
    )

    fig.add_trace(
        go.Scatter(
            x=test_eval_df["date"],
            y=test_eval_df["predicted_ols"],
            mode="lines",
            name="Test Prediction (OLS)",
            line=dict(color="#10B981", width=2.2, dash="dot"),
            hovertemplate="%{x|%d-%m-%Y}<br>Test Pred: ₹%{y:,.2f}<extra></extra>",
        )
    )

    fig.add_trace(
        go.Scatter(
            x=pd.concat([forecast_df["date"], forecast_df["date"].iloc[::-1]]),
            y=pd.concat([forecast_df["upper_ci"], forecast_df["lower_ci"].iloc[::-1]]),
            fill="toself",
            fillcolor="rgba(245, 176, 65, 0.16)",
            line=dict(color="rgba(255,255,255,0)"),
            hoverinfo="skip",
            showlegend=True,
            name="95% Forecast Interval",
        )
    )

    fig.add_trace(
        go.Scatter(
            x=forecast_df["date"],
            y=forecast_df["forecast_revenue"],
            mode="lines+markers",
            name="Predicted Future Sales",
            line=dict(color="#F5B041", width=2.6),
            marker=dict(size=4, color="#F5B041"),
            hovertemplate="%{x|%d-%m-%Y}<br>Forecast: ₹%{y:,.2f}<extra></extra>",
        )
    )

    fig.update_xaxes(title="Date")
    fig.update_yaxes(title="Daily Revenue (₹)", tickprefix="₹")
    return _apply_theme(fig, title=title, height=height)
