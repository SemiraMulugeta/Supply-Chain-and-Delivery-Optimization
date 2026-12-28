
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


# ==================================================
# 1. PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Supply Chain Intelligence Dashboard",
    page_icon="📦",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parents[1]
REPORTS_DIR = BASE_DIR / "reports"


# ==================================================
# 2. CUSTOM STYLING
# ==================================================

st.markdown("""
<style>
    .main {
        background-color: #f5f7fb;
    }

    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 2rem;
    }

    [data-testid="stMetric"] {
        background-color: #ffffff !important;
        padding: 20px !important;
        border-radius: 12px !important;
        border: 1px solid #d1d5db !important;
        box-shadow: 0 2px 5px rgba(0, 0, 0, 0.05);
    }

    [data-testid="stMetricLabel"] p {
        color: #17324d !important;
        font-size: 15px !important;
        font-weight: 700 !important;
    }

    [data-testid="stMetricValue"] {
        color: #111827 !important;
        font-size: 27px !important;
        font-weight: 800 !important;
    }

    [data-testid="stMetricValue"] div {
        color: #111827 !important;
    }

    [data-testid="stMetricDelta"] {
        color: #111827 !important;
    }

    h1, h2, h3 {
        color: #17324d !important;
    }
</style>
""", unsafe_allow_html=True)


# ==================================================
# 3. DATA LOADING
# ==================================================

def load_kpi(folder):

    folder_path = REPORTS_DIR / folder
    csv_files = list(folder_path.glob("part-*.csv"))

    if not csv_files:
        st.error(f"No KPI CSV file found in {folder}")
        st.stop()

    return pd.read_csv(csv_files[0])


try:

    delivery = load_kpi("kpi_delivery_performance")
    status = load_kpi("kpi_delivery_status")
    market = load_kpi("kpi_market_distribution")
    shipping = load_kpi("kpi_shipping_mode")
    sales = load_kpi("kpi_sales_summary")
    shipping_time = load_kpi("kpi_shipping_time")

    monthly = pd.read_csv(REPORTS_DIR / "monthly_orders.csv")

except Exception as e:

    st.error(f"Error loading dashboard data: {e}")
    st.stop()


# ==================================================
# 4. SHARED KPI CALCULATIONS
# ==================================================

total_orders = 65752

total_sales = float(
    sales["Total Sales"].iloc[0]
)

late_rate = float(
    delivery.loc[
        delivery["Delivery Performance"] == "Late",
        "Percentage"
    ].iloc[0]
)

avg_shipping = float(
    shipping_time["Average Actual Shipping Days"].iloc[0]
)

average_order_value = float(
    sales["Average Order Value"].iloc[0]
)


# ==================================================
# 5. SIDEBAR NAVIGATION
# ==================================================

st.sidebar.title("📦 Supply Chain BI")
st.sidebar.markdown("---")

page = st.sidebar.radio(
    "Dashboard Navigation",
    [
        "Executive Overview",
        "Delivery Analysis",
        "Shipping Analysis",
        "Market Analysis",
        "Sales & Trends"
    ]
)

st.sidebar.markdown("---")

st.sidebar.info(
    "Supply Chain and Delivery Optimization\n\n"
    "Big Data Analytics Project\n"
    "Group C"
)


# ==================================================
# 6. INTERACTIVE FILTERS
# ==================================================

st.sidebar.markdown("---")
st.sidebar.subheader("🔎 Dashboard Filters")

st.sidebar.caption(
    "Choose categories to update their corresponding charts."
)

selected_markets = st.sidebar.multiselect(
    "Select Markets",
    options=sorted(market["Market"].unique()),
    default=sorted(market["Market"].unique()),
    key="market_filter"
)

selected_shipping = st.sidebar.multiselect(
    "Select Shipping Modes",
    options=sorted(shipping["Shipping Mode"].unique()),
    default=sorted(shipping["Shipping Mode"].unique()),
    key="shipping_filter"
)

selected_delivery = st.sidebar.multiselect(
    "Select Delivery Performance",
    options=sorted(delivery["Delivery Performance"].unique()),
    default=sorted(delivery["Delivery Performance"].unique()),
    key="delivery_filter"
)


# ==================================================
# 7. FILTERED DATASETS
# ==================================================

filtered_market = market[
    market["Market"].isin(selected_markets)
].copy()

filtered_shipping = shipping[
    shipping["Shipping Mode"].isin(selected_shipping)
].copy()

filtered_delivery = delivery[
    delivery["Delivery Performance"].isin(selected_delivery)
].copy()


# ==================================================
# 8. DASHBOARD HEADER
# ==================================================

st.title("📦 Supply Chain Intelligence Dashboard")

st.markdown(
    "Interactive Business Intelligence Dashboard "
    "for Supply Chain and Delivery Performance."
)

st.caption(
    "Use the filters in the left sidebar to explore "
    "market, shipping and delivery performance."
)

st.markdown("---")


# ==================================================
# 9. EXECUTIVE OVERVIEW
# ==================================================

