"""Dashboard (overview) page – KPIs, main charts and key insights."""

from html import escape

import streamlit as st

import charts
import components as ui
from src import analysis

ctx = st.session_state["ctx"]
df, previous = ctx["filtered"], ctx["previous"]

# ------------------------------------------------------------------ KPIs
kpis = analysis.calculate_kpis(df)
if previous.empty:
    changes = dict.fromkeys(kpis)  # no earlier data -> no comparison
else:
    changes = analysis.kpi_changes(kpis, analysis.calculate_kpis(previous))

freq, freq_label = analysis.auto_frequency(ctx["start"], ctx["end"])
trend = analysis.sales_trend(df, freq)

ui.kpi_cards([
    {"label": "Total revenue", "value": ui.fmt_money(kpis["total_revenue"]), "icon": "dollar",
     "color": "purple", "delta": changes["total_revenue"], "spark": trend["revenue"]},
    {"label": "Total transactions", "value": f"{kpis['transactions']:,}", "icon": "cart",
     "color": "blue", "delta": changes["transactions"], "spark": trend["transactions"]},
    {"label": "Total items sold", "value": f"{kpis['items_sold']:,}", "icon": "box",
     "color": "green", "delta": changes["items_sold"], "spark": trend["items_sold"]},
    {"label": "Avg. transaction value", "value": ui.fmt_money(kpis["avg_transaction_value"], 2),
     "icon": "star", "color": "orange", "delta": changes["avg_transaction_value"],
     "spark": trend["avg_transaction_value"]},
])
st.space("small")

# ------------------------------------------------------ Row 1: trend + mix
left, right = st.columns([1.55, 1])
with left:
    with ui.card("trend", "Sales trend over time", "bar_chart"):
        st.caption(f"Revenue per {freq_label.lower()} · hover a bar to see its transaction count")
        st.plotly_chart(charts.revenue_trend_bars(trend, freq_label, height=300),
                        config=charts.PLOTLY_CONFIG, key="overview_trend",
                        alt=f"Revenue per {freq_label.lower()} for the selected period")
with right:
    with ui.card("category_mix", "Sales by product category", "donut_large"):
        lines = analysis.revenue_by(df, "product_line")
        st.plotly_chart(
            charts.donut(lines, "product_line", "revenue", charts.LINE_COLORS,
                         "Total sales", charts.short_money(kpis["total_revenue"]), height=318),
            config=charts.PLOTLY_CONFIG, key="overview_categories",
            alt="Share of revenue by product line")

# --------------------------------------------- Row 2: branch, payment, top 5
col_branch, col_payment, col_top = st.columns([1, 1, 1.15])
with col_branch:
    with ui.card("branch", "Sales by branch", "storefront"):
        branches = analysis.revenue_by(df, "branch", sort=False)
        st.plotly_chart(
            charts.vertical_bars(branches, "branch", "revenue", charts.BRANCH_COLORS,
                                 height=250, label_prefix="Branch "),
            config=charts.PLOTLY_CONFIG, key="overview_branches",
            alt="Revenue for each branch")
with col_payment:
    with ui.card("payment", "Payment method distribution", "credit_card"):
        payments = analysis.revenue_by(df, "payment", sort=False)
        st.plotly_chart(
            charts.donut(payments, "payment", "transactions", charts.PAYMENT_COLORS,
                         "Transactions", f"{kpis['transactions']:,}", height=250),
            config=charts.PLOTLY_CONFIG, key="overview_payments",
            alt="Share of transactions by payment method")
with col_top:
    with ui.card("top5", "Top 5 product lines", "emoji_events"):
        top5 = analysis.revenue_by(df, "product_line").head(5)
        ui.ranked_list(top5["product_line"], top5["revenue"], charts.LINE_COLORS,
                       charts.short_money)

# ------------------------------------------------------------ Key insights
insights = analysis.generate_insights(df, ctx["start"], ctx["end"])
days = len(analysis.calendar_days(df, ctx["start"], ctx["end"]))
revenue_change = changes["total_revenue"]
if revenue_change is None:
    revenue_text = (f"Revenue of <b>{ui.fmt_money(kpis['total_revenue'])}</b> – an average of "
                    f"<b>{ui.fmt_money(kpis['total_revenue'] / days)}</b> per day.")
else:
    direction = "grew" if revenue_change >= 0 else "fell"
    revenue_text = (f"Revenue {direction} by <b>{abs(revenue_change):.1f}%</b> compared with the "
                    "previous period of the same length.")

best = insights["best_branch"]
top = insights["top_category"]
customer = insights["top_customer_type"]
day, hour = insights["best_weekday"], insights["peak_hour"]

with ui.card("insights", "Key insights", "lightbulb"):
    ui.insight_strip([
        ("trend", revenue_text),
        ("star", f"<b>Branch {escape(best['branch'])} ({escape(best['city'])})</b> achieved the "
                 f"highest sales with <b>{charts.short_money(best['revenue'])}</b> "
                 f"({best['share_pct']:.1f}%)."),
        ("tag", f"<b>{escape(top['name'])}</b> is the top category with "
                f"<b>{top['share_pct']:.1f}%</b> of sales."),
        ("users", f"<b>{escape(customer['type'])}</b> customers contribute "
                  f"<b>{customer['share_pct']:.1f}%</b> of sales; the average basket is "
                  f"<b>{kpis['avg_items_per_transaction']:.1f}</b> items."),
        ("calendar", f"<b>{escape(str(day['day']))}s</b> are the busiest day "
                     f"(<b>{charts.short_money(day['avg_daily_revenue'])}</b>/day); "
                     f"peak hour is <b>{hour['hour']}:00</b>."),
    ])
