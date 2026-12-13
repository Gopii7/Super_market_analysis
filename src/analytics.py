"""Business metrics, RFM customer segmentation, and retail aggregations for GOPI ANALYTICS."""

from typing import Any, Dict, Tuple

import numpy as np
import pandas as pd

from src.data_cleaner import DAY_ORDER

RFM_SEGMENT_ORDER = [
    "Champions",
    "Loyal Customers",
    "Potential Loyalists",
    "New Customers",
    "At Risk",
    "Lost Customers",
]


def compute_kpis(df: pd.DataFrame) -> Dict[str, Any]:
    """Calculate dynamic executive and small-business KPIs from the filtered dataset."""
    if df.empty:
        return {
            "total_revenue": 0.0,
            "total_gross_income": 0.0,
            "total_bills": 0,
            "total_quantity": 0,
            "avg_bill_value": 0.0,
            "avg_basket_size": 0.0,
            "avg_rating": 0.0,
            "avg_gross_margin_pct": 0.0,
            "total_discounts": 0.0,
            "total_tax": 0.0,
            "unique_customers": 0,
            "repeat_customers": 0,
            "new_customers": 0,
            "retention_rate_pct": 0.0,
            "avg_customer_spending": 0.0,
            "top_product_line": "N/A",
            "top_product_name": "N/A",
            "top_city": "N/A",
            "top_branch": "N/A",
            "top_payment_method": "N/A",
        }

    total_revenue = float(df["total"].sum())
    total_gross_income = float(df["gross_income"].sum())
    total_bills = int(len(df))
    total_quantity = int(df["quantity"].sum())
    avg_bill_value = total_revenue / total_bills if total_bills > 0 else 0.0
    avg_basket_size = total_quantity / total_bills if total_bills > 0 else 0.0
    avg_rating = float(df["customer_rating"].mean())
    taxable_sum = float((df["subtotal"] - df["discount_amount"]).sum())
    avg_gross_margin_pct = (total_gross_income / taxable_sum * 100.0) if taxable_sum > 0 else 0.0
    total_discounts = float(df["discount_amount"].sum())
    total_tax = float(df["tax_amount"].sum())

    cust_counts = df.groupby("customer_id")["transaction_id"].count()
    unique_customers = int(len(cust_counts))
    repeat_customers = int((cust_counts > 1).sum())
    new_customers = int((cust_counts == 1).sum())
    retention_rate_pct = (repeat_customers / unique_customers * 100.0) if unique_customers > 0 else 0.0
    avg_customer_spending = (total_revenue / unique_customers) if unique_customers > 0 else 0.0

    top_product_line = str(df.groupby("product_line")["total"].sum().idxmax())
    top_product_name = str(df.groupby("product_name")["total"].sum().idxmax())
    top_city = str(df.groupby("city")["total"].sum().idxmax())
    top_branch = str(df.groupby("branch")["total"].sum().idxmax())
    top_payment_method = str(df["payment_method"].value_counts().idxmax())

    return {
        "total_revenue": total_revenue,
        "total_gross_income": total_gross_income,
        "total_bills": total_bills,
        "total_quantity": total_quantity,
        "avg_bill_value": avg_bill_value,
        "avg_basket_size": avg_basket_size,
        "avg_rating": avg_rating,
        "avg_gross_margin_pct": avg_gross_margin_pct,
        "total_discounts": total_discounts,
        "total_tax": total_tax,
        "unique_customers": unique_customers,
        "repeat_customers": repeat_customers,
        "new_customers": new_customers,
        "retention_rate_pct": retention_rate_pct,
        "avg_customer_spending": avg_customer_spending,
        "top_product_line": top_product_line,
        "top_product_name": top_product_name,
        "top_city": top_city,
        "top_branch": top_branch,
        "top_payment_method": top_payment_method,
    }


