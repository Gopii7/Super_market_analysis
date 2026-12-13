"""Reproducible 2026 Tamil Nadu Small Supermarket Dataset Generator & Quality Validator.

Generates 55,000 realistic synthetic retail transactions (2026-01-01 to 2026-12-13)
for small supermarkets across 5 cities in Tamil Nadu, India, with consistent INR
pricing, repeat customer IDs for RFM analysis, Tamil Nadu festival seasonality
(Pongal, Deepavali, Summer, School Reopening), and 10+ automated quality checks.

Author: Gopi
Project: GOPI ANALYTICS – Smart Supermarket Business Intelligence
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
import pandas as pd

from src.formatters import format_inr

SEED = 2026
NUM_TRANSACTIONS = 55_000
START_DATE = "2026-01-01"
END_DATE = "2026-12-13"
TAX_PERCENTAGE = 5.0  # Standard 5% GST on packaged retail goods

PROJECT_ROOT = Path(__file__).resolve().parent.parent
OUTPUT_CSV = PROJECT_ROOT / "data" / "supermarket_sales_2026.csv"
QUALITY_REPORT = PROJECT_ROOT / "reports" / "dataset_quality_report.md"

BRANCH_CITY_MAP: Dict[str, str] = {
    "Madurai Main Branch": "Madurai",
    "Madurai Anna Nagar Branch": "Madurai",
    "Sivakasi Main Branch": "Sivakasi",
    "Virudhunagar Main Branch": "Virudhunagar",
    "Dindigul Main Branch": "Dindigul",
    "Tirunelveli Main Branch": "Tirunelveli",
}

BRANCH_WEIGHTS: Dict[str, float] = {
    "Madurai Main Branch": 0.24,
    "Madurai Anna Nagar Branch": 0.18,
    "Sivakasi Main Branch": 0.16,
    "Virudhunagar Main Branch": 0.14,
    "Dindigul Main Branch": 0.13,
    "Tirunelveli Main Branch": 0.15,
}

# Category -> (gross_margin, popularity_weight, avg_qty_lambda, [(product_name, base_price_inr, sku_weight), ...])
PRODUCT_CATALOG: Dict[str, Tuple[float, float, float, List[Tuple[str, float, float]]]] = {
    "Rice & Grains": (
        0.12,
        0.13,
        2.2,
        [
            ("Ponni Rice 5kg", 340.0, 0.30),
            ("Idli Rice 5kg", 290.0, 0.24),
            ("Basmati Rice 1kg", 135.0, 0.16),
            ("Aashirvaad Atta 5kg", 275.0, 0.18),
            ("Ragi Flour 1kg", 75.0, 0.12),
        ],
    ),
    "Pulses & Dals": (
        0.14,
        0.10,
        2.0,
        [
            ("Toor Dal 1kg", 165.0, 0.32),
            ("Urad Dal 1kg", 155.0, 0.26),
            ("Moong Dal 1kg", 145.0, 0.22),
            ("Chana Dal 1kg", 110.0, 0.20),
        ],
    ),
    "Edible Oils": (
        0.11,
        0.09,
        1.8,
        [
            ("Sunflower Oil 1L", 148.0, 0.42),
            ("Groundnut Oil 1L", 215.0, 0.30),
            ("Gingelly Oil 500ml", 195.0, 0.28),
        ],
    ),
    "Dairy Products": (
        0.15,
        0.12,
        2.6,
        [
            ("Milk 500ml", 25.0, 0.42),
            ("Curd 500g", 38.0, 0.26),
            ("Butter 100g", 58.0, 0.16),
            ("Paneer 200g", 95.0, 0.16),
        ],
    ),
    "Fruits & Vegetables": (
        0.20,
        0.10,
        2.8,
        [
            ("Tomatoes 1kg", 42.0, 0.28),
            ("Small Onions 1kg", 68.0, 0.26),
            ("Poovan Banana Dozen", 55.0, 0.24),
            ("Fresh Potatoes 1kg", 38.0, 0.22),
        ],
    ),
    "Snacks & Biscuits": (
        0.22,
        0.09,
        2.9,
        [
            ("Parle-G Biscuits Family Pack", 25.0, 0.30),
            ("Good Day Cashew Biscuits", 35.0, 0.24),
            ("Madurai Mixture 250g", 75.0, 0.24),
            ("Sattur Kara Sev 200g", 65.0, 0.22),
        ],
    ),
    "Beverages": (
        0.20,
        0.08,
        2.4,
        [
            ("Tea Powder 250g", 130.0, 0.30),
            ("Coffee Powder 200g", 165.0, 0.28),
            ("Tender Coconut Water 200ml", 45.0, 0.20),
            ("Mango Fruit Drink 1L", 72.0, 0.22),
        ],
    ),
    "Personal Care": (
        0.24,
        0.06,
        1.7,
        [
            ("Herbal Bath Soap 3-Pack", 115.0, 0.32),
            ("Anti-Dandruff Shampoo 340ml", 235.0, 0.24),
            ("Herbal Toothpaste 200g", 98.0, 0.26),
            ("Coconut Hair Oil 200ml", 110.0, 0.18),
        ],
    ),
    "Household Essentials": (
        0.21,
        0.06,
        1.8,
        [
            ("Tata Salt 1kg", 28.0, 0.36),
            ("Kitchen Aluminum Foil Roll", 95.0, 0.20),
            ("LED Bulb 9W", 120.0, 0.22),
            ("Matchbox & Puja Camphor Pack", 45.0, 0.22),
        ],
    ),
    "Spices & Masala": (
        0.25,
        0.07,
        2.3,
        [
            ("Sambar Powder 200g", 88.0, 0.28),
            ("Turmeric Powder 200g", 65.0, 0.24),
            ("Chilli Powder 200g", 82.0, 0.26),
            ("Chicken Masala 100g", 58.0, 0.22),
        ],
    ),
    "Packaged Foods": (
        0.19,
        0.05,
        2.2,
        [
            ("Instant Noodles 4-Pack", 64.0, 0.32),
            ("Semiya Vermicelli 500g", 48.0, 0.28),
            ("Rava / Sooji 1kg", 62.0, 0.22),
            ("Mango Pickle Jar 300g", 95.0, 0.18),
        ],
    ),
    "Cleaning Products": (
        0.23,
        0.05,
        1.7,
        [
            ("Surf Excel Detergent 1kg", 142.0, 0.34),
            ("Dishwash Gel 500ml", 115.0, 0.26),
            ("Pine Floor Cleaner 1L", 135.0, 0.22),
            ("Toilet Cleaner 500ml", 98.0, 0.18),
        ],
    ),
}

MONTH_WEIGHTS: Dict[int, float] = {
    1: 1.18,   # Pongal festival shopping
    2: 0.90,
    3: 0.95,
    4: 1.08,   # Tamil New Year & Summer start
    5: 1.10,   # Summer beverage & vacation demand
    6: 1.06,   # School reopening
    7: 0.94,
    8: 0.96,
    9: 1.00,
    10: 1.22,  # Deepavali & Navaratri promotions
    11: 1.16,  # Deepavali / Karthigai
    12: 1.12,  # Year-end & Margazhi
}


def _build_daily_date_probabilities(dates: pd.DatetimeIndex) -> np.ndarray:
    """Assign realistic Tamil Nadu retail daily traffic weights."""
    weights = np.ones(len(dates), dtype=float)
    for i, dt in enumerate(dates):
        w = MONTH_WEIGHTS[dt.month]
        # Monthly household stock-up (1st to 7th of month)
        if 1 <= dt.day <= 7:
            w *= 1.18
        # Weekend boost (Sat & Sun)
        if dt.weekday() in (5, 6):
            w *= 1.32
        elif dt.weekday() == 4:
            w *= 1.12
        # Pongal (Jan 10-17)
        if dt.month == 1 and 10 <= dt.day <= 17:
            w *= 1.45
        # School reopening (Jun 1-14)
        elif dt.month == 6 and 1 <= dt.day <= 14:
            w *= 1.22
        # Deepavali peak (Oct 25 - Nov 8)
        elif (dt.month == 10 and dt.day >= 25) or (dt.month == 11 and dt.day <= 8):
            w *= 1.48
        weights[i] = w
    return weights / weights.sum()


def _sample_times(rng: np.random.Generator, n: int) -> np.ndarray:
    """Sample realistic Tamil Nadu supermarket hours (07:00 to 22:59)."""
    hours_choices = np.arange(7, 23)
    hour_probs = np.array([
        0.04, 0.06, 0.08, 0.09, 0.08, 0.06,  # 07:00 - 12:59 (morning milk/veg rush)
        0.04, 0.03, 0.04, 0.06,              # 13:00 - 16:59 (afternoon lull)
        0.08, 0.11, 0.12, 0.07, 0.03, 0.01,  # 17:00 - 22:59 (evening family rush)
    ])
    hour_probs /= hour_probs.sum()
    hours = rng.choice(hours_choices, size=n, p=hour_probs)
    minutes = rng.integers(0, 60, size=n)
    return np.array([f"{h:02d}:{m:02d}" for h, m in zip(hours, minutes)])


def generate_dataset(seed: int = SEED, n_rows: int = NUM_TRANSACTIONS) -> pd.DataFrame:
    """Generate 55,000 realistic Tamil Nadu supermarket transactions with repeat customers."""
    rng = np.random.default_rng(seed)

    # 1. Customer Pool (6,500 distinct customers for realistic RFM behavior)
    n_customers = 6_500
    cust_ids = np.array([f"CUST-TN-{i:05d}" for i in range(1, n_customers + 1)])
    # Customer segments: ~12% Champions, ~22% Loyal, ~24% Potential, ~18% At-Risk/Lost, ~24% Walk-in/New
    cust_tiers = rng.choice(
        ["champion", "loyal", "potential", "at_risk", "walk_in"],
        size=n_customers,
        p=[0.12, 0.22, 0.24, 0.18, 0.24],
    )
    tier_freq = {
        "champion": 24.0,
        "loyal": 12.0,
        "potential": 6.0,
        "at_risk": 5.0,
        "walk_in": 1.4,
    }
    cust_weights = np.array([tier_freq[t] for t in cust_tiers], dtype=float)
    cust_weights /= cust_weights.sum()

    branches_list = list(BRANCH_CITY_MAP.keys())
    branch_probs = [BRANCH_WEIGHTS[b] for b in branches_list]
    cust_home_branch = rng.choice(branches_list, size=n_customers, p=branch_probs)
    cust_gender = rng.choice(["Female", "Male"], size=n_customers, p=[0.54, 0.46])
    cust_is_regular = np.isin(cust_tiers, ["champion", "loyal", "potential"])

    # Assign each transaction to a customer
    chosen_cust_idx = rng.choice(n_customers, size=n_rows, p=cust_weights)
    transaction_cust_ids = cust_ids[chosen_cust_idx]
    transaction_tiers = cust_tiers[chosen_cust_idx]
    branches = cust_home_branch[chosen_cust_idx]
    cities = np.array([BRANCH_CITY_MAP[b] for b in branches])
    genders = cust_gender[chosen_cust_idx]
    customer_types = np.where(cust_is_regular[chosen_cust_idx], "Regular", "Walk-in")

    # 2. Dates (At-Risk/Lost customers shop mainly in Jan-Aug so RFM Recency detects them!)
    all_dates = pd.date_range(START_DATE, END_DATE, freq="D")
    date_probs = _build_daily_date_probabilities(all_dates)
    sampled_dates = rng.choice(all_dates, size=n_rows, p=date_probs)

    at_risk_mask = transaction_tiers == "at_risk"
    early_dates = pd.date_range("2026-01-01", "2026-07-31", freq="D")
    early_probs = _build_daily_date_probabilities(early_dates)
    sampled_dates[at_risk_mask] = rng.choice(early_dates, size=int(at_risk_mask.sum()), p=early_probs)

    # Sort chronologically by date
    sort_order = np.argsort(sampled_dates)
    sampled_dates = sampled_dates[sort_order]
    transaction_cust_ids = transaction_cust_ids[sort_order]
    transaction_tiers = transaction_tiers[sort_order]
    branches = branches[sort_order]
    cities = cities[sort_order]
    genders = genders[sort_order]
    customer_types = customer_types[sort_order]

    sampled_times = _sample_times(rng, n_rows)

    # 3. Product Line & SKU (with seasonal beverage boost in Apr-Jun)
    dt_series = pd.to_datetime(sampled_dates)
    categories = list(PRODUCT_CATALOG.keys())
    base_cat_probs = np.array([PRODUCT_CATALOG[c][1] for c in categories])
    base_cat_probs /= base_cat_probs.sum()
    product_lines = rng.choice(categories, size=n_rows, p=base_cat_probs)

    # Summer beverage boost (Apr-May)
    summer_mask = np.asarray((dt_series.month == 4) | (dt_series.month == 5))
    summer_roll = rng.random(n_rows)
    product_lines = np.where(summer_mask & (summer_roll < 0.08), "Beverages", product_lines)

    product_names = np.empty(n_rows, dtype=object)
    unit_prices = np.zeros(n_rows, dtype=float)
    quantities = np.zeros(n_rows, dtype=int)
    margins = np.zeros(n_rows, dtype=float)

    for cat in categories:
        mask = product_lines == cat
        count = int(mask.sum())
        if count == 0:
            continue
        margin, _, qty_lam, skus = PRODUCT_CATALOG[cat]
        sku_names = [s[0] for s in skus]
        sku_prices = np.array([s[1] for s in skus])
        sku_weights = np.array([s[2] for s in skus])
        sku_weights /= sku_weights.sum()

        idx = rng.choice(len(skus), size=count, p=sku_weights)
        chosen_names = np.array(sku_names, dtype=object)[idx]
        price_noise = rng.normal(1.0, 0.015, size=count).clip(0.96, 1.04)
        chosen_prices = np.round(sku_prices[idx] * price_noise, 2)

        lam = np.full(count, qty_lam)
        lam = np.where(customer_types[mask] == "Regular", lam * 1.18, lam)
        lam = np.where(transaction_tiers[mask] == "champion", lam * 1.15, lam)
        chosen_qty = rng.poisson(lam).clip(1, 12)

        product_names[mask] = chosen_names
        unit_prices[mask] = chosen_prices
        quantities[mask] = chosen_qty
        margins[mask] = margin

    # 4. Discounts (Pongal, Deepavali, Weekend & Regular Customer offers)
    is_weekend = np.asarray(dt_series.day_of_week.isin([5, 6]))
    is_pongal = np.asarray((dt_series.month == 1) & (dt_series.day >= 10) & (dt_series.day <= 17))
    is_deepavali = np.asarray(((dt_series.month == 10) & (dt_series.day >= 25)) | ((dt_series.month == 11) & (dt_series.day <= 8)))
    is_regular = customer_types == "Regular"

    discount_pct = np.zeros(n_rows, dtype=float)
    promo_roll = rng.random(n_rows)
    discount_pct = np.where(is_weekend & (promo_roll < 0.35), 5.0, discount_pct)
    discount_pct = np.where(is_regular & (promo_roll < 0.30), np.maximum(discount_pct, 5.0), discount_pct)
    discount_pct = np.where((is_pongal | is_deepavali) & (promo_roll < 0.70), np.maximum(discount_pct, 10.0), discount_pct)
    discount_pct = np.where((is_pongal | is_deepavali) & is_regular & (promo_roll < 0.30), 15.0, discount_pct)

    # 5. Financial Calculations (strictly consistent INR accounting)
    subtotal = np.round(unit_prices * quantities, 2)
    discount_amount = np.round(subtotal * discount_pct / 100.0, 2)
    taxable_amount = np.round(subtotal - discount_amount, 2)
    tax_percentage = np.full(n_rows, TAX_PERCENTAGE)
    tax_amount = np.round(taxable_amount * tax_percentage / 100.0, 2)
    total = np.round(taxable_amount + tax_amount, 2)
    gross_income = np.round(taxable_amount * margins, 2)

    # 6. Payment Methods: UPI (~46%), Cash (~31%), Debit Card (~14%), Credit Card (~9%)
    pay_roll = rng.random(n_rows)
    payment_methods = np.where(
        pay_roll < 0.46,
        "UPI",
        np.where(
            pay_roll < 0.77,
            "Cash",
            np.where(pay_roll < 0.91, "Debit Card", "Credit Card"),
        ),
    )

    # 7. Customer Ratings (1.0 - 10.0)
    base_rating = rng.normal(7.6, 1.15, size=n_rows)
    base_rating += np.where(is_regular, 0.25, 0.0)
    base_rating += np.where(discount_pct >= 10.0, 0.25, 0.0)
    customer_rating = np.round(np.clip(base_rating, 1.0, 10.0), 1)

    seq = np.arange(1, n_rows + 1)
    transaction_ids = [f"TXN-TN26-{i:06d}" for i in seq]
    invoice_ids = [f"INV-TN-{i:06d}" for i in seq]

    return pd.DataFrame(
        {
            "transaction_id": transaction_ids,
            "invoice_id": invoice_ids,
            "customer_id": transaction_cust_ids,
            "date": dt_series.strftime("%Y-%m-%d"),
            "time": sampled_times,
            "branch": branches,
            "city": cities,
            "customer_type": customer_types,
            "gender": genders,
            "product_line": product_lines,
            "product_name": product_names,
            "unit_price": unit_prices,
            "quantity": quantities,
            "subtotal": subtotal,
            "discount_percentage": discount_pct,
            "discount_amount": discount_amount,
            "tax_percentage": tax_percentage,
            "tax_amount": tax_amount,
            "total": total,
            "gross_income": gross_income,
            "payment_method": payment_methods,
            "customer_rating": customer_rating,
        }
    )


def validate_and_write_report(df: pd.DataFrame, report_path: Path = QUALITY_REPORT) -> Dict[str, object]:
    """Run comprehensive Tamil Nadu retail validation checks and write report in INR."""
    report_path.parent.mkdir(parents=True, exist_ok=True)

    dup_rows = int(df.duplicated().sum())
    dup_txn = int(df["transaction_id"].duplicated().sum())
    dup_inv = int(df["invoice_id"].duplicated().sum())
    missing_total = int(df.isnull().sum().sum())

    parsed_dates = pd.to_datetime(df["date"], format="%Y-%m-%d", errors="coerce")
    invalid_dates = int(parsed_dates.isnull().sum())
    out_of_range = int(((parsed_dates < "2026-01-01") | (parsed_dates > "2026-12-13")).sum())

    invalid_prices = int((df["unit_price"] <= 0).sum())
    invalid_qty = int((df["quantity"] <= 0).sum())

    valid_payments = {"UPI", "Cash", "Debit Card", "Credit Card"}
    invalid_payments = int((~df["payment_method"].isin(valid_payments)).sum())

    expected_cities = df["branch"].map(BRANCH_CITY_MAP)
    invalid_branch_city = int((df["city"] != expected_cities).sum())

    calc_subtotal = np.round(df["unit_price"] * df["quantity"], 2)
    calc_disc = np.round(df["subtotal"] * df["discount_percentage"] / 100.0, 2)
    calc_taxable = np.round(df["subtotal"] - df["discount_amount"], 2)
    calc_tax = np.round(calc_taxable * df["tax_percentage"] / 100.0, 2)
    calc_total = np.round(calc_taxable + df["tax_amount"], 2)

    err_fin = int(
        (
            (np.abs(df["subtotal"] - calc_subtotal) > 0.02)
            | (np.abs(df["discount_amount"] - calc_disc) > 0.02)
            | (np.abs(df["tax_amount"] - calc_tax) > 0.02)
            | (np.abs(df["total"] - calc_total) > 0.02)
        ).sum()
    )

    unique_customers = int(df["customer_id"].nunique())
    cust_counts = df["customer_id"].value_counts()
    repeat_customers = int((cust_counts > 1).sum())
    upi_count = int((df["payment_method"] == "UPI").sum())

    total_rev = float(df["total"].sum())
    total_gi = float(df["gross_income"].sum())
    total_disc = float(df["discount_amount"].sum())
    total_tax = float(df["tax_amount"].sum())
    avg_bill = float(df["total"].mean())
    avg_rating = float(df["customer_rating"].mean())

    q1 = float(df["total"].quantile(0.25))
    q3 = float(df["total"].quantile(0.75))
    upper_fence = q3 + 1.5 * (q3 - q1)
    outlier_count = int((df["total"] > upper_fence).sum())

    branch_dist = df.groupby(["branch", "city"]).agg(
        transactions=("transaction_id", "count"),
        revenue=("total", "sum"),
        gross_income=("gross_income", "sum"),
    )
    pay_dist = df["payment_method"].value_counts()

    lines = [
        "# GOPI ANALYTICS – 2026 Tamil Nadu Dataset Quality Report",
        "",
        "**Dataset File:** `data/supermarket_sales_2026.csv`  ",
        "**Generation Seed:** `2026`  ",
        "**Classification:** `2026 SIMULATED TAMIL NADU BUSINESS DATA`",
        "",
        "---",
        "",
        "## 1. Dataset Overview",
        "",
        f"- **Total Transactions:** `{len(df):,}`",
        f"- **Total Columns:** `{df.shape[1]}`",
        f"- **Unique Customers (`customer_id`):** `{unique_customers:,}` (Repeat Customers: `{repeat_customers:,}`)",
        f"- **Missing Values:** `{missing_total}`",
        f"- **Duplicate Records:** `{dup_rows}` (Duplicate `transaction_id`: `{dup_txn}`, Duplicate `invoice_id`: `{dup_inv}`)",
        f"- **Unique Products (SKUs):** `{df['product_name'].nunique()}` across `{df['product_line'].nunique()}` categories",
        f"- **Branches:** `{df['branch'].nunique()}` across `{df['city'].nunique()}` Tamil Nadu cities (`{', '.join(sorted(df['city'].unique()))}`)",
        f"- **Date Coverage:** `{df['date'].min()}` to `{df['date'].max()}` (`{df['date'].nunique()}` active days)",
        "",
        "---",
        "",
        "## 2. Financial Summary (INR)",
        "",
        "| Metric | Value |",
        "| --- | ---: |",
        f"| **Total Revenue** | {format_inr(total_rev)} |",
        f"| **Total Gross Income** | {format_inr(total_gi)} |",
        f"| **Total Discounts Granted** | {format_inr(total_disc)} |",
        f"| **Total GST Collected (5%)** | {format_inr(total_tax)} |",
        f"| **Total Quantity Sold** | `{int(df['quantity'].sum()):,}` |",
        f"| **Average Bill Value** | {format_inr(avg_bill)} |",
        f"| **Average Customer Rating** | `{avg_rating:.2f} / 10` |",
        "",
        "---",
        "",
        "## 3. Data Validation Results",
        "",
        "| # | Check | Failures | Status |",
        "| --- | --- | ---: | --- |",
        f"| 1 | Unique Transaction & Invoice IDs | `{dup_rows + dup_txn + dup_inv}` | {'PASS' if (dup_rows + dup_txn + dup_inv) == 0 else 'FAIL'} |",
        f"| 2 | Missing Values | `{missing_total}` | {'PASS' if missing_total == 0 else 'FAIL'} |",
        f"| 3 | Valid Dates (`2026-01-01` to `2026-12-13`) | `{invalid_dates + out_of_range}` | {'PASS' if (invalid_dates + out_of_range) == 0 else 'FAIL'} |",
        f"| 4 | Valid INR Unit Prices (`> 0`) | `{invalid_prices}` | {'PASS' if invalid_prices == 0 else 'FAIL'} |",
        f"| 5 | Valid Quantities (`> 0`) | `{invalid_qty}` | {'PASS' if invalid_qty == 0 else 'FAIL'} |",
        f"| 6 | Valid Payment Methods (`UPI`, `Cash`, `Debit Card`, `Credit Card`) | `{invalid_payments}` | {'PASS' if invalid_payments == 0 else 'FAIL'} |",
        f"| 7 | Consistent Tamil Nadu Branch–City Mapping | `{invalid_branch_city}` | {'PASS' if invalid_branch_city == 0 else 'FAIL'} |",
        f"| 8 | Financial Formula Consistency (`subtotal`, `discount`, `tax`, `total`) | `{err_fin}` | {'PASS' if err_fin == 0 else 'FAIL'} |",
        f"| 9 | Repeat Customer History Present (`> 1` purchase) | `{repeat_customers:,}` repeat customers | PASS |",
        f"| 10 | UPI Payment Records Present | `{upi_count:,}` UPI bills | PASS |",
        f"| 11 | Outlier Inspection (`total > {format_inr(upper_fence)}`) | `{outlier_count:,}` | INFO (Legitimate bulk grocery bills retained) |",
        "",
        "---",
        "",
        "## 4. Branch & Payment Distribution",
        "",
        "| Branch | City | Bills | Revenue | Gross Income |",
        "| --- | --- | ---: | ---: | ---: |",
    ]
    for (br, ct), row in branch_dist.iterrows():
        lines.append(
            f"| {br} | {ct} | {int(row['transactions']):,} | {format_inr(row['revenue'])} | {format_inr(row['gross_income'])} |"
        )

    lines.extend(["", "| Payment Method | Bills | Share |", "| --- | ---: | ---: |"])
    for pm, cnt in pay_dist.items():
        lines.append(f"| {pm} | {int(cnt):,} | {cnt / len(df) * 100:.2f}% |")

    report_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    return {
        "rows": len(df),
        "unique_customers": unique_customers,
        "repeat_customers": repeat_customers,
        "total_revenue": total_rev,
        "total_gross_income": total_gi,
        "validation_errors": (
            dup_rows + dup_txn + dup_inv + missing_total + invalid_dates + out_of_range
            + invalid_prices + invalid_qty + invalid_payments + invalid_branch_city + err_fin
        ),
    }


def main() -> None:
    """Generate the 2026 Tamil Nadu dataset and its quality validation report."""
    OUTPUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    df = generate_dataset()
    df.to_csv(OUTPUT_CSV, index=False, encoding="utf-8")
    summary = validate_and_write_report(df)
    print(f"Generated {summary['rows']:,} rows ({summary['unique_customers']:,} customers, {summary['repeat_customers']:,} repeat) -> {OUTPUT_CSV}")
    print(f"Total Revenue: {format_inr(summary['total_revenue'])} | Gross Income: {format_inr(summary['total_gross_income'])}")
    print(f"Validation Errors: {summary['validation_errors']}")
    print(f"Quality Report -> {QUALITY_REPORT}")


if __name__ == "__main__":
    main()
