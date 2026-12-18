"""Headless UI tests for the Streamlit dashboard (streamlit.testing AppTest)."""

from datetime import date
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parents[1] / "dashboard" / "app.py")
PAGES = ["app_pages/overview.py", "app_pages/sales_trends.py", "app_pages/products.py",
         "app_pages/customers.py", "app_pages/branches.py", "app_pages/reports.py"]


def html_text(at) -> str:
    return " ".join(str(element.value) for element in at.get("html"))


@pytest.fixture
def app():
    at = AppTest.from_file(APP, default_timeout=60)
    at.run()
    assert not at.exception
    return at


def test_dashboard_shows_real_kpis(app):
    text = html_text(app)
    assert "$322,967" in text            # total revenue
    assert "5,510" in text               # items sold
    assert "No earlier data to compare" in text  # full range has no previous period


@pytest.mark.parametrize("page", PAGES)
def test_every_page_renders_without_errors(app, page):
    app.switch_page(page).run()
    assert not app.exception


def test_date_filter_updates_kpis_and_comparison(app):
    app.date_input(key="date_range").set_value((date(2019, 2, 1), date(2019, 2, 28))).run()
    text = html_text(app)
    assert "$97,219" in text       # February revenue (checked against the raw CSV)
    assert "-9.6%" in text         # vs the previous 28 days
    assert "303 of 1,000 transactions selected" in [c.value for c in app.caption]


def test_branch_and_category_filters(app):
    app.multiselect(key="branches").set_value(["A"])
    app.multiselect(key="product_lines").set_value(["Food and beverages"]).run()
    assert not app.exception
    assert "$17,163" in html_text(app)
    assert "58 of 1,000 transactions selected" in [c.value for c in app.caption]


def test_no_matching_data_shows_warning(app):
    app.date_input(key="date_range").set_value((date(2019, 3, 8), date(2019, 3, 8)))
    app.multiselect(key="branches").set_value(["A"])
    app.multiselect(key="product_lines").set_value(["Health and beauty"]).run()
    assert not app.exception
    assert app.warning and "No transactions match" in app.warning[0].proto.title


def test_download_button_present(app):
    assert app.get("download_button")


def test_report_page_handles_tiny_selection(app):
    app.date_input(key="date_range").set_value((date(2019, 3, 5), date(2019, 3, 5))).run()
    app.switch_page("app_pages/reports.py").run()
    assert not app.exception
    assert app.info  # "not enough data" message instead of a broken report
