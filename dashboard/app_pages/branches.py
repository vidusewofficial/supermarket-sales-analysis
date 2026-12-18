"""Branches page – compare the three stores."""

import streamlit as st

import charts
import components as ui
from src import analysis

ctx = st.session_state["ctx"]
df, cities = ctx["filtered"], ctx["cities"]

branches = analysis.revenue_by(df, "branch", sort=False)
branches.insert(1, "city", branches["branch"].map(cities))

with ui.card("branch_table", "Branch comparison", "storefront"):
    st.dataframe(
        branches, hide_index=True,
        column_config={
            "branch": "Branch", "city": "City",
            "revenue": st.column_config.NumberColumn("Revenue", format="dollar"),
            "transactions": "Transactions", "items_sold": "Items sold",
            "avg_rating": st.column_config.NumberColumn("Avg. rating", format="%.2f"),
            "avg_transaction_value": st.column_config.NumberColumn("Avg. transaction",
                                                                   format="dollar"),
            "revenue_share_pct": st.column_config.ProgressColumn(
                "Share of revenue", format="%.1f%%", min_value=0, max_value=100),
        },
        alt="Revenue, transactions, items, rating and share for each branch",
    )

left, right = st.columns(2)
with left:
    with ui.card("branch_rev", "Revenue by branch", "payments"):
        st.plotly_chart(charts.vertical_bars(branches, "branch", "revenue", charts.BRANCH_COLORS,
                                             label_prefix="Branch "),
                        config=charts.PLOTLY_CONFIG, key="branches_revenue",
                        alt="Revenue for each branch")
with right:
    with ui.card("branch_atv", "Average transaction value", "receipt_long"):
        st.plotly_chart(charts.vertical_bars(branches, "branch", "avg_transaction_value",
                                             charts.BRANCH_COLORS, label_prefix="Branch "),
                        config=charts.PLOTLY_CONFIG, key="branches_atv",
                        alt="Average transaction value for each branch")

freq, freq_label = analysis.auto_frequency(ctx["start"], ctx["end"])
with ui.card("branch_trend", f"Revenue per {freq_label.lower()} by branch", "trending_up"):
    trend = analysis.sales_trend_by(df, "branch", freq)
    st.plotly_chart(charts.multi_line(trend, "period", "revenue", "branch", charts.BRANCH_COLORS),
                    config=charts.PLOTLY_CONFIG, key="branches_trend",
                    alt=f"Revenue per {freq_label.lower()} for each branch")

left, right = st.columns([1.3, 1])
with left:
    with ui.card("branch_payment", "Payment methods by branch", "credit_card"):
        pivot = analysis.cross_tab(df, "branch", "payment", value="invoice_id",
                                   aggfunc="count").fillna(0)
        pivot.index = [f"Branch {b}" for b in pivot.index]
        fig = charts.grouped_bars(pivot, charts.PAYMENT_COLORS, height=300)
        fig.update_xaxes(tickprefix="", tickformat=",d")
        fig.update_traces(hovertemplate="<b>%{y}</b><br>%{fullData.name}: %{x} transactions"
                                        "<extra></extra>")
        st.plotly_chart(fig, config=charts.PLOTLY_CONFIG, key="branches_payment",
                        alt="Number of transactions by payment method for each branch")
with right:
    with ui.card("branch_rating", "Average customer rating", "star"):
        rated = branches.assign(label="Branch " + branches["branch"])
        colors = {f"Branch {b}": c for b, c in charts.BRANCH_COLORS.items()}
        st.plotly_chart(charts.dot_plot(rated, "label", "avg_rating", colors, height=300),
                        config=charts.PLOTLY_CONFIG, key="branches_rating",
                        alt="Average customer rating for each branch")
