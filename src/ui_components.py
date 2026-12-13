"""Shared UI components, CSS loader, and global sidebar filters for GOPI ANALYTICS."""

from pathlib import Path
from typing import Tuple

import pandas as pd
import streamlit as st

from src.data_cleaner import clean_sales_data
from src.data_loader import load_dataset
from src.formatters import format_qty

CSS_PATH = Path(__file__).resolve().parent.parent / "assets" / "css" / "style.css"


def load_custom_css() -> None:
    """Inject custom enterprise dark-navy CSS into the Streamlit app."""
    if CSS_PATH.exists():
        css = CSS_PATH.read_text(encoding="utf-8")
        st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


def _reset_filters(df: pd.DataFrame) -> None:
    """Reset all global filters back to full dataset defaults."""
    min_date = df["date"].min().date()
    max_date = df["date"].max().date()
    st.session_state["filter_date_range"] = (min_date, max_date)
    st.session_state["filter_cities"] = sorted(df["city"].unique().tolist())
    st.session_state["filter_branches"] = sorted(df["branch"].unique().tolist())
    st.session_state["filter_products"] = sorted(df["product_line"].unique().tolist())
    st.session_state["filter_customers"] = sorted(df["customer_type"].unique().tolist())
    st.session_state["filter_genders"] = sorted(df["gender"].unique().tolist())
    st.session_state["filter_payments"] = sorted(df["payment_method"].unique().tolist())


def _init_filter_state(df: pd.DataFrame) -> None:
    """Initialize global filter keys in session_state if missing."""
    min_date = df["date"].min().date()
    max_date = df["date"].max().date()
    defaults = {
        "filter_date_range": (min_date, max_date),
        "filter_cities": sorted(df["city"].unique().tolist()),
        "filter_branches": sorted(df["branch"].unique().tolist()),
        "filter_products": sorted(df["product_line"].unique().tolist()),
        "filter_customers": sorted(df["customer_type"].unique().tolist()),
        "filter_genders": sorted(df["gender"].unique().tolist()),
        "filter_payments": sorted(df["payment_method"].unique().tolist()),
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val


def render_global_sidebar(df: pd.DataFrame) -> pd.DataFrame:
    """Render the GOPI ANALYTICS Tamil Nadu sidebar and global filters."""
    _init_filter_state(df)

    with st.sidebar:
        st.markdown(
            """
            <div class="gopi-sidebar-brand">
                <p class="brand-title">GOPI ANALYTICS</p>
                <p class="brand-sub">Smart Supermarket Business Intelligence</p>
            </div>
            <div style="background:rgba(0,212,255,0.12);border:1px solid rgba(0,212,255,0.35);
                border-radius:8px;padding:6px 10px;font-size:0.70rem;font-weight:700;
                color:#00D4FF;text-align:center;letter-spacing:0.04em;margin-bottom:10px;">
                2026 SIMULATED TAMIL NADU DATA
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown("### Global Filters")

        min_date = df["date"].min().date()
        max_date = df["date"].max().date()

        date_val = st.date_input(
            "Date Range",
            min_value=min_date,
            max_value=max_date,
            key="filter_date_range",
        )

        cities = st.multiselect("City (Tamil Nadu)", options=sorted(df["city"].unique().tolist()), key="filter_cities")
        branches = st.multiselect("Branch", options=sorted(df["branch"].unique().tolist()), key="filter_branches")
        products = st.multiselect("Product Category", options=sorted(df["product_line"].unique().tolist()), key="filter_products")
        customer_types = st.multiselect("Customer Type", options=sorted(df["customer_type"].unique().tolist()), key="filter_customers")
        genders = st.multiselect("Gender", options=sorted(df["gender"].unique().tolist()), key="filter_genders")
        payments = st.multiselect("Payment Method", options=sorted(df["payment_method"].unique().tolist()), key="filter_payments")

        st.button("Reset Filters", on_click=_reset_filters, args=(df,), width="stretch")

    if isinstance(date_val, (tuple, list)) and len(date_val) == 2:
        start_date, end_date = pd.Timestamp(date_val[0]), pd.Timestamp(date_val[1])
    elif isinstance(date_val, (tuple, list)) and len(date_val) == 1:
        start_date = end_date = pd.Timestamp(date_val[0])
    else:
        start_date = end_date = pd.Timestamp(date_val)

    mask = (
        (df["date"] >= start_date)
        & (df["date"] <= end_date)
        & (df["city"].isin(cities))
        & (df["branch"].isin(branches))
        & (df["product_line"].isin(products))
        & (df["customer_type"].isin(customer_types))
        & (df["gender"].isin(genders))
        & (df["payment_method"].isin(payments))
    )
    filtered = df.loc[mask].copy()

    with st.sidebar:
        st.markdown("---")
        st.caption(f"Showing **{format_qty(len(filtered))}** of **{format_qty(len(df))}** bills")
        st.caption("Creator: **Gopi** | Tamil Nadu, India")

    return filtered


def setup_page(page_title: str, page_icon: str = "📊") -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Configure page, inject CSS, load 2026 Tamil Nadu dataset, and render sidebar filters."""
    st.set_page_config(
        page_title=f"{page_title} | GOPI ANALYTICS",
        page_icon=page_icon,
        layout="wide",
        initial_sidebar_state="expanded",
    )
    load_custom_css()

    try:
        with st.spinner("Loading Tamil Nadu supermarket analytics..."):
            raw_df = load_dataset()
            clean_df = clean_sales_data(raw_df)
    except Exception as exc:
        st.error(f"Failed to load dataset: {exc}")
        st.stop()

    filtered_df = render_global_sidebar(clean_df)
    return raw_df, clean_df, filtered_df


def render_page_header(title: str, subtitle: str, badge: str = "GOPI BI") -> None:
    """Render the styled dark-navy page header banner."""
    st.markdown(
        f"""
        <div class="gopi-page-header">
            <div>
                <h1>{title}</h1>
                <p>{subtitle}</p>
            </div>
            <div style="display:flex;gap:8px;flex-wrap:wrap;align-items:center;">
                <span class="gopi-badge" style="background:rgba(0,212,255,0.14);color:#00D4FF;border-color:rgba(0,212,255,0.38);">2026 SIMULATED DATA</span>
                <span class="gopi-badge">{badge}</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_card(label: str, value: str, sub: str = "", variant: str = "cyan") -> None:
    """Render a white/light-grey executive KPI card."""
    variant_cls = variant if variant in {"cyan", "gold", "emerald"} else "cyan"
    st.markdown(
        f"""
        <div class="gopi-kpi-card {variant_cls}">
            <div class="gopi-kpi-label">{label}</div>
            <div class="gopi-kpi-value">{value}</div>
            <div class="gopi-kpi-sub">{sub}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_empty_state(message: str = "No transactions match the selected filter combination.") -> None:
    """Render a clear, non-crashing empty-data alert."""
    st.markdown(
        f"""
        <div class="gopi-empty-state">
            <strong>No Matching Records</strong><br/>
            {message}<br/>
            <small>Use the <b>Reset Filters</b> button in the sidebar to restore all records.</small>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_footer() -> None:
    """Render the branded GOPI ANALYTICS footer."""
    st.markdown(
        """
        <div class="gopi-footer">
            <span><strong>GOPI ANALYTICS</strong> | Smart Supermarket Business Intelligence (Tamil Nadu, India)</span>
            <span>Creator: <strong>Gopi</strong> &bull; 2026 Simulated Tamil Nadu Supermarket Dataset</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
