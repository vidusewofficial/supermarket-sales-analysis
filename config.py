"""Central project configuration: file paths and shared constants.

Every module imports paths from here, so nothing is hardcoded elsewhere and
the project works on Windows, macOS and Linux (pathlib handles separators).
"""

from pathlib import Path

# ---------------------------------------------------------------- Paths
PROJECT_ROOT = Path(__file__).resolve().parent

DATA_DIR = PROJECT_ROOT / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"

# Kept with its original Kaggle file name - the raw file is never modified.
RAW_DATA_FILE = RAW_DATA_DIR / "supermarket_sales - Sheet1.csv"
PROCESSED_DATA_FILE = PROCESSED_DATA_DIR / "supermarket_sales_clean.csv"

VISUALIZATIONS_DIR = PROJECT_ROOT / "visualizations"
REPORTS_DIR = PROJECT_ROOT / "reports"
ASSETS_DIR = PROJECT_ROOT / "assets"

# ---------------------------------------------------------------- Dataset
DATASET_SOURCE_URL = "https://www.kaggle.com/datasets/aungpyaeap/supermarket-sales"
# SHA-256 of the downloaded CSV, so anyone can confirm they have the same file.
RAW_DATA_SHA256 = "901aa9d1999df4c620b547a34b250912610a04342686c62cc2dfb82b163812a8"

# ---------------------------------------------------------------- Colours
# Colour-blind-checked categorical palette (fixed order, never cycled).
# Light steps for static PNG charts, dark steps for the dark dashboard.
PALETTE_LIGHT = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17"]
PALETTE_DARK = ["#338ced", "#e76624", "#00a888", "#d28e05", "#e24d8b", "#0aac23"]

# Each entity always keeps the same colour slot, whatever is filtered.
BRANCH_ORDER = ["A", "B", "C"]
PRODUCT_LINE_ORDER = [
    "Electronic accessories", "Fashion accessories", "Food and beverages",
    "Health and beauty", "Home and lifestyle", "Sports and travel",
]
PAYMENT_ORDER = ["Cash", "Credit card", "Ewallet"]
CUSTOMER_TYPE_ORDER = ["Member", "Normal"]
GENDER_ORDER = ["Female", "Male"]


def color_map(order: list, palette: list) -> dict:
    """Map each entity to its fixed palette colour."""
    return dict(zip(order, palette))


# The 17 columns the original dataset must contain, in order.
EXPECTED_COLUMNS = [
    "Invoice ID", "Branch", "City", "Customer type", "Gender", "Product line",
    "Unit price", "Quantity", "Tax 5%", "Total", "Date", "Time", "Payment",
    "cogs", "gross margin percentage", "gross income", "Rating",
]
