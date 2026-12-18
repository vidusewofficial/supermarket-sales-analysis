"""Sales trends page – revenue over time, by weekday and by hour."""

import streamlit as st

import charts
import components as ui
from src import analysis

ctx = st.session_state["ctx"]
df = ctx["filtered"]

GRAINS = {"Daily": ("D", "Day"), "Weekly": ("W", "Week"), "Monthly": ("M", "Month")}
grain = st.segmented_control("Time grain", options=list(GRAINS), default="Weekly",
                             key="trend_grain", required=True)
freq, freq_label = GRAINS[grain or "Weekly"]
trend = analysis.sales_trend(df, freq)

left, right = st.columns(2)
with left:
    with ui.card("rev_trend", f"Revenue per {freq_label.lower()}", "payments"):
        st.plotly_chart(charts.trend_line(trend, "revenue", "Revenue"),
                        config=charts.PLOTLY_CONFIG, key="trend_revenue",
                        alt=f"Revenue per {freq_label.lower()}")
with right:
    with ui.card("tx_trend", f"Transactions per {freq_label.lower()}", "receipt_long"):
        st.plotly_chart(charts.trend_line(trend, "transactions", "Transactions", money=False),
                        config=charts.PLOTLY_CONFIG, key="trend_transactions",
                        alt=f"Number of transactions per {freq_label.lower()}")
if freq != "D":
    st.caption(f"The first and last {freq_label.lower()} can be partial (the selection runs "
               f"{ctx['start']:%d %b} – {ctx['end']:%d %b %Y}), so they may look lower.")

left, right = st.columns(2)
with left:
    with ui.card("weekday", "Average revenue per day, by weekday", "calendar_month"):
        st.caption("Averaged per calendar day, because weekdays do not occur equally often.")
        weekdays = analysis.weekday_performance(df, ctx["start"], ctx["end"])
        st.plotly_chart(charts.vertical_bars(weekdays, "day_name", "avg_daily_revenue"),
                        config=charts.PLOTLY_CONFIG, key="trend_weekday",
                        alt="Average daily revenue for each weekday")
with right:
    with ui.card("hourly", "Revenue by hour of day", "schedule"):
        st.caption("Store hours 10:00 – 21:00. Labels show the hour the sale started.")
        hours = analysis.revenue_by(df, "hour", sort=False)
        hours["hour_label"] = hours["hour"].map("{:02d}:00".format)
        st.plotly_chart(charts.vertical_bars(hours, "hour_label", "revenue", labels=False),
                        config=charts.PLOTLY_CONFIG, key="trend_hourly",
                        alt="Revenue for each hour of the day")

with ui.card("heat", "When do sales happen? Revenue by weekday and hour", "grid_on"):
    pivot = analysis.cross_tab(df, "day_name", "hour").fillna(0)
    pivot.columns = [f"{h:02d}:00" for h in pivot.columns]
    st.plotly_chart(charts.heatmap(pivot, height=330), config=charts.PLOTLY_CONFIG,
                    key="trend_heatmap", alt="Heatmap of revenue by weekday and hour")