def agg_by_dimension(df: pd.DataFrame, group_col: str) -> pd.DataFrame:
    """Aggregate core sales metrics by any categorical dimension."""
    if df.empty or group_col not in df.columns:
        return pd.DataFrame(
            columns=[
                group_col,
                "revenue",
                "gross_income",
                "quantity",
                "transactions",
                "avg_rating",
                "avg_ticket",
                "gross_margin_pct",
                "revenue_share_pct",
            ]
        )

    agg = (
        df.groupby(group_col, as_index=False)
        .agg(
            revenue=("total", "sum"),
            gross_income=("gross_income", "sum"),
            quantity=("quantity", "sum"),
            transactions=("transaction_id", "count"),
            avg_rating=("customer_rating", "mean"),
            gross_margin_pct=("gross_margin_pct", "mean"),
        )
        .sort_values("revenue", ascending=False)
        .reset_index(drop=True)
    )
    total_rev = agg["revenue"].sum()
    agg["avg_ticket"] = agg["revenue"] / agg["transactions"].where(agg["transactions"] > 0, 1)
    agg["revenue_share_pct"] = (agg["revenue"] / total_rev * 100.0) if total_rev > 0 else 0.0
    return agg


def daily_sales_trend(df: pd.DataFrame) -> pd.DataFrame:
    """Compute daily revenue, gross income, quantity, bills, and 7-day rolling avg."""
    if df.empty:
        return pd.DataFrame(
            columns=["date", "revenue", "gross_income", "quantity", "transactions", "avg_bill_value", "rolling_7d_revenue"]
        )

    daily = (
        df.groupby("date", as_index=False)
        .agg(
            revenue=("total", "sum"),
            gross_income=("gross_income", "sum"),
            quantity=("quantity", "sum"),
            transactions=("transaction_id", "count"),
        )
        .sort_values("date")
        .reset_index(drop=True)
    )
    daily["avg_bill_value"] = daily["revenue"] / daily["transactions"].where(daily["transactions"] > 0, 1)
    daily["rolling_7d_revenue"] = daily["revenue"].rolling(window=7, min_periods=1).mean()
    return daily


def daily_extremes(daily_df: pd.DataFrame) -> Dict[str, Any]:
    """Compute average daily revenue, highest sales day, and lowest sales day."""
    if daily_df.empty:
        return {
            "avg_daily_revenue": 0.0,
            "highest_day": "N/A",
            "highest_day_revenue": 0.0,
            "lowest_day": "N/A",
            "lowest_day_revenue": 0.0,
        }

    avg_daily = float(daily_df["revenue"].mean())
    hi_row = daily_df.loc[daily_df["revenue"].idxmax()]
    lo_row = daily_df.loc[daily_df["revenue"].idxmin()]
    return {
        "avg_daily_revenue": avg_daily,
        "highest_day": pd.Timestamp(hi_row["date"]).strftime("%d-%m-%Y"),
        "highest_day_revenue": float(hi_row["revenue"]),
        "lowest_day": pd.Timestamp(lo_row["date"]).strftime("%d-%m-%Y"),
        "lowest_day_revenue": float(lo_row["revenue"]),
    }


def weekly_sales_trend(df: pd.DataFrame) -> pd.DataFrame:
    """Compute weekly revenue, bills, and average bill value."""
    if df.empty:
        return pd.DataFrame(columns=["week_start", "revenue", "gross_income", "quantity", "transactions", "avg_bill_value"])

    weekly = (
        df.groupby("week_start", as_index=False)
        .agg(
            revenue=("total", "sum"),
            gross_income=("gross_income", "sum"),
            quantity=("quantity", "sum"),
            transactions=("transaction_id", "count"),
        )
        .sort_values("week_start")
        .reset_index(drop=True)
    )
    weekly["avg_bill_value"] = weekly["revenue"] / weekly["transactions"].where(weekly["transactions"] > 0, 1)
    return weekly


def monthly_sales_trend(df: pd.DataFrame) -> pd.DataFrame:
    """Compute monthly revenue, gross income, quantity, bills, AOV, and MoM growth %."""
    if df.empty:
        return pd.DataFrame(
            columns=[
                "year_month",
                "month_name",
                "revenue",
                "gross_income",
                "quantity",
                "transactions",
                "avg_bill_value",
                "mom_growth_pct",
            ]
        )

    monthly = (
        df.groupby(["year_month", "month_name"], as_index=False)
        .agg(
            revenue=("total", "sum"),
            gross_income=("gross_income", "sum"),
            quantity=("quantity", "sum"),
            transactions=("transaction_id", "count"),
        )
        .sort_values("year_month")
        .reset_index(drop=True)
    )
    monthly["avg_bill_value"] = monthly["revenue"] / monthly["transactions"].where(monthly["transactions"] > 0, 1)
    monthly["mom_growth_pct"] = monthly["revenue"].pct_change() * 100.0
    return monthly


