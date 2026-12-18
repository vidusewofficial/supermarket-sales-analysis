"""Plotly chart builders for the dashboard.

Each function takes already-aggregated data (from src/analysis.py) and
returns a styled go.Figure. No calculations of business results happen here.
"""

import numpy as np
import pandas as pd
import plotly.graph_objects as go

import config

# ----------------------------------------------------------------- Styling
TEXT = "#e6e9f5"
MUTED = "#9aa3c7"
GRID = "rgba(154, 163, 199, 0.14)"
SURFACE = "#121a3d"
MAIN = config.PALETTE_DARK[0]

BRANCH_COLORS = config.color_map(config.BRANCH_ORDER, config.PALETTE_DARK)
LINE_COLORS = config.color_map(config.PRODUCT_LINE_ORDER, config.PALETTE_DARK)
PAYMENT_COLORS = config.color_map(config.PAYMENT_ORDER, config.PALETTE_DARK)
CUSTOMER_COLORS = config.color_map(config.CUSTOMER_TYPE_ORDER, config.PALETTE_DARK)
GENDER_COLORS = config.color_map(config.GENDER_ORDER, config.PALETTE_DARK)

# Sequential scale for heatmaps: dark (low) -> bright blue (high).
SEQUENTIAL = [[0, "#16204a"], [0.35, "#1b64be"], [0.7, "#338ced"], [1, "#b6d5f8"]]

MONEY_HOVER = "$%{y:,.0f}"
PLOTLY_CONFIG = {"displaylogo": False,
                 "modeBarButtonsToRemove": ["lasso2d", "select2d", "autoScale2d"]}


def short_money(value: float) -> str:
    """$1,234 -> '$1.2K', $123 -> '$123'."""
    if abs(value) >= 1_000_000:
        return f"${value / 1_000_000:,.1f}M"
    if abs(value) >= 1_000:
        return f"${value / 1_000:,.1f}K"
    return f"${value:,.0f}"


def _style(fig: go.Figure, height: int = 320, legend: bool = False) -> go.Figure:
    """Apply the shared dark theme to a figure."""
    fig.update_layout(
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, Segoe UI, sans-serif", color=TEXT, size=12),
        margin=dict(l=8, r=8, t=8, b=8),
        showlegend=legend,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, font=dict(color=MUTED)),
        hoverlabel=dict(bgcolor=SURFACE, bordercolor="#2b3670", font=dict(color=TEXT)),
        bargap=0.35,
    )
    fig.update_xaxes(gridcolor=GRID, zeroline=False, linecolor=GRID, tickfont=dict(color=MUTED))
    fig.update_yaxes(gridcolor=GRID, zeroline=False, linecolor=GRID, tickfont=dict(color=MUTED))
    return fig


# ------------------------------------------------------------------ Trends
def revenue_trend_bars(trend: pd.DataFrame, freq_label: str, height: int = 320) -> go.Figure:
    """Revenue per period as bars; transactions are shown in the tooltip.

    (One measure per axis: revenue and transactions have different scales,
    so they are never plotted on two y-axes.)
    """
    fig = go.Figure(go.Bar(
        x=trend["period"], y=trend["revenue"], marker_color=MAIN,
        marker_cornerradius=4, customdata=trend["transactions"],
        hovertemplate=f"<b>{freq_label} of %{{x|%d %b %Y}}</b><br>"
                      "Revenue: $%{y:,.0f}<br>Transactions: %{customdata}<extra></extra>",
    ))
    fig.update_yaxes(tickprefix="$", tickformat="~s")
    return _style(fig, height)


def trend_line(trend: pd.DataFrame, metric: str, label: str,
               money: bool = True, height: int = 300) -> go.Figure:
    """A single-measure line chart over time."""
    value_format = "$%{y:,.0f}" if money else "%{y:,}"
    fig = go.Figure(go.Scatter(
        x=trend["period"], y=trend[metric], mode="lines+markers",
        line=dict(color=MAIN, width=2), marker=dict(size=6),
        fill="tozeroy", fillcolor="rgba(51, 140, 237, 0.12)",
        hovertemplate=f"<b>%{{x|%d %b %Y}}</b><br>{label}: {value_format}<extra></extra>",
    ))
    if money:
        fig.update_yaxes(tickprefix="$", tickformat="~s")
    fig.update_yaxes(rangemode="tozero")
    return _style(fig, height)


