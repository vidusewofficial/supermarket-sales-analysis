"""Tests for src/data_cleaning.py.

Edge cases are created by copying REAL rows and deliberately breaking the
copy (duplicate, bad date, wrong value) - no sales records are invented.
"""

import pandas as pd
import pytest

from src.data_cleaning import (
    REDUNDANT_COLUMNS, clean_data, load_clean_data, save_clean_data, validate_data,
)


def test_cleaning_keeps_every_row_and_total(raw_df, clean_df):
    assert len(clean_df) == len(raw_df) == 1000
    assert clean_df["total"].sum() == pytest.approx(raw_df["Total"].sum())
    assert clean_df["quantity"].sum() == raw_df["Quantity"].sum()


def test_raw_dataframe_is_not_modified(raw_df):
    before = raw_df.copy()
    clean_data(raw_df)
    pd.testing.assert_frame_equal(raw_df, before)


def test_columns_are_snake_case_and_redundant_columns_dropped(clean_df):
    assert all(col == col.lower() and " " not in col for col in clean_df.columns)
    for col in REDUNDANT_COLUMNS:
        assert col not in clean_df.columns


def test_dates_and_times_are_converted(clean_df):
    assert pd.api.types.is_datetime64_any_dtype(clean_df["date"])
    assert pd.api.types.is_datetime64_any_dtype(clean_df["datetime"])
    assert clean_df["date"].min() == pd.Timestamp("2019-01-01")
    assert clean_df["date"].max() == pd.Timestamp("2019-03-30")


def test_engineered_features_for_a_known_row(clean_df):
    # Invoice 750-67-8428 is the first row of the raw file: 1/5/2019 at 13:08.
    row = clean_df.set_index("invoice_id").loc["750-67-8428"]
    assert row["datetime"] == pd.Timestamp("2019-01-05 13:08")
    assert row["day_name"] == "Saturday"
    assert bool(row["is_weekend"]) is True
    assert row["month"] == "2019-01"
    assert row["hour"] == 13
    assert row["time_of_day"] == "Afternoon"


def test_time_of_day_boundaries(clean_df):
    ranges = clean_df.groupby("time_of_day", observed=True)["hour"].agg(["min", "max"])
    assert ranges.loc["Morning"].tolist() == [10, 11]
    assert ranges.loc["Afternoon"].tolist() == [12, 16]
    assert ranges.loc["Evening"].tolist() == [17, 20]


def test_real_data_passes_validation(clean_df):
    assert validate_data(clean_df) == []


def test_duplicate_rows_and_invoices_are_removed(raw_df):
    exact_copy = raw_df.iloc[[0]]
    same_invoice = raw_df.iloc[[1]].assign(Rating=1.0)  # same Invoice ID, different value
    df, report = clean_data(pd.concat([raw_df, exact_copy, same_invoice], ignore_index=True))
    assert report["duplicate_rows_removed"] == 1
    assert report["duplicate_invoice_ids_removed"] == 1
    assert len(df) == 1000


def test_unparseable_dates_are_dropped_not_crashing(raw_df):
    broken = raw_df.copy()
    broken.loc[0, "Date"] = "not a date"
    df, report = clean_data(broken)
    assert report["rows_missing_critical_data_removed"] == 1
    assert len(df) == 999


def test_whitespace_is_trimmed(raw_df):
    messy = raw_df.copy()
    messy.loc[0, "Branch"] = "  A "
    df, report = clean_data(messy)
    assert df.loc[0, "branch"] == "A"
    assert report["issues"] == []


@pytest.mark.parametrize("column, value, expected_message", [
    ("payment", "Bitcoin", "payment: unexpected values"),
    ("quantity", -3, "quantity: zero or negative"),
    ("rating", 11.5, "rating: values outside"),
    ("total", 1.0, "total != cogs + tax"),
])
def test_validation_catches_bad_values(clean_df, column, value, expected_message):
    broken = clean_df.copy()
    broken.loc[0, column] = value
    assert any(expected_message in issue for issue in validate_data(broken))


def test_save_and_load_round_trip_keeps_types(clean_df, tmp_path):
    path = save_clean_data(clean_df, tmp_path / "nested" / "clean.csv")
    loaded = load_clean_data(path)
    assert loaded.shape == clean_df.shape
    assert pd.api.types.is_datetime64_any_dtype(loaded["date"])
    assert isinstance(loaded["day_name"].dtype, pd.CategoricalDtype)
    assert loaded["is_weekend"].dtype == bool
    assert loaded["total"].sum() == pytest.approx(clean_df["total"].sum())


def test_load_clean_data_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError, match="src.data_cleaning"):
        load_clean_data(tmp_path / "missing.csv")
