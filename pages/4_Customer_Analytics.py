"""Page 4: Customer Analytics & RFM Segmentation for GOPI ANALYTICS."""

import plotly.express as px
import streamlit as st

from src.analytics import (
    agg_by_dimension,
    compute_kpis,
    compute_rfm_segments,
    customer_new_vs_returning_monthly,
)
from src.chart_utils import _apply_theme, bar_chart, donut_chart, grouped_bar_chart
from src.formatters import format_inr, format_pct, format_qty
from src.ui_components import (
    render_empty_state,
    render_footer,
    render_kpi_card,
    render_page_header,
    setup_page,
)

_, _, filtered_df = setup_page("Customer Analytics", "👥")

render_page_header(
    "Customer Analytics & RFM Segmentation",
    "Repeat customer behavior, retention rate, spending patterns, and RFM loyalty segments",
    badge="Page 4 • Customers",
)

if filtered_df.empty:
    render_empty_state()
    render_footer()
    st.stop()

kpis = compute_kpis(filtered_df)
rfm_df, seg_summary = compute_rfm_segments(filtered_df)
monthly_cust = customer_new_vs_returning_monthly(filtered_df)

# Customer KPIs
c1, c2, c3, c4 = st.columns(4)
with c1:
    render_kpi_card("Unique Customers", format_qty(kpis["unique_customers"]), f"Total Bills: {format_qty(kpis['total_bills'])}", "cyan")
with c2:
    render_kpi_card("Repeat Customers", format_qty(kpis["repeat_customers"]), f"New (1-bill): {format_qty(kpis['new_customers'])}", "emerald")
with c3:
    render_kpi_card("Customer Retention Rate", format_pct(kpis["retention_rate_pct"], 1), "Customers with 2+ visits", "gold")
with c4:
    render_kpi_card("Avg Customer Spending", format_inr(kpis["avg_customer_spending"]), f"Avg Basket: {kpis['avg_basket_size']:.2f} units | Rating: {kpis['avg_rating']:.2f}/10", "cyan")

# 1. RFM Customer Segmentation
st.markdown('<div class="gopi-section-title">RFM Customer Segmentation (Based on Actual Customer IDs & History)</div>', unsafe_allow_html=True)

col_rfm1, col_rfm2 = st.columns(2)
with col_rfm1:
    st.plotly_chart(
        bar_chart(
            seg_summary,
            x="segment",
            y="customers",
            title="Customer Count by RFM Segment",
            horizontal=True,
            text_format=",",
            height=380,
        ),
        width="stretch",
    )
with col_rfm2:
    st.plotly_chart(
        bar_chart(
            seg_summary,
            x="segment",
            y="total_revenue",
            title="Revenue Contribution by RFM Segment (₹)",
            horizontal=True,
            is_currency=True,
            height=380,
        ),
        width="stretch",
    )

with st.expander("How RFM Customer Segmentation Is Calculated", expanded=False):
    st.markdown(
        """
        Every customer (`customer_id`) is scored from **1 to 5** on three behavioral dimensions computed directly from their bill history:
        - **Recency (R):** Days since the customer's last purchase (fewer days = higher score `5`).
        - **Frequency (F):** Total number of bills (`transaction_id` count) for that customer.
        - **Monetary (M):** Total Indian Rupee spend (`total` sum) across all bills.

        **Segment Rules:**
        - **Champions:** `R ≥ 4`, `F ≥ 4`, `M ≥ 4` (frequent, recent, high-spending regulars)
        - **Loyal Customers:** `F ≥ 4`, `R ≥ 3` (consistent repeat shoppers)
        - **Potential Loyalists:** `R ≥ 3`, `F ≥ 2` (recent repeat shoppers with growth potential)
        - **New Customers:** Single-visit shoppers (`Frequency = 1`) with recent activity (`R ≥ 3`)
        - **At Risk:** Previously frequent shoppers (`F ≥ 3`) who have not visited recently (`R ≤ 2`)
        - **Lost Customers:** Low frequency (`F < 3`) and inactive (`R ≤ 2`)
        """
    )

st.dataframe(
    seg_summary.rename(
        columns={
            "segment": "RFM Segment",
            "customers": "Customers",
            "customer_share_pct": "Share (%)",
            "avg_recency_days": "Avg Recency (Days)",
            "avg_frequency": "Avg Bills / Customer",
            "avg_monetary": "Avg Spend / Customer (₹)",
            "total_revenue": "Total Revenue (₹)",
        }
    ).style.format(
        {
            "Customers": "{:,}",
            "Share (%)": "{:.1f}%",
            "Avg Recency (Days)": "{:.1f}",
            "Avg Bills / Customer": "{:.2f}",
            "Avg Spend / Customer (₹)": "₹{:,.2f}",
            "Total Revenue (₹)": "₹{:,.2f}",
        }
    ),
    width="stretch",
    hide_index=True,
)

# 2. New vs Returning & Purchase Frequency
st.markdown('<div class="gopi-section-title">New vs Returning Customers & Purchase Frequency</div>', unsafe_allow_html=True)
col1, col2 = st.columns(2)
with col1:
    st.plotly_chart(
        grouped_bar_chart(
            monthly_cust,
            x="month_name",
            y="customers",
            color="status",
            title="Monthly Active Customers: New vs Returning",
            barmode="stack",
            height=370,
        ),
        width="stretch",
    )
with col2:
    freq_fig = px.histogram(
        rfm_df,
        x="frequency",
        nbins=25,
        color_discrete_sequence=["#00D4FF"],
    )
    freq_fig.update_xaxes(title="Bills per Customer")
    freq_fig.update_yaxes(title="Number of Customers")
    st.plotly_chart(
        _apply_theme(freq_fig, title="Customer Purchase Frequency Distribution", height=370),
        width="stretch",
    )

# 3. Customer Type, Gender, Categories & Payment Preferences
col3, col4 = st.columns(2)
with col3:
    ctype_df = agg_by_dimension(filtered_df, "customer_type")
    st.plotly_chart(
        donut_chart(ctype_df, names="customer_type", values="revenue", title="Regular vs Walk-in Revenue Share (₹)", is_currency=True, height=360),
        width="stretch",
    )
with col4:
    pay_cust = (
        filtered_df.groupby(["customer_type", "payment_method"], as_index=False)
        .agg(transactions=("transaction_id", "count"))
    )
    st.plotly_chart(
        grouped_bar_chart(
            pay_cust,
            x="payment_method",
            y="transactions",
            color="customer_type",
            title="Payment Preferences: Regular vs Walk-in",
            height=360,
        ),
        width="stretch",
    )

col5, col6 = st.columns(2)
with col5:
    pref_cat = (
        filtered_df.groupby(["product_line", "customer_type"], as_index=False)
        .agg(revenue=("total", "sum"))
        .sort_values("revenue", ascending=False)
    )
    st.plotly_chart(
        grouped_bar_chart(
            pref_cat,
            x="product_line",
            y="revenue",
            color="customer_type",
            title="Preferred Product Categories by Customer Type (₹)",
            is_currency=True,
            height=390,
        ),
        width="stretch",
    )
with col6:
    gender_df = agg_by_dimension(filtered_df, "gender")
    st.plotly_chart(
        bar_chart(
            gender_df,
            x="gender",
            y="avg_ticket",
            title="Average Bill Value by Gender (₹)",
            is_currency=True,
            height=390,
        ),
        width="stretch",
    )

render_footer()
