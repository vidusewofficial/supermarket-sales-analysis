"""Clean the raw supermarket data and engineer analytical features.

Pipeline:  raw CSV -> clean_data() -> validate_data() -> save_clean_data()

Run directly to rebuild data/processed/supermarket_sales_clean.csv:
    python -m src.data_cleaning
"""

from pathlib import Path

import numpy as np
import pandas as pd

import config
from src.data_loader import load_raw_data

# Raw column name -> clean snake_case name.
COLUMN_RENAMES = {
    "Invoice ID": "invoice_id",
    "Branch": "branch",
    "City": "city",
    "Customer type": "customer_type",
    "Gender": "gender",
    "Product line": "product_line",
    "Unit price": "unit_price",
    "Quantity": "quantity",
    "Tax 5%": "tax",
    "Total": "total",
    "Date": "date",
    "Time": "time",
    "Payment": "payment",
    "cogs": "cogs",
    "gross margin percentage": "gross_margin_pct",
    "gross income": "gross_income",
    "Rating": "rating",
}

# Dropped from the cleaned data: gross_income always equals tax and
# gross_margin_pct is a constant 4.76%, so neither is real profit information.
REDUNDANT_COLUMNS = ["gross_margin_pct", "gross_income"]

# Allowed values for each categorical column (used for validation).
VALID_CATEGORIES = {
    "branch": {"A", "B", "C"},
    "city": {"Yangon", "Mandalay", "Naypyitaw"},
    "customer_type": {"Member", "Normal"},
    "gender": {"Female", "Male"},
    "payment": {"Cash", "Credit card", "Ewallet"},
    "product_line": {
        "Electronic accessories", "Fashion accessories", "Food and beverages",
        "Health and beauty", "Home and lifestyle", "Sports and travel",
    },
}

# Columns a transaction cannot be analysed without.
CRITICAL_COLUMNS = ["invoice_id", "branch", "product_line", "unit_price",
                    "quantity", "total", "date"]

DAY_ORDER = ["Monday", "Tuesday", "Wednesday", "Thursday",
             "Friday", "Saturday", "Sunday"]
TIME_OF_DAY_ORDER = ["Morning", "Afternoon", "Evening"]


def standardize_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Rename columns to snake_case and trim whitespace in text columns."""
    df = df.rename(columns=COLUMN_RENAMES)
    for col in df.select_dtypes(include=["object", "string"]).columns:
        df[col] = df[col].str.strip()
    return df


def convert_types(df: pd.DataFrame) -> pd.DataFrame:
    """Parse date/time text into datetimes; coerce numbers.

    Unparseable values become NaT/NaN instead of crashing, and are then
    handled by remove_invalid_rows().
    """
    df["date"] = pd.to_datetime(df["date"], format="%m/%d/%Y", errors="coerce")
    parsed_time = pd.to_datetime(df["time"], format="%H:%M", errors="coerce")
    df["datetime"] = df["date"] + (parsed_time - parsed_time.dt.normalize())
    df["time"] = parsed_time.dt.strftime("%H:%M")

    for col in ["unit_price", "quantity", "tax", "total", "cogs", "rating"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    return df


def remove_invalid_rows(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Drop exact duplicates, repeated invoice IDs and rows missing critical data."""
    report = {"rows_before": len(df)}

    report["duplicate_rows_removed"] = int(df.duplicated().sum())
    df = df.drop_duplicates()

    report["duplicate_invoice_ids_removed"] = int(df["invoice_id"].duplicated().sum())
    df = df.drop_duplicates(subset="invoice_id", keep="first")

    missing_mask = df[CRITICAL_COLUMNS].isna().any(axis=1)
    report["rows_missing_critical_data_removed"] = int(missing_mask.sum())
    df = df[~missing_mask]

    report["rows_after"] = len(df)
    return df.reset_index(drop=True), report


