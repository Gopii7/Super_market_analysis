"""Page 3: Product, Inventory Demand & Margin Analytics for GOPI ANALYTICS."""

import streamlit as st

from src.analytics import product_performance_summary, product_sku_summary
from src.chart_utils import bar_chart, donut_chart, scatter_chart
from src.formatters import format_inr, format_pct, format_qty
from src.ui_components import (
    render_empty_state,
    render_footer,
    render_kpi_card,
    render_page_header,
    setup_page,
)

_, _, filtered_df = setup_page("Product Analytics", "🛍️")

render_page_header(
    "Product, Inventory & Margin Analytics",
    "Best-selling & slow-moving Indian grocery SKUs, gross margin, and 30-day inventory demand",
    badge="Page 3 • Products",
)

if filtered_df.empty:
    render_empty_state()
    render_footer()
    st.stop()

available_categories = sorted(filtered_df["product_line"].unique().tolist())
selected_categories = st.multiselect(
    "Filter Product Categories (Page View)",
    options=available_categories,
    default=available_categories,
)

prod_df = filtered_df[filtered_df["product_line"].isin(selected_categories)]
if prod_df.empty:
    render_empty_state("No product categories selected.")
    render_footer()
    st.stop()

cat_summary = product_performance_summary(prod_df)
sku_summary = product_sku_summary(prod_df)

top_sku = sku_summary.iloc[0]
low_sku = sku_summary.iloc[-1]

c1, c2, c3, c4 = st.columns(4)
with c1:
    render_kpi_card("Best-Selling Product", str(top_sku["product_name"]), f"Sales: {format_inr(top_sku['revenue'])} ({format_qty(top_sku['quantity'])} units)", "emerald")
with c2:
    render_kpi_card("Slow-Moving Product", str(low_sku["product_name"]), f"Sales: {format_inr(low_sku['revenue'])} ({format_qty(low_sku['quantity'])} units)", "gold")
with c3:
    render_kpi_card("Gross Profit (Selected)", format_inr(prod_df["gross_income"].sum()), f"Avg Margin: {format_pct(prod_df['gross_margin_pct'].mean())}", "cyan")
with c4:
    render_kpi_card("Est. 30-Day Stock Need", f"{format_qty(sku_summary['est_30d_demand'].sum())} units", f"Across {len(sku_summary)} active SKUs", "cyan")

col1, col2 = st.columns(2)
with col1:
    top10 = sku_summary.head(10)
    st.plotly_chart(
        bar_chart(
            top10,
            x="product_name",
            y="revenue",
            title="Top 10 Best-Selling Products (₹)",
            horizontal=True,
            is_currency=True,
            height=410,
        ),
        width="stretch",
    )
with col2:
    low10 = sku_summary.tail(10).sort_values("revenue", ascending=True)
    st.plotly_chart(
        bar_chart(
            low10,
            x="product_name",
            y="revenue",
            title="10 Slowest-Moving Products (₹)",
            horizontal=True,
            is_currency=True,
            height=410,
        ),
        width="stretch",
    )

col3, col4 = st.columns(2)
with col3:
    st.plotly_chart(
        bar_chart(
            cat_summary,
            x="product_line",
            y="revenue",
            title="Category Revenue (₹)",
            horizontal=True,
            is_currency=True,
            height=420,
        ),
        width="stretch",
    )
with col4:
    st.plotly_chart(
        donut_chart(
            cat_summary,
            names="product_line",
            values="revenue",
            title="Category Revenue Share (₹)",
            is_currency=True,
            height=420,
        ),
        width="stretch",
    )

col5, col6 = st.columns(2)
with col5:
    qty_cat = cat_summary.sort_values("quantity", ascending=False)
    st.plotly_chart(
        bar_chart(
            qty_cat,
            x="product_line",
            y="quantity",
            title="Units Sold by Category",
            horizontal=True,
            text_format=",",
            height=410,
        ),
        width="stretch",
    )
with col6:
    gm_cat = cat_summary.sort_values("gross_margin_pct", ascending=False)
    st.plotly_chart(
        bar_chart(
            gm_cat,
            x="product_line",
            y="gross_margin_pct",
            title="Gross Profit Margin (%) by Category",
            horizontal=True,
            text_format=".1f",
            height=410,
        ),
        width="stretch",
    )

st.plotly_chart(
    scatter_chart(
        cat_summary,
        x="quantity",
        y="revenue",
        color="product_line",
        size="gross_income",
        title="Category Performance Matrix (Units vs Revenue ₹, Sized by Gross Profit)",
        is_y_currency=True,
        height=390,
    ),
    width="stretch",
)

st.markdown('<div class="gopi-section-title">Estimated 30-Day Inventory Demand & SKU Performance</div>', unsafe_allow_html=True)
sku_tbl = sku_summary.rename(
    columns={
        "product_name": "Product Name",
        "product_line": "Category",
        "revenue": "Revenue (₹)",
        "gross_income": "Gross Profit (₹)",
        "quantity": "Units Sold",
        "transactions": "Bills",
        "avg_unit_price": "Avg Price (₹)",
        "gross_margin_pct": "Margin (%)",
        "daily_velocity": "Avg Daily Units",
        "est_30d_demand": "Est. 30-Day Demand (Units)",
    }
)
st.dataframe(
    sku_tbl.style.format(
        {
            "Revenue (₹)": "₹{:,.2f}",
            "Gross Profit (₹)": "₹{:,.2f}",
            "Units Sold": "{:,}",
            "Bills": "{:,}",
            "Avg Price (₹)": "₹{:,.2f}",
            "Margin (%)": "{:.1f}%",
            "Avg Daily Units": "{:.2f}",
            "Est. 30-Day Demand (Units)": "{:,}",
        }
    ),
    width="stretch",
    hide_index=True,
)

render_footer()
