"""Safe CSV loading and dataset health inspection for GOPI ANALYTICS."""

from pathlib import Path
from typing import Any, Dict, List

import pandas as pd

try:
    import streamlit as st
    _cache_data = st.cache_data
except Exception:  # pragma: no cover
    def _cache_data(**kwargs):
        def decorator(func):
            return func
        return decorator


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_2026_PATH = PROJECT_ROOT / "data" / "supermarket_sales_2026.csv"

REQUIRED_COLUMNS_2026: List[str] = [
    "transaction_id",
    "invoice_id",
    "customer_id",
    "date",
    "time",
    "branch",
    "city",
    "customer_type",
    "gender",
    "product_line",
    "product_name",
    "unit_price",
    "quantity",
    "subtotal",
    "discount_percentage",
    "discount_amount",
    "tax_percentage",
    "tax_amount",
    "total",
    "gross_income",
    "payment_method",
    "customer_rating",
]


def validate_columns(df: pd.DataFrame, required_cols: List[str] = REQUIRED_COLUMNS_2026) -> None:
    """Validate that all required columns exist in the DataFrame."""
    missing = [col for col in required_cols if col not in df.columns]
    if missing:
        raise ValueError(f"Dataset is missing required columns: {', '.join(missing)}")


@_cache_data(show_spinner=False)
def load_dataset(filepath: str | Path = DATA_2026_PATH) -> pd.DataFrame:
    """Safely load the 2026 Tamil Nadu supermarket sales CSV."""
    path = Path(filepath)
    if not path.exists():
        raise FileNotFoundError(f"Dataset file not found at: {path}")

    df = pd.read_csv(path, encoding="utf-8")
    if df.empty:
        raise ValueError(f"Dataset file is empty: {path}")

    validate_columns(df)
    return df


def get_dataset_health(df: pd.DataFrame) -> Dict[str, Any]:
    """Return structural and data-quality diagnostics for a DataFrame."""
    missing_by_col = df.isnull().sum()
    dtypes_df = pd.DataFrame(
        {
            "Column": df.columns,
            "Data Type": [str(dt) for dt in df.dtypes],
            "Non-Null Count": [int(df[col].notna().sum()) for col in df.columns],
            "Missing Values": [int(missing_by_col[col]) for col in df.columns],
            "Unique Values": [int(df[col].nunique(dropna=True)) for col in df.columns],
        }
    )

    return {
        "rows": int(df.shape[0]),
        "columns": int(df.shape[1]),
        "missing_values_total": int(missing_by_col.sum()),
        "duplicate_records": int(df.duplicated().sum()),
        "dtypes_df": dtypes_df,
    }