def multi_line(df: pd.DataFrame, x: str, y: str, series: str, colors: dict,
               height: int = 320) -> go.Figure:
    """One line per series (e.g. one per branch) with a fixed colour each."""
    fig = go.Figure()
    for name, group in df.groupby(series, observed=True):
        fig.add_trace(go.Scatter(
            x=group[x], y=group[y], name=f"{series.replace('_', ' ').title()} {name}"
            if series == "branch" else str(name),
            mode="lines+markers", line=dict(color=colors.get(name, MAIN), width=2),
            marker=dict(size=6),
            hovertemplate=f"<b>{name}</b><br>%{{x|%d %b %Y}}<br>$%{{y:,.0f}}<extra></extra>",
        ))
    fig.update_yaxes(tickprefix="$", tickformat="~s", rangemode="tozero")
    return _style(fig, height, legend=True)


# -------------------------------------------------------------- Categories
def donut(df: pd.DataFrame, names: str, values: str, colors: dict,
          center_title: str, center_value: str, height: int = 300,
          legend_below: bool = False) -> go.Figure:
    """Donut chart; the legend shows each slice's share so colour is never the only cue."""
    shares = df[values] / df[values].sum() * 100
    labels = [f"{n}  <b>{s:.1f}%</b>" for n, s in zip(df[names], shares)]
    fig = go.Figure(go.Pie(
        labels=labels, values=df[values], hole=0.64, sort=False,
        marker=dict(colors=[colors.get(n, MAIN) for n in df[names]],
                    line=dict(color=SURFACE, width=2)),
        textinfo="none", customdata=df[names],
        hovertemplate="<b>%{customdata}</b><br>%{value:$,.0f} (%{percent})<extra></extra>",
    ))
    fig.add_annotation(text=f"<b style='font-size:20px'>{center_value}</b><br>"
                            f"<span style='color:{MUTED}'>{center_title}</span>",
                       showarrow=False, font=dict(color=TEXT, size=12))
    fig = _style(fig, height, legend=True)
    if legend_below:  # for narrow cards: legend under the donut, donut gets full width
        fig.update_layout(legend=dict(orientation="h", yanchor="top", y=-0.05, x=0.5,
                                      xanchor="center", font=dict(color=TEXT)))
    else:
        fig.update_layout(legend=dict(orientation="v", yanchor="middle", y=0.5,
                                      x=1.02, xanchor="left", font=dict(color=TEXT)))
    return fig


def vertical_bars(df: pd.DataFrame, category: str, value: str, colors: dict | None = None,
                  money: bool = True, height: int = 300, labels: bool = True,
                  label_prefix: str = "") -> go.Figure:
    """Vertical bars with optional value labels above each bar.

    label_prefix is added to the x-axis labels only (e.g. "Branch ").
    """
    bar_colors = [colors.get(c, MAIN) for c in df[category]] if colors else MAIN
    text = [short_money(v) if money else f"{v:,.0f}" for v in df[value]] if labels else None
    fig = go.Figure(go.Bar(
        x=label_prefix + df[category].astype(str), y=df[value], marker_color=bar_colors,
        marker_cornerradius=4, text=text, textposition="outside",
        textfont=dict(color=TEXT), cliponaxis=False,
        hovertemplate=("<b>%{x}</b><br>" + ("$%{y:,.0f}" if money else "%{y:,.0f}")
                       + "<extra></extra>"),
    ))
    if money:
        fig.update_yaxes(tickprefix="$", tickformat="~s")
    fig = _style(fig, height)
    if labels:  # leave room above the bars for the value labels
        fig.update_layout(margin=dict(t=28))
    return fig


def horizontal_bars(df: pd.DataFrame, category: str, value: str, colors: dict | None = None,
                    money: bool = True, height: int = 300, value_format: str | None = None
                    ) -> go.Figure:
    """Horizontal bars (largest at the top) with value labels."""
    df = df.sort_values(value)
    bar_colors = [colors.get(c, MAIN) for c in df[category]] if colors else MAIN
    if value_format:
        text = [value_format.format(v) for v in df[value]]
    else:
        text = [short_money(v) if money else f"{v:,.0f}" for v in df[value]]
    fig = go.Figure(go.Bar(
        y=df[category].astype(str), x=df[value], orientation="h", marker_color=bar_colors,
        marker_cornerradius=4, text=text, textposition="outside",
        textfont=dict(color=TEXT), cliponaxis=False,
        hovertemplate="<b>%{y}</b><br>" + ("$%{x:,.0f}" if money else "%{x:,.2f}")
                      + "<extra></extra>",
    ))
    if money:
        fig.update_xaxes(tickprefix="$", tickformat="~s")
    fig = _style(fig, height)
    fig.update_layout(margin=dict(r=60))
    return fig


