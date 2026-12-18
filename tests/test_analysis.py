"""Tests for src/analysis.py.

Expected values are computed independently, directly from the RAW CSV
columns, so the tests check the analysis code rather than repeat it.
"""

from datetime import date

import pandas as pd
import pytest

from src import analysis


@pytest.fixture(scope="module")
def raw_dates(raw_df):
    return pd.to_datetime(raw_df["Date"], format="%m/%d/%Y")


# ----------------------------------------------------------------- Filters
def test_no_filters_returns_everything(clean_df):
    assert len(analysis.filter_data(clean_df)) == 1000
    assert len(analysis.filter_data(clean_df, branches=[], product_lines=[])) == 1000


def test_date_filter_is_inclusive(clean_df, raw_df, raw_dates):
    result = analysis.filter_data(clean_df, date(2019, 2, 1), date(2019, 2, 28))
    expected = raw_df[raw_dates.between("2019-02-01", "2019-02-28")]
    assert len(result) == len(expected) == 303
    assert result["total"].sum() == pytest.approx(expected["Total"].sum())


def test_reversed_date_range_is_swapped(clean_df):
    forward = analysis.filter_data(clean_df, date(2019, 1, 10), date(2019, 1, 20))
    backward = analysis.filter_data(clean_df, date(2019, 1, 20), date(2019, 1, 10))
    pd.testing.assert_frame_equal(forward, backward)


def test_branch_and_category_filters(clean_df, raw_df):
    result = analysis.filter_data(clean_df, branches=["A"], product_lines=["Food and beverages"])
    expected = raw_df[(raw_df["Branch"] == "A") & (raw_df["Product line"] == "Food and beverages")]
    assert len(result) == len(expected)
    assert set(result["branch"]) == {"A"}
    assert result["total"].sum() == pytest.approx(expected["Total"].sum())


def test_filter_with_no_matches_returns_empty(clean_df):
    result = analysis.filter_data(clean_df, date(2019, 3, 8), date(2019, 3, 8),
                                  ["A"], ["Health and beauty"])
    assert result.empty


def test_previous_period_has_same_length():
    assert analysis.previous_period(date(2019, 2, 1), date(2019, 2, 28)) == (
        date(2019, 1, 4), date(2019, 1, 31))


# --------------------------------------------------------------------- KPIs
def test_kpis_match_raw_data(clean_df, raw_df):
    kpis = analysis.calculate_kpis(clean_df)
    assert kpis["total_revenue"] == pytest.approx(raw_df["Total"].sum())
    assert kpis["transactions"] == len(raw_df)
    assert kpis["items_sold"] == raw_df["Quantity"].sum()
    assert kpis["avg_transaction_value"] == pytest.approx(raw_df["Total"].mean())
    assert kpis["avg_rating"] == pytest.approx(raw_df["Rating"].mean())


def test_kpis_of_empty_data_are_zero(clean_df):
    kpis = analysis.calculate_kpis(clean_df.iloc[0:0])
    assert kpis["transactions"] == 0
    assert kpis["avg_transaction_value"] == 0.0


@pytest.mark.parametrize("current, previous, expected", [
    (110, 100, 10.0), (90, 100, -10.0), (5, 0, None), (5, None, None),
])
def test_percent_change(current, previous, expected):
    result = analysis.percent_change(current, previous)
    assert result == (pytest.approx(expected) if expected is not None else None)


# ------------------------------------------------------------ Group summaries
@pytest.mark.parametrize("column, raw_column", [
    ("branch", "Branch"), ("product_line", "Product line"), ("payment", "Payment"),
    ("customer_type", "Customer type"), ("gender", "Gender"),
])
def test_revenue_by_matches_raw_groupby(clean_df, raw_df, column, raw_column):
    result = analysis.revenue_by(clean_df, column).set_index(column)
    expected = raw_df.groupby(raw_column)["Total"].sum()
    pd.testing.assert_series_equal(result["revenue"].sort_index(), expected.sort_index(),
                                   check_names=False)
    assert result["revenue_share_pct"].sum() == pytest.approx(100)
    assert result["revenue"].is_monotonic_decreasing  # sorted highest first


@pytest.mark.parametrize("freq", ["D", "W", "M"])
def test_sales_trend_totals_add_up(clean_df, freq):
    trend = analysis.sales_trend(clean_df, freq)
    assert trend["revenue"].sum() == pytest.approx(clean_df["total"].sum())
    assert trend["transactions"].sum() == len(clean_df)
    assert trend["period"].min() >= clean_df["date"].min()  # first period clipped to data


def test_monthly_trend_values(clean_df, raw_df, raw_dates):
    monthly = analysis.sales_trend(clean_df, "M")
    expected = raw_df.groupby(raw_dates.dt.month)["Total"].sum().values
    assert monthly["revenue"].values == pytest.approx(expected)


def test_weekday_performance_uses_calendar_days(clean_df):
    weekdays = analysis.weekday_performance(clean_df)
    assert weekdays["trading_days"].sum() == 89  # 1 Jan - 30 Mar 2019
    saturday = weekdays.set_index("day_name").loc["Saturday"]
    assert saturday["avg_daily_revenue"] == pytest.approx(saturday["revenue"] / 13)


def test_per_day_average_counts_days_without_sales(clean_df):
    # A narrow filter has days with no sales; those days must still count.
    subset = analysis.filter_data(clean_df, branches=["A"], product_lines=["Food and beverages"])
    assert subset["date"].nunique() < 89
    weekdays = analysis.weekday_performance(subset, date(2019, 1, 1), date(2019, 3, 30))
    assert weekdays["trading_days"].sum() == 89


def test_correlation_matrix_is_symmetric(clean_df):
    corr = analysis.correlation_matrix(clean_df)
    pd.testing.assert_frame_equal(corr, corr.T)
    assert corr.loc["quantity", "total"] > 0.5


def test_spread_pct():
    assert analysis.spread_pct(pd.Series([100, 110])) == pytest.approx(10)


def test_auto_frequency():
    assert analysis.auto_frequency(date(2019, 1, 1), date(2019, 1, 31))[0] == "D"
    assert analysis.auto_frequency(date(2019, 1, 1), date(2019, 3, 30))[0] == "W"


# ----------------------------------------------------------------- Insights
def test_insights_match_raw_data(clean_df, raw_df):
    insights = analysis.generate_insights(clean_df)
    assert insights["best_branch"]["branch"] == raw_df.groupby("Branch")["Total"].sum().idxmax()
    assert insights["top_category"]["name"] == (
        raw_df.groupby("Product line")["Total"].sum().idxmax())
    assert insights["top_payment"]["method"] == raw_df["Payment"].value_counts().idxmax()
    hours = pd.to_datetime(raw_df["Time"], format="%H:%M").dt.hour
    assert insights["peak_hour"]["hour"] == raw_df.groupby(hours)["Total"].sum().idxmax()


def test_insights_of_empty_data(clean_df):
    assert analysis.generate_insights(clean_df.iloc[0:0]) == {}
