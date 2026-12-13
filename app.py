"""GOPI ANALYTICS – Smart Supermarket Business Intelligence (Tamil Nadu, India)."""

import streamlit as st

from src.analytics import (
    agg_by_dimension,
    compute_kpis,
    daily_sales_trend,
    monthly_sales_trend,
)
from src.chart_utils import bar_chart, donut_chart, line_area_chart
from src.formatters import format_inr, format_pct, format_qty
from src.ui_components import (
    render_empty_state,
    render_footer,
    render_kpi_card,
    render_page_header,
    setup_page,
)

_, clean_df, filtered_df = setup_page("Home", "🛒")

render_page_header(
    "GOPI ANALYTICS",
    "Smart Supermarket Business Intelligence — Tamil Nadu, India",
    badge="Store Command Center",
)

if filtered_df.empty:
    render_empty_state()
    render_footer()
    st.stop()

kpis = compute_kpis(filtered_df)

c1, c2, c3 = st.columns(3)
with c1:
    render_kpi_card(
        "Total Revenue",
        format_inr(kpis["total_revenue"]),
        f"Top City: {kpis['top_city']} ({kpis['top_branch']})",
        variant="cyan",
    )
with c2:
    render_kpi_card(
        "Gross Profit (Gross Income)",
        format_inr(kpis["total_gross_income"]),
        f"Gross Profit Margin: {format_pct(kpis['avg_gross_margin_pct'])}",
        variant="gold",
    )
with c3:
    render_kpi_card(
        "Total Bills",
        format_qty(kpis["total_bills"]),
        f"Top Payment: {kpis['top_payment_method']}",
        variant="emerald",
    )

c4, c5, c6 = st.columns(3)
with c4:
    render_kpi_card(
        "Average Bill Value",
        format_inr(kpis["avg_bill_value"]),
        f"Avg Basket Size: {kpis['avg_basket_size']:.2f} units/bill",
        variant="cyan",
    )
with c5:
    render_kpi_card(
        "Unique Customers",
        format_qty(kpis["unique_customers"]),
        f"Retention Rate: {format_pct(kpis['retention_rate_pct'], 1)}",
        variant="gold",
    )
with c6:
    render_kpi_card(
        "Average Customer Rating",
        f"{kpis['avg_rating']:.2f} / 10",
        f"Discounts Given: {format_inr(kpis['total_discounts'])}",
        variant="emerald",
    )

st.markdown('<div class="gopi-section-title">Tamil Nadu Supermarket Snapshot</div>', unsafe_allow_html=True)

col_left, col_right = st.columns((1.45, 1))
with col_left:
    daily_df = daily_sales_trend(filtered_df)
    st.plotly_chart(
        line_area_chart(
            daily_df,
            x="date",
            y="revenue",
            rolling_col="rolling_7d_revenue",
            title="Daily Sales & 7-Day Moving Average (₹)",
            is_currency=True,
            height=380,
        ),
        width="stretch",
    )

with col_right:
    monthly_df = monthly_sales_trend(filtered_df)
    st.plotly_chart(
        bar_chart(
            monthly_df,
            x="month_name",
            y="revenue",
            title="Monthly Sales (₹)",
            is_currency=True,
            height=380,
        ),
        width="stretch",
    )

col_a, col_b = st.columns(2)
with col_a:
    city_df = agg_by_dimension(filtered_df, "city")
    st.plotly_chart(
        bar_chart(
            city_df,
            x="city",
            y="revenue",
            title="City-Wise Revenue across Tamil Nadu (₹)",
            is_currency=True,
            height=370,
        ),
        width="stretch",
    )

with col_b:
    pay_df = agg_by_dimension(filtered_df, "payment_method")
    st.plotly_chart(
        donut_chart(
            pay_df,
            names="payment_method",
            values="transactions",
            title="Payment Method Share (UPI, Cash, Cards)",
            height=370,
        ),
        width="stretch",
    )

st.markdown(
    """
    <div class="gopi-info-card">
        <h3>Built for Tamil Nadu Supermarket Owners &amp; Retail Managers</h3>
        <p>Use the left sidebar to filter by Tamil Nadu city (Madurai, Sivakasi, Virudhunagar, Dindigul,
        Tirunelveli), branch, product category, or date range. Explore RFM customer segmentation, inventory
        demand velocity, festival sales trends, and validated revenue forecasts across all 8 pages.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

render_footer()
