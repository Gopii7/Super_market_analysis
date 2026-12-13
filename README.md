# GOPI ANALYTICS – Smart Supermarket Business Intelligence

### Retail Analytics, RFM Customer Segmentation & Forecasting for Small Supermarkets in Tamil Nadu, India

**GOPI ANALYTICS** is a business intelligence platform built with **Python, Pandas, NumPy, Streamlit, and Plotly** for small supermarket owners, grocery shop operators, and retail managers across **Tamil Nadu, India** (`Madurai`, `Sivakasi`, `Virudhunagar`, `Dindigul`, `Tirunelveli`).

> **Synthetic Data Disclosure:** The dataset (`data/supermarket_sales_2026.csv`) is **synthetically generated** using a reproducible Python simulation pipeline (`src/generate_2026_dataset.py`, fixed seed `2026`) for analytics, RFM segmentation, and forecasting demonstration purposes. It does not represent genuine real-world store records.

---

## Key Capabilities

- **Indian Rupee (₹) Formatting**: Consistent Indian numbering system (`₹1,25,000.00`, `₹1,72,36,447.12`) across every KPI card, Plotly chart axis/tooltip, table, and quality report via `src/formatters.py`.
- **5 Tamil Nadu Cities & 6 Branches**:
  - **Madurai**: `Madurai Main Branch`, `Madurai Anna Nagar Branch`
  - **Sivakasi**: `Sivakasi Main Branch`
  - **Virudhunagar**: `Virudhunagar Main Branch`
  - **Dindigul**: `Dindigul Main Branch`
  - **Tirunelveli**: `Tirunelveli Main Branch`
- **12 Indian Supermarket Categories**: Rice & Grains, Pulses & Dals, Edible Oils, Dairy Products, Fruits & Vegetables, Snacks & Biscuits, Beverages, Personal Care, Household Essentials, Spices & Masala, Packaged Foods, and Cleaning Products.
- **RFM Customer Segmentation**: Uses persistent `customer_id` history to classify customers into **Champions**, **Loyal Customers**, **Potential Loyalists**, **New Customers**, **At Risk**, and **Lost Customers**.
- **Small Business & Inventory Metrics**: Total Bills, Average Bill Value, Gross Profit vs Revenue, Best-Selling & Slow-Moving Products, and Estimated 30-Day Inventory Demand.
- **UPI & Digital Payment Analytics**: Tracks `UPI`, `Cash`, `Debit Card`, and `Credit Card` trends across cities and months.
- **Validated Sales Forecasting**: Chronological train/test split evaluating Trend + Day-of-Week OLS against a 7-day baseline using **MAE** and **RMSE**.

---

## Regenerating the 2026 Tamil Nadu Dataset

```powershell
.venv\Scripts\python.exe -m src.generate_2026_dataset
```

Outputs:
- `data/supermarket_sales_2026.csv` (`55,000` bills, `22` columns, UTF-8)
- `reports/dataset_quality_report.md` (11 automated validation checks)

---

## Installation & Execution (Windows)

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Open `http://localhost:8501` in your browser.

---

## Project Architecture

```text
Supermarket_analysis/
├── app.py                              # Main Streamlit entry point
├── pages/
│   ├── 1_Overview.py                   # Executive KPIs, revenue & Tamil Nadu cities
│   ├── 2_Sales_Analytics.py            # Daily/weekly/monthly sales, MoM growth & forecasting
│   ├── 3_Product_Analytics.py          # Best/slow-moving SKUs, margins & 30-day demand
│   ├── 4_Customer_Analytics.py         # RFM segmentation, retention & purchase frequency
│   ├── 5_Branch_Analytics.py           # Tamil Nadu branches, growth & category heatmap
│   ├── 6_Payment_Analytics.py          # UPI, Cash, Debit Card & Credit Card analytics
│   ├── 7_Data_Explorer.py              # Search, pagination, schema stats & CSV export
│   └── 8_About.py                      # Platform overview & synthetic data disclosure
├── src/
│   ├── formatters.py                   # Indian Rupee (₹) & Indian numbering utilities
│   ├── generate_2026_dataset.py        # Reproducible 55k-row Tamil Nadu generator
│   ├── data_loader.py                  # Safe CSV loading & schema validation
│   ├── data_cleaner.py                 # Cleaning & calendar/margin feature engineering
│   ├── analytics.py                    # KPIs, RFM segmentation & inventory velocity
│   ├── forecasting.py                  # Train/test split OLS vs baseline forecasting
│   ├── chart_utils.py                  # Enterprise Plotly BI charts in INR
│   └── ui_components.py                # Sidebar filters, KPI cards & dark-navy CSS
├── reports/
│   └── dataset_quality_report.md       # Automated validation report
├── assets/css/style.css                # Dark-navy BI theme
├── data/
│   └── supermarket_sales_2026.csv      # 2026 Tamil Nadu dataset (55,000 rows)
├── requirements.txt
├── .gitignore
└── LICENSE
```

---

## Creator

- **Creator:** **Gopi** — *GOPI ANALYTICS – Smart Supermarket Business Intelligence*
- **License:** MIT License ([LICENSE](LICENSE))
