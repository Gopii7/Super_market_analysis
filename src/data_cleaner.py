"""Data cleaning and feature engineering for GOPI ANALYTICS (Tamil Nadu 2026)."""

from typing import List

import numpy as np
import pandas as pd

try:
    import streamlit as st
    _cache_data = st.cache_data
except Exception:  # pragma: no cover
    def _cache_data(**kwargs):
        def decorator(func):
            return func
        return decorator


DAY_ORDER: List[str] = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday",
]

NUMERIC_COLUMNS: List[str] = [
    "unit_price",
    "quantity",
    "subtotal",
    "discount_percentage",
    "discount_amount",
    "tax_percentage",
    "tax_amount",
    "total",
    "gross_income",
    "customer_rating",
]


def _classify_time_of_day(hour: float) -> str:
    """Map an hour (0-23) to a Tamil Nadu supermarket daypart label."""
    if pd.isna(hour):
        return "Unknown"
    h = int(hour)
    if h < 12:
        return "Morning (<12:00)"
    if h < 17:
        return "Afternoon (12:00-16:59)"
    return "Evening (17:00+)"


@_cache_data(show_spinner=False)
def clean_sales_data(raw_df: pd.DataFrame) -> pd.DataFrame:
    """Clean the 2026 Tamil Nadu supermarket dataset and derive calendar/margin features."""
    df = raw_df.copy()
    df = df.drop_duplicates().reset_index(drop=True)

    for col in NUMERIC_COLUMNS:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.dropna(subset=["transaction_id", "invoice_id", "customer_id", "total"]).reset_index(drop=True)

    for col in ["customer_rating", "unit_price", "quantity"]:
        if df[col].isnull().any():
            df[col] = df[col].fillna(df[col].median())

    for col in [
        "transaction_id",
        "invoice_id",
        "customer_id",
        "branch",
        "city",
        "customer_type",
        "gender",
        "product_line",
        "product_name",
        "payment_method",
    ]:
        df[col] = df[col].astype(str).str.strip()

    df["date"] = pd.to_datetime(df["date"], format="%Y-%m-%d", errors="coerce")
    df = df.dropna(subset=["date"]).reset_index(drop=True)

    parsed_time = pd.to_datetime(df["time"], format="%H:%M", errors="coerce")
    df["hour"] = parsed_time.dt.hour
    df["time_of_day"] = df["hour"].apply(_classify_time_of_day)

    taxable = (df["subtotal"] - df["discount_amount"]).replace(0, np.nan)
    df["gross_margin_pct"] = (df["gross_income"] / taxable * 100.0).fillna(0.0)
    df["revenue"] = df["total"]

    # Calendar features
    df["month"] = df["date"].dt.month
    df["month_name"] = df["date"].dt.strftime("%b %Y")
    df["year_month"] = df["date"].dt.strftime("%Y-%m")
    df["week_start"] = df["date"].dt.to_period("W").dt.start_time
    df["day"] = df["date"].dt.day
    df["day_name"] = df["date"].dt.day_name()
    df["branch_city"] = df["branch"] + " (" + df["city"] + ")"

    return df