def grouped_bars(pivot: pd.DataFrame, colors: dict, height: int = 340) -> go.Figure:
    """Horizontal grouped bars: rows of `pivot` on the y-axis, one bar per column."""
    fig = go.Figure()
    for column in pivot.columns:
        fig.add_trace(go.Bar(
            y=pivot.index.astype(str), x=pivot[column], name=str(column), orientation="h",
            marker_color=colors.get(column, MAIN), marker_cornerradius=3,
            hovertemplate=f"<b>%{{y}}</b><br>{column}: $%{{x:,.0f}}<extra></extra>",
        ))
    fig.update_layout(barmode="group", bargap=0.25, bargroupgap=0.08)
    fig.update_yaxes(autorange="reversed")
    fig.update_xaxes(tickprefix="$", tickformat="~s")
    return _style(fig, height, legend=True)


# ---------------------------------------------------------- Distributions
def heatmap(pivot: pd.DataFrame, money: bool = True, height: int = 340,
            show_values: bool = True) -> go.Figure:
    """Sequential heatmap: brighter = higher."""
    text = pivot.map(short_money if money else "{:,.0f}".format).values if show_values else None
    fig = go.Figure(go.Heatmap(
        z=pivot.values, x=[str(c) for c in pivot.columns], y=[str(i) for i in pivot.index],
        colorscale=SEQUENTIAL, text=text, texttemplate="%{text}" if show_values else None,
        textfont=dict(size=11), xgap=2, ygap=2,
        hovertemplate="<b>%{y}</b> · %{x}<br>" + ("$%{z:,.0f}" if money else "%{z:,.0f}")
                      + "<extra></extra>",
        colorbar=dict(tickfont=dict(color=MUTED), outlinewidth=0, thickness=10,
                      tickprefix="$" if money else "", tickformat="~s"),
    ))
    fig.update_yaxes(autorange="reversed", showgrid=False)
    fig.update_xaxes(showgrid=False)
    return _style(fig, height)


def histogram(values: pd.Series, xlabel: str, bins=20, money: bool = False,
              height: int = 300) -> go.Figure:
    """Distribution of a numeric column.

    bins: a number of bins or explicit bin edges. NumPy's binning is used
    because its last bin includes the maximum (e.g. ratings of exactly 10).
    """
    counts, edges = np.histogram(values.dropna(), bins=bins)
    centers = (edges[:-1] + edges[1:]) / 2
    prefix = "$" if money else ""
    if np.allclose(np.diff(edges), 1) and np.allclose(centers, centers.round()):
        ranges = [f"{c:.0f}" for c in centers]  # whole-number bins, e.g. quantity
    else:
        ranges = [f"{prefix}{lo:,.4g} – {prefix}{hi:,.4g}" for lo, hi in zip(edges[:-1], edges[1:])]
    fig = go.Figure(go.Bar(
        x=centers, y=counts, width=np.diff(edges) * 0.92,
        marker_color=MAIN, customdata=ranges,
        hovertemplate=f"{xlabel}: %{{customdata}}<br>Transactions: %{{y}}<extra></extra>",
    ))
    fig.update_xaxes(title=dict(text=xlabel, font=dict(color=MUTED)))
    fig.update_yaxes(title=dict(text="Transactions", font=dict(color=MUTED)))
    if money:
        fig.update_xaxes(tickprefix="$")
    return _style(fig, height)


def dot_plot(df: pd.DataFrame, category: str, value: str, colors: dict | None = None,
             label: str = "Average rating", height: int = 300) -> go.Figure:
    """Dot plot for values whose differences are small (axis need not start at 0)."""
    df = df.sort_values(value)
    dot_colors = [colors.get(c, MAIN) for c in df[category]] if colors else MAIN
    fig = go.Figure(go.Scatter(
        x=df[value], y=df[category].astype(str), mode="markers+text",
        marker=dict(size=14, color=dot_colors, line=dict(color=SURFACE, width=2)),
        text=[f"{v:.2f}" for v in df[value]], textposition="middle right",
        textfont=dict(color=TEXT),
        hovertemplate=f"<b>%{{y}}</b><br>{label}: %{{x:.2f}}<extra></extra>",
    ))
    spread = max(df[value].max() - df[value].min(), 0.2)
    fig.update_xaxes(range=[df[value].min() - spread * 0.4, df[value].max() + spread * 0.6],
                     title=dict(text=f"{label} (axis zoomed)", font=dict(color=MUTED)))
    return _style(fig, height)
