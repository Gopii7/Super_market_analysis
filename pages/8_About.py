"""Page 8: About GOPI ANALYTICS (Tamil Nadu Small Supermarket BI)."""

import streamlit as st

from src.formatters import format_qty
from src.ui_components import render_footer, render_page_header, setup_page

_, clean_df, _ = setup_page("About", "ℹ️")

render_page_header(
    "GOPI ANALYTICS",
    "Smart Supermarket Business Intelligence — Built for Tamil Nadu Retail Operators",
    badge="Page 8 • About",
)

col1, col2 = st.columns(2)
with col1:
    st.markdown(
        """
        <div class="gopi-info-card">
            <h3>Platform Overview</h3>
            <p><b>Application:</b> GOPI ANALYTICS<br/>
            <b>Subtitle:</b> Smart Supermarket Business Intelligence<br/>
            <b>Creator:</b> Gopi<br/>
            <b>Target Region:</b> Tamil Nadu, India</p>
            <p>GOPI ANALYTICS is a supermarket business intelligence platform designed to help small retail
            businesses understand their sales, products, customers, revenue, and branch performance.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="gopi-info-card">
            <h3>Technology Stack</h3>
            <ul>
                <li><b>Python</b> — Core data processing and analytics runtime</li>
                <li><b>Pandas &amp; NumPy</b> — Vectorized aggregations, RFM scoring, and financial validation</li>
                <li><b>Streamlit</b> — Multi-page interactive business intelligence dashboard</li>
                <li><b>Plotly</b> — Interactive Indian Rupee (₹) visualizations and tooltips</li>
                <li><b>Machine Learning</b> — Time-series sales forecasting with chronological train/test validation (MAE &amp; RMSE)</li>
            </ul>
        </div>
        """,
        unsafe_allow_html=True,
    )

with col2:
    st.markdown(
        f"""
        <div class="gopi-info-card">
            <h3>Dataset &amp; Synthetic Data Disclosure</h3>
            <p><b>Dataset:</b> 2026 Simulated Tamil Nadu Supermarket Transactions (<code>data/supermarket_sales_2026.csv</code>)<br/>
            <b>Records:</b> {format_qty(len(clean_df))} bills across 6 branches in Madurai, Sivakasi, Virudhunagar, Dindigul, and Tirunelveli.</p>
            <p><b>Synthetic Data Disclosure:</b> This dataset is synthetically generated using a reproducible Python
            simulation pipeline (<code>src/generate_2026_dataset.py</code>) for retail analytics, RFM customer
            segmentation, and forecasting demonstration purposes. It does not represent genuine real-world store records.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="gopi-info-card">
            <h3>Small Supermarket Capabilities</h3>
            <ul>
                <li><b>Indian Rupee (₹) Formatting:</b> Consistent Indian numbering system across all KPIs, charts, and reports</li>
                <li><b>RFM Customer Segmentation:</b> Champions, Loyal Customers, Potential Loyalists, New Customers, At Risk, and Lost Customers</li>
                <li><b>Inventory Demand Velocity:</b> Best-selling &amp; slow-moving Indian grocery SKUs with 30-day stock estimates</li>
                <li><b>Tamil Nadu Seasonality:</b> Pongal, Deepavali, summer beverage demand, school reopening, and monthly stock-up cycles</li>
            </ul>
        </div>
        """,
        unsafe_allow_html=True,
    )

render_footer()