def day_of_week_pattern(df: pd.DataFrame) -> pd.DataFrame:
    """Compute sales performance ordered Monday through Sunday."""
    if df.empty:
        return pd.DataFrame(columns=["day_name", "revenue", "gross_income", "quantity", "transactions", "avg_rating"])

    dow = (
        df.groupby("day_name", as_index=False)
        .agg(
            revenue=("total", "sum"),
            gross_income=("gross_income", "sum"),
            quantity=("quantity", "sum"),
            transactions=("transaction_id", "count"),
            avg_rating=("customer_rating", "mean"),
        )
    )
    dow["day_name"] = pd.Categorical(dow["day_name"], categories=DAY_ORDER, ordered=True)
    return dow.sort_values("day_name").reset_index(drop=True)


def product_performance_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Compute category KPIs including unit price and gross margin %."""
    if df.empty:
        return pd.DataFrame(
            columns=[
                "product_line",
                "revenue",
                "gross_income",
                "quantity",
                "transactions",
                "avg_unit_price",
                "gross_margin_pct",
                "avg_rating",
                "revenue_share_pct",
            ]
        )

    prod = (
        df.groupby("product_line", as_index=False)
        .agg(
            revenue=("total", "sum"),
            gross_income=("gross_income", "sum"),
            quantity=("quantity", "sum"),
            transactions=("transaction_id", "count"),
            avg_unit_price=("unit_price", "mean"),
            gross_margin_pct=("gross_margin_pct", "mean"),
            avg_rating=("customer_rating", "mean"),
        )
        .sort_values("revenue", ascending=False)
        .reset_index(drop=True)
    )
    total_rev = prod["revenue"].sum()
    prod["revenue_share_pct"] = (prod["revenue"] / total_rev * 100.0) if total_rev > 0 else 0.0
    return prod


def product_sku_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Compute SKU-level performance and estimated 30-day inventory demand."""
    if df.empty:
        return pd.DataFrame(
            columns=[
                "product_name",
                "product_line",
                "revenue",
                "gross_income",
                "quantity",
                "transactions",
                "avg_unit_price",
                "gross_margin_pct",
                "daily_velocity",
                "est_30d_demand",
            ]
        )

    active_days = max(1, int((df["date"].max() - df["date"].min()).days) + 1)
    sku = (
        df.groupby(["product_name", "product_line"], as_index=False)
        .agg(
            revenue=("total", "sum"),
            gross_income=("gross_income", "sum"),
            quantity=("quantity", "sum"),
            transactions=("transaction_id", "count"),
            avg_unit_price=("unit_price", "mean"),
            gross_margin_pct=("gross_margin_pct", "mean"),
        )
        .sort_values("revenue", ascending=False)
        .reset_index(drop=True)
    )
    sku["daily_velocity"] = sku["quantity"] / active_days
    sku["est_30d_demand"] = np.ceil(sku["daily_velocity"] * 30.0).astype(int)
    return sku


def branch_city_matrix(df: pd.DataFrame) -> pd.DataFrame:
    """Compute branch and city level performance summary."""
    if df.empty:
        return pd.DataFrame(
            columns=["branch", "city", "branch_city", "revenue", "gross_income", "quantity", "transactions", "avg_bill_value", "avg_rating"]
        )

    res = (
        df.groupby(["branch", "city", "branch_city"], as_index=False)
        .agg(
            revenue=("total", "sum"),
            gross_income=("gross_income", "sum"),
            quantity=("quantity", "sum"),
            transactions=("transaction_id", "count"),
            avg_rating=("customer_rating", "mean"),
        )
        .sort_values("revenue", ascending=False)
        .reset_index(drop=True)
    )
    res["avg_bill_value"] = res["revenue"] / res["transactions"].where(res["transactions"] > 0, 1)
    return res


