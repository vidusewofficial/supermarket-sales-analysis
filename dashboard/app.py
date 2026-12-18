"""SuperMart sales dashboard – Streamlit entry point.

Run from the project root:
    streamlit run dashboard/app.py

This file loads the data, draws the shared header, filters and sidebar,
then runs the selected page from dashboard/app_pages/. Pages read the
filtered data from st.session_state["ctx"].
"""

import sys
from pathlib import Path

# Make `config` and `src` importable when Streamlit runs this file directly.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import streamlit as st

import components as ui
import config
from src import analysis
from src.data_cleaning import clean_data, load_clean_data, save_clean_data
from src.data_loader import load_raw_data

st.set_page_config(
    page_title="SuperMart sales dashboard",
    page_icon=":material/shopping_cart:",
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_data(show_spinner="Loading sales data…")
def get_data():
    """Load the processed data, building it from the raw CSV if needed."""
    if not config.PROCESSED_DATA_FILE.exists():
        clean_df, _ = clean_data(load_raw_data())
        save_clean_data(clean_df)
    return load_clean_data()


ui.inject_css()
st.logo(str(config.ASSETS_DIR / "logo.svg"), size="large",
        icon_image=str(config.ASSETS_DIR / "logo_icon.svg"))

page = st.navigation([
    st.Page("app_pages/overview.py", title="Dashboard", icon=":material/dashboard:", default=True,
            help="Headline KPIs, main charts and key insights for the selected filters."),
    st.Page("app_pages/sales_trends.py", title="Sales trends", icon=":material/trending_up:",
            help="Revenue and transactions over time, by weekday and by hour of day."),
    st.Page("app_pages/products.py", title="Products", icon=":material/inventory_2:",
            help="Revenue, items sold and ratings for each product line, and by branch."),
    st.Page("app_pages/customers.py", title="Customers", icon=":material/group:",
            help="Members vs normal customers, gender patterns, basket sizes and ratings."),
    st.Page("app_pages/branches.py", title="Branches", icon=":material/storefront:",
            help="Compare the three branches: revenue, trends, payment mix and ratings."),
    st.Page("app_pages/reports.py", title="Reports", icon=":material/description:",
            help="Full insights report and recommendations for the current filters, "
                 "a data preview and downloads."),
])

# ------------------------------------------------------------------ Data
try:
    data = get_data()
except (FileNotFoundError, ValueError) as error:
    st.error(str(error), title="The sales data could not be loaded")
    st.stop()

min_date, max_date = data["date"].min().date(), data["date"].max().date()
cities = data.drop_duplicates("branch").set_index("branch")["city"].to_dict()

# --------------------------------------------------------- Header + filters
title_col, date_col, branch_col, line_col = st.columns(
    [2.7, 1.55, 1.0, 1.15], vertical_alignment="bottom")
with title_col:
    ui.page_header("Supermarket", "Sales Analysis", "Business insights for smarter decisions")
with date_col:
    date_range = st.date_input(
        "Time period", value=(min_date, max_date), min_value=min_date, max_value=max_date,
        format="DD/MM/YYYY", key="date_range")
with branch_col:
    branches = st.multiselect(
        "Branch", options=config.BRANCH_ORDER, placeholder="All branches", key="branches",
        format_func=lambda b: f"{b} · {cities.get(b, '')}")
with line_col:
    product_lines = st.multiselect(
        "Category", options=config.PRODUCT_LINE_ORDER, placeholder="All categories",
        key="product_lines")

# While the user is still picking the end date, the widget returns one date.
if isinstance(date_range, (list, tuple)) and len(date_range) == 2:
    start_date, end_date = date_range
elif isinstance(date_range, (list, tuple)) and len(date_range) == 1:
    start_date, end_date = date_range[0], max_date
else:
    start_date, end_date = min_date, max_date

filtered = analysis.filter_data(data, start_date, end_date, branches, product_lines)
prev_start, prev_end = analysis.previous_period(start_date, end_date)
previous = analysis.filter_data(data, prev_start, prev_end, branches, product_lines)

st.session_state["ctx"] = {
    "data": data, "filtered": filtered, "previous": previous,
    "start": start_date, "end": end_date, "cities": cities,
}

# ----------------------------------------------------------------- Sidebar
with st.sidebar:
    st.download_button(
        "Download filtered data (CSV)",
        data=filtered.to_csv(index=False).encode("utf-8"),
        file_name=f"supermarket_sales_{start_date:%Y%m%d}_{end_date:%Y%m%d}.csv",
        mime="text/csv", icon=":material/download:", width="stretch",
        disabled=filtered.empty, key="download_csv",
        help="Downloads every transaction that matches the current filters.")
    st.caption(f"{len(filtered):,} of {len(data):,} transactions selected")
    ui.sidebar_tagline(f"Data: Kaggle Supermarket Sales ({min_date:%b %Y} – {max_date:%b %Y})")

if filtered.empty:
    st.warning("Try a wider date range or clear the branch and category filters.",
               title="No transactions match the current filters")
    st.stop()

page.run()
