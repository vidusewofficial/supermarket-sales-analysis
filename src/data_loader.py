"""Load the raw supermarket sales CSV and describe its structure.

Functions here only READ data - the raw file is never modified.

Run directly for a data-understanding report:
    python -m src.data_loader
"""

import hashlib
from pathlib import Path

import pandas as pd

import config


def file_sha256(path: Path) -> str:
    """Return the SHA-256 fingerprint of a file (proves which file was used)."""
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def validate_columns(df: pd.DataFrame, expected=config.EXPECTED_COLUMNS) -> None:
    """Raise ValueError if any expected column is missing from df."""
    missing = [col for col in expected if col not in df.columns]
    if missing:
        raise ValueError(f"Dataset is missing expected columns: {missing}")


def load_raw_data(path: Path = config.RAW_DATA_FILE) -> pd.DataFrame:
    """Read the raw CSV and check that it has the expected columns.

    Raises:
        FileNotFoundError: the CSV is not where config.py says it is.
        ValueError: the file is empty or is not the supermarket dataset.
    """
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(
            f"Raw data not found at '{path}'. Download it from "
            f"{config.DATASET_SOURCE_URL} and place it in '{config.RAW_DATA_DIR}'."
        )
    try:
        df = pd.read_csv(path)
    except pd.errors.EmptyDataError as exc:
        raise ValueError(f"'{path}' is empty.") from exc

    validate_columns(df)
    return df


def summarize_dataset(df: pd.DataFrame) -> dict:
    """Collect the basic facts needed to understand a dataset."""
    return {
        "rows": df.shape[0],
        "columns": df.shape[1],
        "dtypes": df.dtypes.astype(str).to_dict(),
        "missing_values": df.isna().sum().to_dict(),
        "duplicate_rows": int(df.duplicated().sum()),
        "unique_counts": df.nunique().to_dict(),
    }


def print_data_overview(df: pd.DataFrame) -> None:
    """Print a readable data-understanding report to the console."""
    summary = summarize_dataset(df)
    line = "-" * 60

    print(f"Shape: {summary['rows']} rows x {summary['columns']} columns")
    print(f"Duplicate rows: {summary['duplicate_rows']}")
    print(f"Total missing values: {sum(summary['missing_values'].values())}\n")

    print(f"{'Column':<26}{'Dtype':<12}{'Missing':>8}{'Unique':>8}\n{line}")
    for col in df.columns:
        print(f"{col:<26}{summary['dtypes'][col]:<12}"
              f"{summary['missing_values'][col]:>8}{summary['unique_counts'][col]:>8}")

    print(f"\nNumeric summary\n{line}")
    print(df.describe().T.round(2).to_string())

    print(f"\nCategorical values\n{line}")
    for col in ["Branch", "City", "Customer type", "Gender", "Product line", "Payment"]:
        print(f"{col}: {df[col].value_counts().to_dict()}")


if __name__ == "__main__":
    data = load_raw_data()
    actual_hash = file_sha256(config.RAW_DATA_FILE)
    status = "OK" if actual_hash == config.RAW_DATA_SHA256 else "MISMATCH"
    print(f"File: {config.RAW_DATA_FILE.name}\nSHA-256 check: {status}\n")
    print_data_overview(data)