def _score_quintile(series: pd.Series, ascending: bool = True) -> pd.Series:
    """Score a numeric series from 1 to 5 using rank quintiles (safe on ties/small slices)."""
    if len(series) < 5 or series.nunique() == 1:
        return pd.Series(np.full(len(series), 3, dtype=int), index=series.index)
    ranks = series.rank(method="first", ascending=ascending)
    return pd.qcut(ranks, q=5, labels=[1, 2, 3, 4, 5]).astype(int)


def compute_rfm_segments(df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Compute customer-level RFM metrics and segment summary using actual customer_id history.

    Segments:
    - Champions: R >= 4, F >= 4, M >= 4
    - Loyal Customers: F >= 4, R >= 3
    - Potential Loyalists: R >= 3, F >= 2
    - New Customers: F == 1 (single purchase) & R >= 3
    - At Risk: R <= 2 & F >= 3
    - Lost Customers: R <= 2 & F < 3
    """
    if df.empty:
        return pd.DataFrame(), pd.DataFrame(
            columns=["segment", "customers", "customer_share_pct", "avg_recency_days", "avg_frequency", "avg_monetary", "total_revenue"]
        )

    ref_date = df["date"].max() + pd.Timedelta(days=1)
    rfm = (
        df.groupby("customer_id", as_index=False)
        .agg(
            last_purchase=("date", "max"),
            frequency=("transaction_id", "count"),
            monetary=("total", "sum"),
            avg_bill=("total", "mean"),
            avg_rating=("customer_rating", "mean"),
        )
    )
    rfm["recency_days"] = (ref_date - rfm["last_purchase"]).dt.days.astype(int)

    # R: lower recency_days is better (ascending=False -> lowest days gets score 5)
    rfm["r_score"] = _score_quintile(rfm["recency_days"], ascending=False)
    rfm["f_score"] = _score_quintile(rfm["frequency"], ascending=True)
    rfm["m_score"] = _score_quintile(rfm["monetary"], ascending=True)

    def _assign_segment(row: pd.Series) -> str:
        r, f, m, freq = int(row["r_score"]), int(row["f_score"]), int(row["m_score"]), int(row["frequency"])
        if r >= 4 and f >= 4 and m >= 4:
            return "Champions"
        if f >= 4 and r >= 3:
            return "Loyal Customers"
        if freq == 1 and r >= 3:
            return "New Customers"
        if r <= 2 and f >= 3:
            return "At Risk"
        if r <= 2 and f < 3:
            return "Lost Customers"
        if r >= 3 and f >= 2:
            return "Potential Loyalists"
        return "New Customers" if freq == 1 else "Potential Loyalists"

    rfm["segment"] = rfm.apply(_assign_segment, axis=1)

    seg_summary = (
        rfm.groupby("segment", as_index=False)
        .agg(
            customers=("customer_id", "count"),
            avg_recency_days=("recency_days", "mean"),
            avg_frequency=("frequency", "mean"),
            avg_monetary=("monetary", "mean"),
            total_revenue=("monetary", "sum"),
        )
    )
    total_cust = seg_summary["customers"].sum()
    seg_summary["customer_share_pct"] = (seg_summary["customers"] / total_cust * 100.0) if total_cust > 0 else 0.0
    seg_summary["segment"] = pd.Categorical(seg_summary["segment"], categories=RFM_SEGMENT_ORDER, ordered=True)
    seg_summary = seg_summary.sort_values("segment").reset_index(drop=True)
    return rfm, seg_summary


def customer_new_vs_returning_monthly(df: pd.DataFrame) -> pd.DataFrame:
    """Classify each monthly active customer as New (first month) or Returning (subsequent months)."""
    if df.empty:
        return pd.DataFrame(columns=["year_month", "month_name", "status", "customers"])

    first_month = df.groupby("customer_id")["year_month"].transform("min")
    temp = df[["customer_id", "year_month", "month_name"]].copy()
    temp["status"] = np.where(temp["year_month"] == first_month, "New Customer", "Returning Customer")
    monthly_cust = (
        temp.groupby(["year_month", "month_name", "status"], as_index=False)["customer_id"]
        .nunique()
        .rename(columns={"customer_id": "customers"})
        .sort_values("year_month")
        .reset_index(drop=True)
    )
    return monthly_cust