if page == "Executive Overview":

    st.subheader("Executive Overview")

    st.caption(
        "The KPI cards show overall dataset figures. "
        "The charts below respond to the selected filters."
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Orders",
        f"{total_orders:,}"
    )

    col2.metric(
        "Total Sales",
        f"{total_sales:,.2f}"
    )

    col3.metric(
        "Late Deliveries",
        f"{late_rate:.2f}%"
    )

    col4.metric(
        "Avg. Shipping Days",
        f"{avg_shipping:.2f} days"
    )

    st.markdown("---")

    left, right = st.columns(2)

    with left:

        st.subheader("Delivery Performance")

        if not filtered_delivery.empty:

            fig = px.pie(
                filtered_delivery,
                names="Delivery Performance",
                values="count",
                hole=0.45,
                title="Order Delivery Performance"
            )

            st.plotly_chart(fig, width="stretch")

        else:
            st.info("Select at least one delivery performance category.")

    with right:

        st.subheader("Shipping Mode Distribution")

        if not filtered_shipping.empty:

            fig = px.bar(
                filtered_shipping,
                x="Shipping Mode",
                y="count",
                color="Shipping Mode",
                text="Percentage",
                title="Orders by Shipping Mode"
            )

            fig.update_layout(showlegend=False)

            st.plotly_chart(fig, width="stretch")

        else:
            st.info("Select at least one shipping mode.")

    st.subheader("Market Distribution")

    if not filtered_market.empty:

        fig = px.bar(
            filtered_market.sort_values("count", ascending=True),
            x="count",
            y="Market",
            orientation="h",
            text="Percentage",
            title="Orders Across Markets"
        )

        st.plotly_chart(fig, width="stretch")

    else:
        st.info("Select at least one market.")


# ==================================================
# 10. DELIVERY ANALYSIS
# ==================================================

elif page == "Delivery Analysis":

    st.subheader("Delivery Performance Analysis")

    if not filtered_delivery.empty:

        col1, col2 = st.columns(2)

        with col1:

            fig = px.pie(
                filtered_delivery,
                names="Delivery Performance",
                values="count",
                hole=0.4,
                title="Early, On-Time and Late Deliveries"
            )

            st.plotly_chart(fig, width="stretch")

        with col2:

            fig = px.bar(
                filtered_delivery,
                x="Delivery Performance",
                y="Percentage",
                color="Delivery Performance",
                text="Percentage",
                title="Delivery Performance Percentage"
            )

            st.plotly_chart(fig, width="stretch")

        st.subheader("Delivery Performance Data")

        st.dataframe(filtered_delivery, width="stretch")

    else:

        st.info("Select at least one delivery performance category.")

    st.markdown("---")

    st.subheader("Delivery Status Breakdown")

    fig = px.bar(
        status,
        x="Delivery Status",
        y="count",
        color="Delivery Status",
        text="Percentage",
        title="Order Delivery Status"
    )

    st.plotly_chart(fig, width="stretch")

    st.subheader("Delivery Status Data")

    st.dataframe(status, width="stretch")


# ==================================================
# 11. SHIPPING ANALYSIS
# ==================================================

elif page == "Shipping Analysis":

    st.subheader("Shipping Mode Analysis")

    if not filtered_shipping.empty:

        fig = px.bar(
            filtered_shipping.sort_values(
                "count", ascending=False
            ),
            x="Shipping Mode",
            y="count",
            color="Shipping Mode",
            text="Percentage",
            title="Orders by Shipping Method"
        )

        st.plotly_chart(fig, width="stretch")

        st.subheader("Shipping Mode Data")

        st.dataframe(filtered_shipping, width="stretch")

    else:

        st.info("Select at least one shipping mode.")

    st.markdown("---")

    st.subheader("Actual vs Scheduled Shipping Time")

    actual = float(
        shipping_time["Average Actual Shipping Days"].iloc[0]
    )

    scheduled = float(
        shipping_time["Average Scheduled Shipping Days"].iloc[0]
    )

    time_data = pd.DataFrame({
        "Shipping Time": ["Actual", "Scheduled"],
        "Days": [actual, scheduled]
    })

    fig = px.bar(
        time_data,
        x="Shipping Time",
        y="Days",
        color="Shipping Time",
        text="Days",
        title="Average Shipping Time Comparison"
    )

    st.plotly_chart(fig, width="stretch")

    difference = actual - scheduled

    st.metric(
        "Average Shipping Delay",
        f"{difference:.2f} days",
        help="Difference between average actual and scheduled shipping days."
    )


# ==================================================
# 12. MARKET ANALYSIS
# ==================================================

elif page == "Market Analysis":

    st.subheader("Geographical Market Distribution")

    if not filtered_market.empty:

        col1, col2 = st.columns(2)

        with col1:

            fig = px.pie(
                filtered_market,
                names="Market",
                values="count",
                hole=0.4,
                title="Orders by Market"
            )

            st.plotly_chart(fig, width="stretch")

        with col2:

            fig = px.bar(
                filtered_market.sort_values(
                    "count", ascending=False
                ),
                x="Market",
                y="count",
                color="Market",
                text="Percentage",
                title="Market Comparison"
            )

            st.plotly_chart(fig, width="stretch")

        st.subheader("Market Distribution Data")

        st.dataframe(filtered_market, width="stretch")

    else:

        st.info("Select at least one market.")


# ==================================================
# 13. SALES AND TRENDS
# ==================================================

elif page == "Sales & Trends":

    st.subheader("Sales Overview")

    col1, col2 = st.columns(2)

    col1.metric(
        "Total Sales",
        f"{total_sales:,.2f}"
    )

    col2.metric(
        "Average Order Value",
        f"{average_order_value:,.2f}"
    )

    st.markdown("---")

    st.subheader("Monthly Order-Item Record Trends")

    fig = px.line(
        monthly,
        x="Month",
        y="Orders",
        markers=True,
        title="Monthly Order-Item Records"
    )

    fig.update_layout(
        xaxis_title="Month",
        yaxis_title="Number of Order-Item Records"
    )

    st.plotly_chart(fig, width="stretch")

    st.caption(
        "Note: The monthly dataset counts order-item records, "
        "not unique orders."
    )

    st.subheader("Monthly Data")

    st.dataframe(monthly, width="stretch")


# ==================================================
# 14. FOOTER
# ==================================================

st.markdown("---")

st.caption(
    "Supply Chain and Delivery Optimization | Group C | "
    "Big Data Analytics and Business Intelligence"
)
