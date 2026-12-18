"""Shared pytest fixtures. All tests use the REAL Kaggle dataset."""

import pytest

from src.data_cleaning import clean_data
from src.data_loader import load_raw_data


@pytest.fixture(scope="session")
def raw_df():
    """The untouched raw dataset."""
    return load_raw_data()


@pytest.fixture(scope="session")
def clean_df(raw_df):
    """The cleaned dataset (built in memory, so tests never depend on files in data/processed)."""
    df, _ = clean_data(raw_df)
    return df
