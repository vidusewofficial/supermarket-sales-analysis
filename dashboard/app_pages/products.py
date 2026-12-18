"""Products page – performance of each product line."""

import streamlit as st

import charts
import components as ui
from src import analysis

ctx = st.session_state["ctx"]
df = ctx["filtered"]
lines = analysis.revenue_by(df, "product_line")

left, right = st.columns(2)
with left:
    with ui.card("line_revenue", "Revenue by product line", "payments"):
        st.plotly_chart(charts.horizontal_bars(lines, "product_line", "revenue",
                                               charts.LINE_COLORS),
                        config=charts.PLOTLY_CONFIG, key="products_revenue",
                        alt="Revenue for each product line")
with right:
    with ui.card("line_items", "Items sold by product line", "inventory_2"):
        st.plotly_chart(charts.horizontal_bars(lines, "product_line", "items_sold",
                                               charts.LINE_COLORS, money=False),
                        config=charts.PLOTLY_CONFIG, key="products_items",
                        alt="Number of items sold for each product line")

left, right = st.columns([1.35, 1])
with left:
    with ui.card("line_branch", "Revenue: product line × branch", "grid_on"):
        pivot = analysis.cross_tab(df, "product_line", "branch").fillna(0)
        pivot.columns = [f"Branch {b}" for b in pivot.columns]
        st.plotly_chart(charts.heatmap(pivot, height=320), config=charts.PLOTLY_CONFIG,
                        key="products_heatmap",
                        alt="Heatmap of revenue by product line and branch")
with right:
    with ui.card("line_rating", "Average customer rating", "star"):
        st.plotly_chart(charts.dot_plot(lines, "product_line", "avg_rating", charts.LINE_COLORS,
                                        height=320),
                        config=charts.PLOTLY_CONFIG, key="products_rating",
                        alt="Average customer rating for each product line")

with ui.card("line_table", "Product line summary", "table_chart"):
    st.dataframe(
        lines,  # already sorted by revenue, highest first
        hide_index=True,
        column_config={
            "product_line": "Product line",
            "revenue": st.column_config.NumberColumn("Revenue", format="dollar"),
            "transactions": st.column_config.NumberColumn("Transactions"),
            "items_sold": st.column_config.NumberColumn("Items sold"),
            "avg_rating": st.column_config.NumberColumn("Avg. rating", format="%.2f"),
            "avg_transaction_value": st.column_config.NumberColumn("Avg. transaction",
                                                                   format="dollar"),
            "revenue_share_pct": st.column_config.ProgressColumn(
                "Share of revenue", format="%.1f%%", min_value=0, max_value=100),
        },
        alt="Table of revenue, transactions, items, rating and share per product line",
    )