def add_features(df: pd.DataFrame) -> pd.DataFrame:
    """Create time-based columns used throughout the analysis and dashboard."""
    df["month"] = df["date"].dt.to_period("M").astype(str)       # e.g. "2019-01"
    df["month_name"] = df["date"].dt.month_name()
    df["week"] = df["date"].dt.isocalendar().week.astype(int)
    df["day_name"] = pd.Categorical(df["date"].dt.day_name(),
                                    categories=DAY_ORDER, ordered=True)
    df["is_weekend"] = df["date"].dt.day_of_week >= 5
    df["hour"] = df["datetime"].dt.hour
    # Store hours are 10:00-21:00: morning < 12, afternoon 12-16, evening >= 17.
    df["time_of_day"] = pd.cut(df["hour"], bins=[-1, 11, 16, 23],
                               labels=TIME_OF_DAY_ORDER)
    return df


def validate_data(df: pd.DataFrame) -> list[str]:
    """Return a list of data-quality problems (an empty list means clean)."""
    issues = []

    for col, allowed in VALID_CATEGORIES.items():
        unexpected = set(df[col].dropna().unique()) - allowed
        if unexpected:
            issues.append(f"{col}: unexpected values {sorted(unexpected)}")

    if (df["quantity"] <= 0).any():
        issues.append("quantity: zero or negative values")
    if (df["unit_price"] <= 0).any():
        issues.append("unit_price: zero or negative values")
    if not df["rating"].dropna().between(0, 10).all():
        issues.append("rating: values outside 0-10")

    # Each branch must belong to exactly one city.
    if (df.groupby("branch")["city"].nunique() > 1).any():
        issues.append("branch/city: a branch maps to more than one city")

    # Financial columns must agree with each other (allow cent rounding).
    expected_cogs = df["unit_price"] * df["quantity"]
    checks = {
        "cogs != unit_price * quantity": df["cogs"] - expected_cogs,
        "tax != 5% of cogs": df["tax"] - 0.05 * df["cogs"],
        "total != cogs + tax": df["total"] - (df["cogs"] + df["tax"]),
    }
    for message, diff in checks.items():
        bad = int((diff.abs() > 0.01).sum())
        if bad:
            issues.append(f"{message} on {bad} rows")
    return issues


def clean_data(raw_df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Run the full cleaning pipeline on a copy of the raw data."""
    df = standardize_columns(raw_df.copy())
    df = convert_types(df)
    df, report = remove_invalid_rows(df)
    df = df.drop(columns=[c for c in REDUNDANT_COLUMNS if c in df.columns])
    df = add_features(df)
    report["issues"] = validate_data(df)
    return df, report


def save_clean_data(df: pd.DataFrame, path: Path = config.PROCESSED_DATA_FILE) -> Path:
    """Write the cleaned data to CSV, creating the folder if needed."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)
    return path


def load_clean_data(path: Path = config.PROCESSED_DATA_FILE) -> pd.DataFrame:
    """Load the processed CSV and restore the proper data types."""
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(
            f"Processed data not found at '{path}'. "
            "Run 'python -m src.data_cleaning' first."
        )
    df = pd.read_csv(path, parse_dates=["date", "datetime"])
    df["day_name"] = pd.Categorical(df["day_name"], categories=DAY_ORDER, ordered=True)
    df["time_of_day"] = pd.Categorical(df["time_of_day"],
                                       categories=TIME_OF_DAY_ORDER, ordered=True)
    df["is_weekend"] = df["is_weekend"].astype(bool)
    return df


def run_pipeline() -> pd.DataFrame:
    """Load raw data, clean it, report the results and save the output."""
    clean_df, report = clean_data(load_raw_data())
    path = save_clean_data(clean_df)

    print("Cleaning report")
    print("-" * 40)
    for key, value in report.items():
        if key != "issues":
            print(f"{key:<38}{value}")
    print(f"{'validation issues':<38}{report['issues'] or 'none'}")
    print(f"\nSaved {clean_df.shape[0]} rows x {clean_df.shape[1]} columns to:\n{path}")
    return clean_df


if __name__ == "__main__":
    run_pipeline()
