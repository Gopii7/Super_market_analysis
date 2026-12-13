"""Page 6: Payment Analytics (UPI, Cash, Debit Card, Credit Card) for GOPI ANALYTICS."""

import plotly.express as px
import streamlit as st

from src.analytics import agg_by_dimension
from src.chart_utils import ACCENT_PALETTE, _apply_theme, bar_chart, donut_chart, grouped_bar_chart
from src.formatters import format_inr, format_qty
from src.ui_components import (
    render_empty_state,
    render_footer,
    render_kpi_card,
    render_page_header,
    setup_page,
)

_, _, filtered_df = setup_page("Payment Analytics", "💳")

render_page_header(
    "Payment Analytics",
    "UPI, Cash, Debit Card, and Credit Card transaction volume, revenue, and city trends",
    badge="Page 6 • Payments",
)

if filtered_df.empty:
    render_empty_state()
    render_footer()
    st.stop()

pay_df = agg_by_dimension(filtered_df, "payment_method")


def _get_method_stats(method_name: str):
    row = pay_df[pay_df["payment_method"] == method_name]
    if row.empty:
        return 0, 0.0, 0.0
    r = row.iloc[0]
    return int(r["transactions"]), float(r["revenue"]), float(r["avg_ticket"])


upi_cnt, upi_rev, upi_avg = _get_method_stats("UPI")
cash_cnt, cash_rev, cash_avg = _get_method_stats("Cash")
dc_cnt, dc_rev, dc_avg = _get_method_stats("Debit Card")
cc_cnt, cc_rev, cc_avg = _get_method_stats("Credit Card")

c1, c2, c3, c4 = st.columns(4)
with c1:
    render_kpi_card("UPI Bills", format_qty(upi_cnt), f"{format_inr(upi_rev)} | Avg: {format_inr(upi_avg)}", "cyan")
with c2:
    render_kpi_card("Cash Bills", format_qty(cash_cnt), f"{format_inr(cash_rev)} | Avg: {format_inr(cash_avg)}", "gold")
with c3:
    render_kpi_card("Debit Card Bills", format_qty(dc_cnt), f"{format_inr(dc_rev)} | Avg: {format_inr(dc_avg)}", "emerald")
with c4:
    render_kpi_card("Credit Card Bills", format_qty(cc_cnt), f"{format_inr(cc_rev)} | Avg: {format_inr(cc_avg)}", "cyan")

col1, col2 = st.columns(2)
with col1:
    st.plotly_chart(
        donut_chart(
            pay_df,
            names="payment_method",
            values="transactions",
            title="Bill Share by Payment Method",
            height=360,
        ),
        width="stretch",
    )
with col2:
    st.plotly_chart(
        bar_chart(pay_df, x="payment_method", y="revenue", title="Revenue by Payment Method (₹)", is_currency=True, height=360),
        width="stretch",
    )

col3, col4 = st.columns(2)
with col3:
    pay_monthly = (
        filtered_df.groupby(["year_month", "month_name", "payment_method"], as_index=False)
        .agg(revenue=("total", "sum"))
        .sort_values("year_month")
    )
    trend_fig = px.line(
        pay_monthly,
        x="month_name",
        y="revenue",
        color="payment_method",
        markers=True,
        color_discrete_sequence=ACCENT_PALETTE,
    )
    trend_fig.update_xaxes(title="")
    trend_fig.update_yaxes(title="Monthly Revenue (₹)", tickprefix="₹")
    st.plotly_chart(
        _apply_theme(trend_fig, title="Monthly Payment Method Trends (₹)", height=370),
        width="stretch",
    )
with col4:
    pay_city = (
        filtered_df.groupby(["city", "payment_method"], as_index=False)
        .agg(revenue=("total", "sum"))
    )
    st.plotly_chart(
        grouped_bar_chart(
            pay_city,
            x="city",
            y="revenue",
            color="payment_method",
            title="Payment Method Revenue by Tamil Nadu City (₹)",
            is_currency=True,
            height=370,
        ),
        width="stretch",
    )

render_footer()
