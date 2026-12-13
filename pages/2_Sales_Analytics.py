"""Page 2: Sales Analytics & Forecasting for GOPI ANALYTICS."""

import streamlit as st

from src.analytics import (
    agg_by_dimension,
    compute_kpis,
    daily_extremes,
    daily_sales_trend,
    day_of_week_pattern,
    monthly_sales_trend,
    weekly_sales_trend,
)
from src.chart_utils import bar_chart, forecast_chart, line_area_chart
from src.forecasting import evaluate_and_forecast
from src.formatters import format_inr, format_pct
from src.ui_components import (
    render_empty_state,
    render_footer,
    render_kpi_card,
    render_page_header,
    setup_page,
)

_, _, filtered_df = setup_page("Sales Analytics", "📈")

render_page_header(
    "Sales Analytics & Forecasting",
    "Daily, weekly & monthly sales, gross profit vs revenue, MoM growth, and validated forecasting",
    badge="Page 2 • Sales",
)

if filtered_df.empty:
    render_empty_state()
    render_footer()
    st.stop()

kpis = compute_kpis(filtered_df)
daily_df = daily_sales_trend(filtered_df)
extremes = daily_extremes(daily_df)
monthly_df = monthly_sales_trend(filtered_df)
weekly_df = weekly_sales_trend(filtered_df)

valid_mom = monthly_df["mom_growth_pct"].dropna()
latest_mom = format_pct(valid_mom.iloc[-1], 2, show_sign=True) if not valid_mom.empty else "N/A"

c1, c2, c3, c4 = st.columns(4)
with c1:
    render_kpi_card("Average Daily Sales", format_inr(extremes["avg_daily_revenue"]), f"Across {len(daily_df)} active days", "cyan")
with c2:
    render_kpi_card("Highest Sales Day", format_inr(extremes["highest_day_revenue"]), f"Date: {extremes['highest_day']}", "emerald")
with c3:
    render_kpi_card("Lowest Sales Day", format_inr(extremes["lowest_day_revenue"]), f"Date: {extremes['lowest_day']}", "gold")
with c4:
    render_kpi_card("Latest MoM Growth", latest_mom, f"Avg Bill Value: {format_inr(kpis['avg_bill_value'])}", "cyan")

st.info(
    f"**Profit Distinction:** Total Revenue is **{format_inr(kpis['total_revenue'])}** (inclusive of "
    f"{format_inr(kpis['total_tax'])} GST). **Gross Income (Gross Profit)** is **{format_inr(kpis['total_gross_income'])}** "
    f"({format_pct(kpis['avg_gross_margin_pct'])} margin on taxable sales). Store operating expenses are not modeled, so Net Profit is not estimated."
)

col1, col2 = st.columns(2)
with col1:
    st.plotly_chart(
        line_area_chart(
            daily_df,
            x="date",
            y="revenue",
            rolling_col="rolling_7d_revenue",
            title="Daily Sales & 7-Day Moving Average (₹)",
            area=True,
            is_currency=True,
            height=380,
        ),
        width="stretch",
    )
with col2:
    st.plotly_chart(
        line_area_chart(
            weekly_df,
            x="week_start",
            y="revenue",
            title="Weekly Sales Trend (₹)",
            area=True,
            is_currency=True,
            height=380,
        ),
        width="stretch",
    )

col3, col4 = st.columns(2)
with col3:
    st.plotly_chart(
        bar_chart(monthly_df, x="month_name", y="revenue", title="Monthly Sales (₹)", is_currency=True, height=380),
        width="stretch",
    )
with col4:
    mom_view = monthly_df.dropna(subset=["mom_growth_pct"])
    st.plotly_chart(
        bar_chart(
            mom_view,
            x="month_name",
            y="mom_growth_pct",
            title="Month-over-Month (MoM) Sales Growth (%)",
            text_format="+.1f",
            height=380,
        ),
        width="stretch",
    )

col5, col6 = st.columns(2)
with col5:
    st.plotly_chart(
        line_area_chart(
            weekly_df,
            x="week_start",
            y="avg_bill_value",
            title="Weekly Average Bill Value (₹)",
            area=False,
            is_currency=True,
            height=360,
        ),
        width="stretch",
    )
with col6:
    branch_df = agg_by_dimension(filtered_df, "branch")
    st.plotly_chart(
        bar_chart(branch_df, x="branch", y="revenue", title="Branch Sales Comparison (₹)", is_currency=True, height=360),
        width="stretch",
    )

dow_df = day_of_week_pattern(filtered_df)
st.plotly_chart(
    bar_chart(dow_df, x="day_name", y="revenue", title="Sales by Day of Week (Weekday vs Weekend) (₹)", is_currency=True, height=350),
    width="stretch",
)

st.markdown('<div class="gopi-section-title">Sales Forecasting Module (Train/Test Validated)</div>', unsafe_allow_html=True)
enable_forecast = st.checkbox("Enable Time-Series Sales Forecasting (Trend + Day-of-Week OLS vs 7-Day Baseline)", value=True)

if enable_forecast:
    fc_col1, fc_col2 = st.columns(2)
    with fc_col1:
        test_days = st.slider("Validation Holdout Window (Days)", min_value=14, max_value=45, value=30, step=7)
    with fc_col2:
        forecast_days = st.slider("Forecast Horizon (Days Ahead)", min_value=7, max_value=60, value=30, step=7)

    fc = evaluate_and_forecast(daily_df, forecast_days=forecast_days, test_days=test_days)
    if not fc["sufficient_data"]:
        st.info(fc["message"])
    else:
        m1, m2, m3, m4 = st.columns(4)
        with m1:
            render_kpi_card("OLS Test MAE", format_inr(fc["mae_ols"]), f"Baseline MAE: {format_inr(fc['mae_baseline'])}", "cyan")
        with m2:
            render_kpi_card("OLS Test RMSE", format_inr(fc["rmse_ols"]), f"Baseline RMSE: {format_inr(fc['rmse_baseline'])}", "gold")
        with m3:
            render_kpi_card("OLS Test MAPE", format_pct(fc["mape_ols"]), f"Holdout: {fc['test_size']} days", "emerald")
        with m4:
            proj_total = float(fc["forecast_df"]["forecast_revenue"].sum())
            render_kpi_card(f"{forecast_days}-Day Projected Sales", format_inr(proj_total), f"Train set: {fc['train_size']} days", "cyan")

        st.plotly_chart(
            forecast_chart(fc["historical_df"], fc["test_eval_df"], fc["forecast_df"]),
            width="stretch",
        )
        st.caption(
            "Historical actuals (cyan), held-out test predictions (green dotted), and future projections "
            "(gold with 95% interval) are strictly separated. Metrics reflect out-of-sample test performance."
        )

render_footer()
