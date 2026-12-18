"""Customers page – customer type, gender, basket size and ratings."""

import numpy as np
import pandas as pd
import streamlit as st

import charts
import components as ui
import config
from src import analysis

ctx = st.session_state["ctx"]
df = ctx["filtered"]

customers = analysis.revenue_by(df, "customer_type", sort=False)
genders = analysis.revenue_by(df, "gender", sort=False)
total = analysis.calculate_kpis(df)["total_revenue"]

col_type, col_gender, col_table = st.columns([0.9, 0.9, 1.45])
with col_type:
    with ui.card("cust_type", "Revenue by customer type", "card_membership"):
        st.plotly_chart(charts.donut(customers, "customer_type", "revenue",
                                     charts.CUSTOMER_COLORS, "Revenue",
                                     charts.short_money(total), height=290, legend_below=True),
                        config=charts.PLOTLY_CONFIG, key="customers_type",
                        alt="Share of revenue from members and normal customers")
with col_gender:
    with ui.card("cust_gender", "Revenue by gender", "wc"):
        st.plotly_chart(charts.donut(genders, "gender", "revenue", charts.GENDER_COLORS,
                                     "Revenue", charts.short_money(total), height=290,
                                     legend_below=True),
                        config=charts.PLOTLY_CONFIG, key="customers_gender",
                        alt="Share of revenue from female and male customers")
with col_table:
    with ui.card("cust_table", "Spending per segment", "table_chart"):
        segments = pd.concat([customers.rename(columns={"customer_type": "segment"}),
                              genders.rename(columns={"gender": "segment"})],
                             ignore_index=True)
        st.dataframe(
            segments[["segment", "transactions", "avg_transaction_value", "avg_rating"]],
            hide_index=True,
            column_config={
                "segment": "Segment",
                "transactions": "Transactions",
                "avg_transaction_value": st.column_config.NumberColumn("Avg. transaction",
                                                                       format="dollar"),
                "avg_rating": st.column_config.NumberColumn("Avg. rating", format="%.2f"),
            },
            alt="Transactions, average transaction value and rating per customer segment",
        )

left, right = st.columns(2)
order = [p for p in config.PRODUCT_LINE_ORDER if p in set(df["product_line"])]
with left:
    with ui.card("gender_lines", "What men and women buy", "shopping_bag"):
        pivot = analysis.cross_tab(df, "product_line", "gender").reindex(order).fillna(0)
        st.plotly_chart(charts.grouped_bars(pivot, charts.GENDER_COLORS),
                        config=charts.PLOTLY_CONFIG, key="customers_gender_lines",
                        alt="Revenue by product line for female and male customers")
with right:
    with ui.card("type_lines", "What members and normal customers buy", "loyalty"):
        pivot = analysis.cross_tab(df, "product_line", "customer_type").reindex(order).fillna(0)
        st.plotly_chart(charts.grouped_bars(pivot, charts.CUSTOMER_COLORS),
                        config=charts.PLOTLY_CONFIG, key="customers_type_lines",
                        alt="Revenue by product line for members and normal customers")

col_qty, col_value, col_rating = st.columns(3)
with col_qty:
    with ui.card("basket", "Items per transaction", "shopping_basket"):
        st.plotly_chart(charts.histogram(df["quantity"], "Quantity", bins=np.arange(0.5, 11, 1),
                                         height=260),
                        config=charts.PLOTLY_CONFIG, key="customers_quantity",
                        alt="Distribution of the number of items per transaction")
with col_value:
    with ui.card("value", "Transaction value", "payments"):
        st.plotly_chart(charts.histogram(df["total"], "Transaction value", bins=20,
                                         money=True, height=260),
                        config=charts.PLOTLY_CONFIG, key="customers_value",
                        alt="Distribution of transaction values")
with col_rating:
    with ui.card("ratings", "Customer ratings", "star"):
        st.plotly_chart(charts.histogram(df["rating"], "Rating", bins=np.arange(4, 10.5, 0.5),
                                         height=260),
                        config=charts.PLOTLY_CONFIG, key="customers_rating",
                        alt="Distribution of customer satisfaction ratings")
