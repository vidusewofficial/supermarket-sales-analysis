"""Reusable analysis functions shared by the notebook, report and dashboard.

Every business number in the project is calculated here from the data -
nothing is hardcoded. All functions take a cleaned DataFrame (see
src/data_cleaning.py) and return plain numbers, dicts or DataFrames, so they
work the same everywhere and are easy to unit-test.
"""

from datetime import date, timedelta

import pandas as pd

# Numeric columns that make sense in a correlation analysis.
CORRELATION_COLUMNS = ["unit_price", "quantity", "total", "rating", "hour"]


# --------------------------------------------------------------------- Filters
def filter_data(df: pd.DataFrame, start_date=None, end_date=None,
                branches=None, product_lines=None) -> pd.DataFrame:
    """Return rows matching the filters. None or an empty list means 'all'.

    Dates are inclusive. If start_date is after end_date they are swapped,
    so a reversed range still returns sensible results.
    """
    mask = pd.Series(True, index=df.index)

    if start_date is not None and end_date is not None and start_date > end_date:
        start_date, end_date = end_date, start_date
    if start_date is not None:
        mask &= df["date"] >= pd.Timestamp(start_date)
    if end_date is not None:
        mask &= df["date"] <= pd.Timestamp(end_date)
    if branches:
        mask &= df["branch"].isin(branches)
    if product_lines:
        mask &= df["product_line"].isin(product_lines)

    return df[mask]


def previous_period(start_date: date, end_date: date) -> tuple[date, date]:
    """The equally long window immediately before [start_date, end_date]."""
    length = end_date - start_date + timedelta(days=1)
    return start_date - length, start_date - timedelta(days=1)


# ------------------------------------------------------------------------ KPIs
def calculate_kpis(df: pd.DataFrame) -> dict:
    """Headline metrics. Safe on an empty DataFrame (returns zeros)."""
    transactions = len(df)
    revenue = float(df["total"].sum())
    items = int(df["quantity"].sum())
    return {
        "total_revenue": revenue,
        "transactions": transactions,
        "items_sold": items,
        "avg_transaction_value": revenue / transactions if transactions else 0.0,
        "avg_items_per_transaction": items / transactions if transactions else 0.0,
        "avg_rating": float(df["rating"].mean()) if transactions else 0.0,
    }


def percent_change(current: float, previous: float):
    """Percentage change from previous to current; None if undefined."""
    if previous in (0, None) or pd.isna(previous):
        return None
    return (current - previous) / previous * 100


def kpi_changes(current: dict, previous: dict) -> dict:
    """Percentage change for each KPI between two calculate_kpis() results."""
    return {key: percent_change(current[key], previous[key]) for key in current}


# ------------------------------------------------------------- Group summaries
def revenue_by(df: pd.DataFrame, column: str, sort: bool = True) -> pd.DataFrame:
    """Revenue, transactions, items, average ticket and share for each group.

    sort=True orders by revenue (highest first); sort=False keeps the
    column's natural order (useful for weekdays, hours, months).
    """
    grouped = (
        df.groupby(column, observed=True)
        .agg(revenue=("total", "sum"),
             transactions=("invoice_id", "count"),
             items_sold=("quantity", "sum"),
             avg_rating=("rating", "mean"))
        .reset_index()
    )
    total = grouped["revenue"].sum()
    grouped["avg_transaction_value"] = grouped["revenue"] / grouped["transactions"]
    grouped["revenue_share_pct"] = grouped["revenue"] / total * 100 if total else 0.0
    if sort:
        grouped = grouped.sort_values("revenue", ascending=False, ignore_index=True)
    return grouped


def sales_trend(df: pd.DataFrame, freq: str = "D") -> pd.DataFrame:
    """Revenue and transactions per period. freq: 'D' day, 'W' week, 'M' month."""
    rule = {"D": "D", "W": "W-MON", "M": "MS"}[freq]
    # W-MON labels each week by the Monday it ends on; shift to the week start.
    trend = (
        df.set_index("date")
        .resample(rule, label="left", closed="left")
        .agg(revenue=("total", "sum"), transactions=("invoice_id", "count"),
             items_sold=("quantity", "sum"))
        .reset_index()
        .rename(columns={"date": "period"})
    )
    # A first, partial week/month is labelled by the first real date in the data.
    if not df.empty:
        trend["period"] = trend["period"].clip(lower=df["date"].min())
    trend["avg_transaction_value"] = (
        trend["revenue"] / trend["transactions"].where(trend["transactions"] > 0)
    ).fillna(0.0)
    return trend


def sales_trend_by(df: pd.DataFrame, column: str, freq: str = "W") -> pd.DataFrame:
    """sales_trend() computed separately for each value of `column`."""
    parts = [sales_trend(group, freq).assign(**{column: name})
             for name, group in df.groupby(column, observed=True)]
    return pd.concat(parts, ignore_index=True) if parts else pd.DataFrame()


def auto_frequency(start_date, end_date) -> tuple[str, str]:
    """Pick a readable time grain for a date range: (freq code, label)."""
    days = (pd.Timestamp(end_date) - pd.Timestamp(start_date)).days + 1
    return ("D", "Day") if days <= 31 else ("W", "Week")


