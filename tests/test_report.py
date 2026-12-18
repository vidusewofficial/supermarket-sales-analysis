"""Tests for src/report.py."""

import itertools

import pytest

from src import analysis
from src.report import build_report, markdown_table


def test_full_report_has_all_sections(clean_df):
    report = build_report(clean_df)
    for heading in ["## 1. Headline performance", "## 2. Answers to the business questions",
                    "## 3. Recommendations", "## 4. Limitations"]:
        assert heading in report


def test_report_numbers_come_from_the_data(clean_df, raw_df):
    report = build_report(clean_df)
    assert f"${raw_df['Total'].sum():,.0f}" in report
    best = raw_df.groupby("Branch")["Total"].sum().idxmax()
    assert f"Branch **{best} (" in report


@pytest.mark.parametrize("branch, line", list(itertools.product(
    ["A", "B", "C"],
    ["Electronic accessories", "Fashion accessories", "Food and beverages",
     "Health and beauty", "Home and lifestyle", "Sports and travel"])))
def test_report_works_for_every_branch_and_category(clean_df, branch, line):
    subset = analysis.filter_data(clean_df, branches=[branch], product_lines=[line])
    report = build_report(subset)
    assert f"Only Branch **{branch}" in report
    assert "Share what works between branches" not in report  # needs >1 branch


def test_markdown_table(clean_df):
    table = markdown_table(clean_df[["branch", "city"]].drop_duplicates().head(2))
    assert table.splitlines()[0] == "| branch | city |"
    assert table.splitlines()[1] == "|---|---|"
