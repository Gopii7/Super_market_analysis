"""Page 5: Tamil Nadu Branch & City Analytics for GOPI ANALYTICS."""

import plotly.express as px
import streamlit as st

from src.analytics import agg_by_dimension, branch_city_matrix
from src.chart_utils import ACCENT_PALETTE, _apply_theme, bar_chart, grouped_bar_chart, heatmap_chart
from src.formatters import format_inr, format_qty
from src.ui_components import (
    render_empty_state,
    render_footer,
    render_kpi_card,
    render_page_header,
    setup_page,
)

_, _, filtered_df = setup_page("Branch Analytics", "🏪")

render_page_header(
    "Tamil Nadu Branch & City Analytics",
    "Madurai, Sivakasi, Virudhunagar, Dindigul, and Tirunelveli store performance",
    badge="Page 5 • Branches & Cities",
)

if filtered_df.empty:
    render_empty_state()
    render_footer()
    st.stop()

matrix = branch_city_matrix(filtered_df)
city_df = agg_by_dimension(filtered_df, "city")

st.markdown('<div class="gopi-section-title">Top Performing Tamil Nadu Branches</div>', unsafe_allow_html=True)
cols = st.columns(min(len(matrix), 3) if not matrix.empty else 1)
variants = ["cyan", "gold", "emerald"]
for idx, row in matrix.head(3).iterrows():
    with cols[idx]:
        render_kpi_card(
            f"{row['branch']}",
            format_inr(row["revenue"]),
            f"Avg Bill: {format_inr(row['avg_bill_value'])} | Bills: {format_qty(row['transactions'])} | Rating: {row['avg_rating']:.2f}",
            variant=variants[idx % 3],
        )

col1, col2 = st.columns(2)
with col1:
    st.plotly_chart(
        bar_chart(matrix, x="branch", y="revenue", title="Branch-Wise Revenue (₹)", horizontal=True, is_currency=True, height=390),
        width="stretch",
    )
with col2:
    st.plotly_chart(
        bar_chart(city_df, x="city", y="revenue", title="City-Wise Revenue (₹)", horizontal=True, is_currency=True, height=390),
        width="stretch",
    )

col3, col4 = st.columns(2)
with col3:
    branch_monthly = (
        filtered_df.groupby(["year_month", "month_name", "branch"], as_index=False)
        .agg(revenue=("total", "sum"))
        .sort_values("year_month")
    )
    growth_fig = px.line(
        branch_monthly,
        x="month_name",
        y="revenue",
        color="branch",
        markers=True,
        color_discrete_sequence=ACCENT_PALETTE,
    )
    growth_fig.update_xaxes(title="")
    growth_fig.update_yaxes(title="Monthly Revenue (₹)", tickprefix="₹")
    st.plotly_chart(
        _apply_theme(growth_fig, title="Monthly Revenue Trend by Branch (₹)", height=390),
        width="stretch",
    )
with col4:
    st.plotly_chart(
        bar_chart(
            matrix,
            x="branch",
            y="avg_bill_value",
            title="Average Bill Value by Branch (₹)",
            horizontal=True,
            is_currency=True,
            height=390,
        ),
        width="stretch",
    )

st.markdown('<div class="gopi-section-title">Category Performance Across Branches</div>', unsafe_allow_html=True)
prod_branch = (
    filtered_df.groupby(["product_line", "branch"], as_index=False)
    .agg(revenue=("total", "sum"))
)
col5, col6 = st.columns((1.15, 1))
with col5:
    st.plotly_chart(
        grouped_bar_chart(
            prod_branch,
            x="product_line",
            y="revenue",
            color="branch",
            title="Category Revenue by Branch (₹)",
            is_currency=True,
            height=430,
        ),
        width="stretch",
    )
with col6:
    pivot_df = prod_branch.pivot(index="product_line", columns="branch", values="revenue").fillna(0.0)
    st.plotly_chart(
        heatmap_chart(pivot_df, title="Revenue Heatmap: Category vs Branch (₹)", height=430),
        width="stretch",
    )

render_footer()