def calendar_days(df: pd.DataFrame, start_date=None, end_date=None) -> pd.DatetimeIndex:
    """Every calendar day in [start_date, end_date] (default: the data's range).

    Days are counted from the calendar, not from the data, so days on which a
    filtered selection had no sales still count (as zero-revenue days).
    """
    start = pd.Timestamp(start_date) if start_date is not None else df["date"].min()
    end = pd.Timestamp(end_date) if end_date is not None else df["date"].max()
    return pd.date_range(start, end, freq="D")


def weekday_performance(df: pd.DataFrame, start_date=None, end_date=None) -> pd.DataFrame:
    """Revenue per weekday, plus the AVERAGE revenue per calendar day.

    The period does not contain every weekday equally often, so the
    per-day average is the fair way to compare weekdays.
    """
    summary = revenue_by(df, "day_name", sort=False)
    days_per_weekday = calendar_days(df, start_date, end_date).day_name().value_counts()
    summary["trading_days"] = (
        summary["day_name"].astype(str).map(days_per_weekday).fillna(0).astype(int)
    )
    summary["avg_daily_revenue"] = (
        summary["revenue"] / summary["trading_days"].where(summary["trading_days"] > 0)
    ).fillna(0.0)
    return summary


def cross_tab(df: pd.DataFrame, rows: str, columns: str,
              value: str = "total", aggfunc: str = "sum") -> pd.DataFrame:
    """Pivot table of `value` aggregated over two categorical columns."""
    return df.pivot_table(index=rows, columns=columns, values=value,
                          aggfunc=aggfunc, observed=True)


def correlation_matrix(df: pd.DataFrame) -> pd.DataFrame:
    """Pearson correlation between the main numeric variables."""
    return df[CORRELATION_COLUMNS].corr()


def spread_pct(values: pd.Series) -> float:
    """How much bigger the largest value is than the smallest, in percent."""
    low = values.min()
    return (values.max() - low) / low * 100 if low else 0.0


# -------------------------------------------------------------------- Insights
def generate_insights(df: pd.DataFrame, start_date=None, end_date=None) -> dict:
    """Compute the key business facts used by the report and dashboard.

    start_date/end_date define the calendar period for per-day averages
    (default: the data's own date range). Returns {} when df is empty.
    """
    if df.empty:
        return {}

    branches = revenue_by(df, "branch")
    categories = revenue_by(df, "product_line")
    payments = revenue_by(df, "payment")
    customers = revenue_by(df, "customer_type")
    genders = revenue_by(df, "gender")
    weekdays = weekday_performance(df, start_date, end_date)
    hours = revenue_by(df, "hour", sort=False)
    months = revenue_by(df, "month", sort=False)

    best_branch = branches.iloc[0]
    city = df.loc[df["branch"] == best_branch["branch"], "city"].iloc[0]
    top_category = categories.iloc[0]
    bottom_category = categories.iloc[-1]
    top_payment = payments.sort_values("transactions", ascending=False).iloc[0]
    top_customer = customers.iloc[0]
    top_gender = genders.iloc[0]
    best_day = weekdays.sort_values("avg_daily_revenue", ascending=False).iloc[0]
    worst_day = weekdays.sort_values("avg_daily_revenue").iloc[0]
    peak_hour = hours.sort_values("revenue", ascending=False).iloc[0]
    best_month = months.sort_values("revenue", ascending=False).iloc[0]
    best_rated = categories.sort_values("avg_rating", ascending=False).iloc[0]

    return {
        "kpis": calculate_kpis(df),
        "best_branch": {"branch": best_branch["branch"], "city": city,
                        "revenue": best_branch["revenue"],
                        "share_pct": best_branch["revenue_share_pct"],
                        "spread_pct": spread_pct(branches["revenue"])},
        "top_category": {"name": top_category["product_line"],
                         "revenue": top_category["revenue"],
                         "share_pct": top_category["revenue_share_pct"]},
        "bottom_category": {"name": bottom_category["product_line"],
                            "revenue": bottom_category["revenue"],
                            "share_pct": bottom_category["revenue_share_pct"]},
        "category_spread_pct": spread_pct(categories["revenue"]),
        "top_payment": {"method": top_payment["payment"],
                        "transactions": int(top_payment["transactions"]),
                        "share_pct": top_payment["transactions"] / len(df) * 100},
        "top_customer_type": {"type": top_customer["customer_type"],
                              "share_pct": top_customer["revenue_share_pct"],
                              "avg_transaction_value": top_customer["avg_transaction_value"]},
        "top_gender": {"gender": top_gender["gender"],
                       "share_pct": top_gender["revenue_share_pct"]},
        "best_weekday": {"day": best_day["day_name"],
                         "avg_daily_revenue": best_day["avg_daily_revenue"]},
        "worst_weekday": {"day": worst_day["day_name"],
                          "avg_daily_revenue": worst_day["avg_daily_revenue"]},
        "peak_hour": {"hour": int(peak_hour["hour"]), "revenue": peak_hour["revenue"],
                      "share_pct": peak_hour["revenue_share_pct"]},
        "best_month": {"month": best_month["month"], "revenue": best_month["revenue"]},
        "best_rated_category": {"name": best_rated["product_line"],
                                "avg_rating": best_rated["avg_rating"]},
    }
