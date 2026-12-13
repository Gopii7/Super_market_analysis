"""Page 1: Overview Dashboard for GOPI ANALYTICS."""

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

_, _, filtered_df = setup_page("Overview", "📊")

render_page_header(
    "Executive Overview",
    "Daily & monthly sales, gross profit, bills, average bill value, and Tamil Nadu city performance",
    badge="Page 1 • Overview",
)

if filtered_df.empty:
    render_empty_state()
    render_footer()
    st.stop()

kpis = compute_kpis(filtered_df)

r1c1, r1c2, r1c3 = st.columns(3)
with r1c1:
    render_kpi_card("Total Revenue", format_inr(kpis["total_revenue"]), f"Top City: {kpis['top_city']}", "cyan")
with r1c2:
    render_kpi_card("Gross Profit (Gross Income)", format_inr(kpis["total_gross_income"]), f"Gross Margin: {format_pct(kpis['avg_gross_margin_pct'])}", "gold")
with r1c3:
    render_kpi_card("Total Bills", format_qty(kpis["total_bills"]), f"Most Used: {kpis['top_payment_method']}", "emerald")

r2c1, r2c2, r2c3 = st.columns(3)
with r2c1:
    render_kpi_card("Quantity Sold", format_qty(kpis["total_quantity"]), f"Avg Basket: {kpis['avg_basket_size']:.2f} units/bill", "cyan")
with r2c2:
    render_kpi_card("Average Bill Value", format_inr(kpis["avg_bill_value"]), f"Top Branch: {kpis['top_branch']}", "gold")
with r2c3:
    render_kpi_card("Average Customer Rating", f"{kpis['avg_rating']:.2f} / 10", f"Top Category: {kpis['top_product_line']}", "emerald")

st.markdown('<div class="gopi-section-title">Sales Trends & Regional Performance</div>', unsafe_allow_html=True)

col1, col2 = st.columns((1.4, 1))
with col1:
    daily_df = daily_sales_trend(filtered_df)
    st.plotly_chart(
        line_area_chart(
            daily_df,
            x="date",
            y="revenue",
            rolling_col="rolling_7d_revenue",
            title="Daily Revenue Trend & 7-Day Moving Average (₹)",
            is_currency=True,
            height=380,
        ),
        width="stretch",
    )
with col2:
    monthly_df = monthly_sales_trend(filtered_df)
    st.plotly_chart(
        bar_chart(monthly_df, x="month_name", y="revenue", title="Monthly Revenue (₹)", is_currency=True, height=380),
        width="stretch",
    )

col3, col4 = st.columns(2)
with col3:
    city_df = agg_by_dimension(filtered_df, "city")
    st.plotly_chart(
        bar_chart(city_df, x="city", y="revenue", title="City Performance (₹)", is_currency=True, height=360),
        width="stretch",
    )
with col4:
    branch_df = agg_by_dimension(filtered_df, "branch")
    st.plotly_chart(
        bar_chart(branch_df, x="branch", y="revenue", title="Branch Performance (₹)", is_currency=True, height=360),
        width="stretch",
    )

col5, col6 = st.columns((1.3, 1))
with col5:
    prod_df = agg_by_dimension(filtered_df, "product_line")
    st.plotly_chart(
        bar_chart(
            prod_df,
            x="product_line",
            y="revenue",
            title="Category Revenue Contribution (₹)",
            horizontal=True,
            is_currency=True,
            height=410,
        ),
        width="stretch",
    )
with col6:
    pay_df = agg_by_dimension(filtered_df, "payment_method")
    st.plotly_chart(
        donut_chart(pay_df, names="payment_method", values="revenue", title="Payment Method Revenue Share (₹)", is_currency=True, height=410),
        width="stretch",
    )

render_footer()
