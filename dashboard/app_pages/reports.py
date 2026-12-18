"""Reports page – insights report for the current filters, data preview, downloads."""

import streamlit as st

import components as ui
from src.report import build_report

ctx = st.session_state["ctx"]
df = ctx["filtered"]
MIN_ROWS = 50  # below this, group comparisons are not meaningful

with ui.card("report", "Insights report for the current filters", "description"):
    if len(df) < MIN_ROWS:
        st.info(f"The current filters select only {len(df)} transactions. Widen the filters "
                f"to at least {MIN_ROWS} transactions to generate the full report.",
                title="Not enough data for a reliable report")
        report = None
    else:
        try:
            report = build_report(df, ctx["start"], ctx["end"])
        except (KeyError, IndexError, ValueError, ZeroDivisionError):
            report = None
            st.info("Some groups are missing from this selection (for example a category with "
                    "no male customers), so the full report cannot be built. Widen the filters.",
                    title="Not enough data for a full report")
    if report:
        st.download_button("Download report (Markdown)", data=report.encode("utf-8"),
                           file_name="business_insights.md", mime="text/markdown",
                           icon=":material/download:", key="download_report")
        st.markdown(report)

with ui.card("preview", "Filtered data preview", "table_view"):
    st.caption(f"{len(df):,} transactions · use the sidebar button to download them as CSV")
    st.dataframe(
        df[["invoice_id", "date", "time", "branch", "city", "customer_type", "gender",
            "product_line", "unit_price", "quantity", "total", "payment", "rating"]],
        hide_index=True, height=360,
        column_config={
            "invoice_id": "Invoice", "date": st.column_config.DateColumn("Date"),
            "time": "Time", "branch": "Branch", "city": "City",
            "customer_type": "Customer", "gender": "Gender", "product_line": "Product line",
            "unit_price": st.column_config.NumberColumn("Unit price", format="dollar"),
            "quantity": "Qty", "total": st.column_config.NumberColumn("Total", format="dollar"),
            "payment": "Payment", "rating": st.column_config.NumberColumn("Rating", format="%.1f"),
        },
        alt="Table of the transactions that match the current filters",
    )
