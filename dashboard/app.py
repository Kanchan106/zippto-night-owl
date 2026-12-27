
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# --------------------------------------------------
# 1. Page configuration
# --------------------------------------------------

st.set_page_config(
    page_title="Zippto Night Owl Analytics",
    page_icon="🌙",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parent

COLORS = {
    "Day": "#2878B5",
    "Night": "#F28E2B",
    "control": "#2878B5",
    "free_delivery": "#F28E2B"
}

# --------------------------------------------------
# 2. Load aggregated data
# --------------------------------------------------

@st.cache_data
def load_data():
    dashboard = pd.read_csv(BASE_DIR / "dashboard_data.csv")
    experiment = pd.read_csv(BASE_DIR / "experiment_summary.csv")

    dashboard["week_start"] = pd.to_datetime(
        dashboard["week_start"]
    )

    return dashboard, experiment


try:
    df, experiment = load_data()

except FileNotFoundError:
    st.error(
        "Dashboard data files are missing. "
        "Run prepare_dashboard_data.py first."
    )
    st.stop()


# --------------------------------------------------
# 3. Dashboard heading
# --------------------------------------------------

st.title("🌙 Zippto Night Owl Analytics")

st.markdown(
    "Night delivery performance, unit economics "
    "and free-delivery experiment analysis."
)

st.caption(
    "Analysis period: 28 September 2026 onward | "
    "Night: 00:00–04:00 IST"
)

st.divider()


# --------------------------------------------------
# 4. Sidebar filters
# --------------------------------------------------

st.sidebar.header("Dashboard Filters")

cities = sorted(df["city"].dropna().unique())
hours = sorted(df["hour_band"].dropna().unique())
weeks = sorted(df["week_start"].dropna().unique())
groups = sorted(df["experiment_group"].dropna().unique())

selected_cities = st.sidebar.multiselect(
    "Select City",
    cities,
    default=cities
)

selected_hours = st.sidebar.multiselect(
    "Select Hour Band",
    hours,
    default=hours
)

selected_weeks = st.sidebar.multiselect(
    "Select Week",
    weeks,
    default=weeks,
    format_func=lambda x: pd.Timestamp(x).strftime("%d %b %Y")
)

selected_groups = st.sidebar.multiselect(
    "Select Experiment Group",
    groups,
    default=groups
)


# --------------------------------------------------
# 5. Apply filters
# --------------------------------------------------

filtered = df[
    df["city"].isin(selected_cities)
    & df["hour_band"].isin(selected_hours)
    & df["week_start"].isin(selected_weeks)
    & df["experiment_group"].isin(selected_groups)
].copy()

if filtered.empty:
    st.warning("No data available for the selected filters.")
    st.stop()


# --------------------------------------------------
# 6. Calculate KPI metrics
# --------------------------------------------------

total_orders = filtered["delivered_orders"].sum()
total_gmv = filtered["total_gmv"].sum()
total_contribution = filtered["total_contribution"].sum()

aov = total_gmv / total_orders if total_orders else 0

contribution_per_order = (
    total_contribution / total_orders
    if total_orders else 0
)

on_time_pct = (
    100 * filtered["on_time_orders"].sum() / total_orders
    if total_orders else 0
)

# Overall post-launch night repeat rate from Q8.
# This is not recalculated using dashboard filters.
overall_night_repeat_rate = 85.72


# --------------------------------------------------
# 7. KPI cards
# --------------------------------------------------

st.subheader("Performance Overview")

c1, c2, c3 = st.columns(3)

c1.metric("Delivered Orders", f"{total_orders:,.0f}")
c2.metric("Gross GMV", f"₹{total_gmv:,.2f}")
c3.metric("Average Order Value", f"₹{aov:,.2f}")

c4, c5, c6 = st.columns(3)

c4.metric(
    "Contribution / Order",
    f"₹{contribution_per_order:,.2f}"
)

c5.metric("On-Time Delivery", f"{on_time_pct:.2f}%")

c6.metric(
    "Overall Night Repeat Rate",
    f"{overall_night_repeat_rate:.2f}%"
)

st.caption(
    "The repeat-rate KPI is the overall post-launch night "
    "repeat rate from Q8. It is not recalculated by the filters. "
    "Other KPIs reflect the selected filters."
)

st.divider()


# --------------------------------------------------
# 8. City performance: Day vs Night
# --------------------------------------------------

st.subheader("City Performance: Day vs Night")

city_data = (
    filtered.groupby(["city", "hour_band"], as_index=False)
    .agg(
        delivered_orders=("delivered_orders", "sum"),
        total_gmv=("total_gmv", "sum"),
        total_contribution=("total_contribution", "sum")
    )
)

city_data["contribution_per_order"] = (
    city_data["total_contribution"]
    / city_data["delivered_orders"]
)

fig_city_margin = px.bar(
    city_data,
    x="city",
    y="contribution_per_order",
    color="hour_band",
    barmode="group",
    text=city_data["contribution_per_order"].round(2),
    title="Contribution per Order by City: Day vs Night",
    labels={
        "city": "City",
        "contribution_per_order": "Contribution per Order (₹)",
        "hour_band": "Hour Band"
    },
    color_discrete_map=COLORS,
    category_orders={
        "hour_band": ["Day", "Night"]
    }
)

fig_city_margin.update_traces(
    texttemplate="%{text:.2f}",
    textposition="outside",
    cliponaxis=False
)

fig_city_margin.add_hline(
    y=0,
    line_dash="dash",
    line_color="black",
    annotation_text="Break-even"
)

fig_city_margin.update_layout(
    yaxis_title="Contribution per Order (₹)",
    xaxis_title="City",
    legend_title="Period",
    bargap=0.25
)

st.plotly_chart(
    fig_city_margin,
    width="stretch"
)


# City order volume chart

city_order_data = (
    filtered.groupby("city", as_index=False)
    .agg(delivered_orders=("delivered_orders", "sum"))
)

fig_city_orders = px.bar(
    city_order_data,
    x="city",
    y="delivered_orders",
    title="Delivered Orders by City",
    labels={
        "city": "City",
        "delivered_orders": "Delivered Orders"
    },
    color_discrete_sequence=["#2878B5"],
    text_auto=",.0f"
)

st.plotly_chart(
    fig_city_orders,
    width="stretch"
)


# --------------------------------------------------
# 9. Night vs Day comparison
# --------------------------------------------------

st.subheader("Day vs Night Economics")

period_data = (
    filtered.groupby("hour_band", as_index=False)
    .agg(
        orders=("delivered_orders", "sum"),
        gmv=("total_gmv", "sum"),
        contribution=("total_contribution", "sum")
    )
)

period_data["contribution_per_order"] = (
    period_data["contribution"] / period_data["orders"]
)

fig_period = px.bar(
    period_data,
    x="hour_band",
    y="contribution_per_order",
    color="hour_band",
    title="Contribution per Order: Day vs Night",
    labels={
        "hour_band": "Hour Band",
        "contribution_per_order": "Contribution per Order (₹)"
    },
    color_discrete_map=COLORS,
    text=period_data["contribution_per_order"].round(2)
)

fig_period.update_traces(
    texttemplate="%{text:.2f}",
    textposition="outside"
)

fig_period.add_hline(
    y=0,
    line_dash="dash",
    line_color="black",
    annotation_text="Break-even"
)

st.plotly_chart(
    fig_period,
    width="stretch"
)


# --------------------------------------------------
# 10. Weekly performance trend
# --------------------------------------------------

st.subheader("Weekly Performance Trend")

weekly = (
    filtered.groupby("week_start", as_index=False)
    .agg(
        delivered_orders=("delivered_orders", "sum"),
        total_gmv=("total_gmv", "sum"),
        total_contribution=("total_contribution", "sum")
    )
    .sort_values("week_start")
)

weekly["week_label"] = (
    weekly["week_start"].dt.strftime("%d %b %Y")
)

fig_weekly = px.line(
    weekly,
    x="week_label",
    y="delivered_orders",
    markers=True,
    title="Delivered Orders by Week",
    labels={
        "week_label": "Week Starting",
        "delivered_orders": "Delivered Orders"
    }
)

fig_weekly.update_traces(
    line=dict(color="#2878B5", width=3),
    marker=dict(size=8)
)

st.plotly_chart(
    fig_weekly,
    width="stretch"
)


# --------------------------------------------------
# 11. Free-delivery experiment
# --------------------------------------------------

st.divider()
st.subheader("Free-Delivery Experiment")

st.caption(
    "Experiment summary for all assigned users. "
    "This section is independent of the dashboard filters. "
    "All assigned users are included, including users with zero night orders."
)


experiment_display = experiment.copy()

# Format experiment metrics
experiment_display = experiment_display.rename(
    columns={
        "experiment_group": "Experiment Group",
        "assigned_users": "Assigned Users",
        "night_converters": "Night Converters",
        "night_orders": "Night Orders",
        "night_gmv": "Night GMV (₹)",
        "total_night_contribution": "Total Night Contribution (₹)",
        "night_orders_per_user": "Night Orders / User",
        "night_conversion_pct": "Night Conversion (%)",
        "night_aov": "Night AOV (₹)",
        "contribution_per_user": "Contribution / User (₹)",
        "contribution_per_night_order": "Contribution / Night Order (₹)"
    }
)

# Display values with appropriate precision
experiment_styled = experiment_display.style.format({
    "Assigned Users": "{:,.0f}",
    "Night Converters": "{:,.0f}",
    "Night Orders": "{:,.0f}",
    "Night GMV (₹)": "₹{:,.2f}",
    "Total Night Contribution (₹)": "₹{:,.2f}",
    "Night Orders / User": "{:.4f}",
    "Night Conversion (%)": "{:.2f}%",
    "Night AOV (₹)": "₹{:,.2f}",
    "Contribution / User (₹)": "₹{:,.2f}",
    "Contribution / Night Order (₹)": "₹{:,.2f}"
})

st.dataframe(
    experiment_styled,
    width="stretch",
    hide_index=True
)



# Calculate experiment lift and display interpretation

experiment_index = experiment.set_index("experiment_group")

if {"control", "free_delivery"}.issubset(experiment_index.index):

    control = experiment_index.loc["control"]
    free = experiment_index.loc["free_delivery"]

    control_orders_per_user = control["night_orders_per_user"]
    free_orders_per_user = free["night_orders_per_user"]

    lift = (
        (free_orders_per_user - control_orders_per_user)
        / control_orders_per_user * 100
        if control_orders_per_user else 0
    )

    st.markdown("#### Experiment Takeaways")

    e1, e2, e3 = st.columns(3)

    e1.metric(
        "Night Orders per User: Control",
        f"{control_orders_per_user:.4f}"
    )

    e2.metric(
        "Night Orders per User: Free Delivery",
        f"{free_orders_per_user:.4f}"
    )

    e3.metric(
        "Increase vs Control",
        f"{lift:.2f}%"
    )

    st.markdown(
        f"""
        - **Order frequency:** Free delivery recorded a
          {lift:.2f}% increase in night orders per assigned user.
        - **Contribution per night order:** Control recorded
          ₹{control['contribution_per_night_order']:.2f},
          compared with ₹{free['contribution_per_night_order']:.2f}
          for free delivery.
        - **Business interpretation:** Higher order frequency
          did not translate into better contribution economics.
        """
    )

    st.info(
        "The experiment suggests a trade-off between night-order "
        "frequency and contribution margin. The observed conversion "
        "difference was not statistically significant in the analysis."
    )


fig_experiment = px.bar(
    experiment,
    x="experiment_group",
    y="night_orders_per_user",
    color="experiment_group",
    title="Night Orders per Assigned User",
    labels={
        "experiment_group": "Experiment Group",
        "night_orders_per_user": "Night Orders per User"
    },
    color_discrete_map=COLORS,
    text=experiment["night_orders_per_user"].round(4)
)

fig_experiment.update_traces(
    texttemplate="%{text:.4f}",
    textposition="outside"
)

st.plotly_chart(
    fig_experiment,
    width="stretch"
)


# --------------------------------------------------
# 12. Detailed performance table
# --------------------------------------------------

st.divider()
st.subheader("Detailed Performance Table")

detail = (
    filtered.groupby(["city", "hour_band"], as_index=False)
    .agg(
        delivered_orders=("delivered_orders", "sum"),
        total_gmv=("total_gmv", "sum"),
        total_contribution=("total_contribution", "sum")
    )
)

detail["aov"] = (
    detail["total_gmv"] / detail["delivered_orders"]
)

detail["contribution_per_order"] = (
    detail["total_contribution"] / detail["delivered_orders"]
)

st.dataframe(
    detail.round(2),
    width="stretch",
    hide_index=True
)

st.caption(
    "Source: internally prepared, aggregated Zippto analysis data. "
    "No individual customer or order identifiers are displayed."
)
