"""Tests for src/data_loader.py."""

import pandas as pd
import pytest

import config
from src.data_loader import file_sha256, load_raw_data, summarize_dataset, validate_columns


def test_raw_file_is_the_documented_kaggle_file():
    assert file_sha256(config.RAW_DATA_FILE) == config.RAW_DATA_SHA256


def test_raw_data_shape_and_columns(raw_df):
    assert raw_df.shape == (1000, 17)
    assert list(raw_df.columns) == config.EXPECTED_COLUMNS


def test_missing_file_gives_clear_error(tmp_path):
    with pytest.raises(FileNotFoundError, match="Download it from"):
        load_raw_data(tmp_path / "does_not_exist.csv")


def test_empty_file_is_rejected(tmp_path):
    empty = tmp_path / "empty.csv"
    empty.write_text("")
    with pytest.raises(ValueError, match="empty"):
        load_raw_data(empty)


def test_wrong_dataset_is_rejected(tmp_path):
    other = tmp_path / "other.csv"
    pd.DataFrame({"a": [1], "b": [2]}).to_csv(other, index=False)
    with pytest.raises(ValueError, match="missing expected columns"):
        load_raw_data(other)


def test_validate_columns_lists_what_is_missing(raw_df):
    with pytest.raises(ValueError, match="Rating"):
        validate_columns(raw_df.drop(columns="Rating"))


def test_summary_reports_no_missing_values_or_duplicates(raw_df):
    summary = summarize_dataset(raw_df)
    assert summary["rows"] == 1000
    assert summary["duplicate_rows"] == 0
    assert sum(summary["missing_values"].values()) == 0
    assert summary["unique_counts"]["Invoice ID"] == 1000
