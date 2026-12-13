"""Page 7: Data Explorer with Pagination & Quality Diagnostics for GOPI ANALYTICS."""

import math

import pandas as pd
import streamlit as st

from src.data_loader import get_dataset_health
from src.formatters import format_qty
from src.ui_components import (
    render_empty_state,
    render_footer,
    render_kpi_card,
    render_page_header,
    setup_page,
)

raw_df, clean_df, filtered_df = setup_page("Data Explorer", "🔍")

render_page_header(
    "Data Explorer & Quality Inspector",
    "Search, paginate, filter, inspect dataset statistics, and export custom CSV slices",
    badge="Page 7 • Data Explorer",
)

health = get_dataset_health(clean_df)
h1, h2, h3, h4 = st.columns(4)
with h1:
    render_kpi_card("Total Records", format_qty(health["rows"]), "2026 Tamil Nadu bills", "cyan")
with h2:
    render_kpi_card("Total Columns", format_qty(health["columns"]), "Normalized schema", "gold")
with h3:
    render_kpi_card("Missing Values", format_qty(health["missing_values_total"]), "Across all columns", "emerald")
with h4:
    render_kpi_card("Duplicate Records", format_qty(health["duplicate_records"]), "Exact duplicate rows", "cyan")

st.markdown('<div class="gopi-section-title">Search, Paginate & Export</div>', unsafe_allow_html=True)
search_query = st.text_input(
    "Search records (Transaction ID, Invoice ID, Customer ID, City, Branch, Product, Payment Method)",
    placeholder="e.g., CUST-TN-00010, Madurai, Ponni Rice, UPI...",
)

explorer_df = filtered_df.copy()
if search_query.strip():
    q = search_query.strip().lower()
    str_cols = [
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
    ]
    search_mask = pd.Series(False, index=explorer_df.index)
    for col in str_cols:
        if col in explorer_df.columns:
            search_mask = search_mask | explorer_df[col].astype(str).str.lower().str.contains(q, na=False)
    explorer_df = explorer_df.loc[search_mask]

total_matches = len(explorer_df)

col_ctrl1, col_ctrl2, col_ctrl3 = st.columns((1.2, 1.2, 1.6))
with col_ctrl1:
    page_size = st.selectbox("Rows per page", options=[25, 50, 100, 250], index=1)
with col_ctrl2:
    total_pages = max(1, math.ceil(total_matches / page_size))
    page_num = st.number_input("Page", min_value=1, max_value=total_pages, value=1, step=1)
with col_ctrl3:
    st.write("")
    csv_bytes = explorer_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label=f"Download Filtered CSV ({format_qty(total_matches)} rows)",
        data=csv_bytes,
        file_name="gopi_tamilnadu_supermarket_filtered.csv",
        mime="text/csv",
        width="stretch",
    )

if explorer_df.empty:
    render_empty_state("No records match your search query and sidebar filters.")
else:
    start_idx = (int(page_num) - 1) * int(page_size)
    end_idx = min(start_idx + int(page_size), total_matches)
    st.caption(
        f"Showing rows **{format_qty(start_idx + 1)}–{format_qty(end_idx)}** of **{format_qty(total_matches)}** matching records "
        f"(Page {int(page_num):,} of {total_pages:,})."
    )
    page_slice = explorer_df.iloc[start_idx:end_idx].copy()
    page_slice["date"] = page_slice["date"].dt.strftime("%d-%m-%Y")
    st.dataframe(page_slice, width="stretch", height=440, hide_index=True)

with st.expander("Column Schema & Data Types", expanded=False):
    st.dataframe(health["dtypes_df"], width="stretch", hide_index=True)

with st.expander("Dataset Summary Statistics (Numeric Columns)", expanded=False):
    st.dataframe(clean_df.select_dtypes(include="number").describe().T, width="stretch")

render_footer()
