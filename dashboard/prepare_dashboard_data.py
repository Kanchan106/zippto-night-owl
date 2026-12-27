
import pandas as pd
from pathlib import Path

# --------------------------------------------------
# 1. File locations
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = BASE_DIR / "data" / "processed"
DASHBOARD_DIR = BASE_DIR / "dashboard"

orders_file = PROCESSED_DIR / "contribution_margin_orders.csv"
users_file = PROCESSED_DIR / "experiment_user_metrics.csv"

# --------------------------------------------------
# 2. Load the processed datasets
# --------------------------------------------------

orders = pd.read_csv(orders_file)
users = pd.read_csv(users_file)

print("Orders loaded:", len(orders))
print("Experiment users loaded:", len(users))

# --------------------------------------------------
# 3. Attach experiment group to each order
# --------------------------------------------------

experiment_groups = users[["customer_id", "experiment_group"]]

orders = orders.merge(
    experiment_groups,
    on="customer_id",
    how="left",
    validate="many_to_one"
)

if orders["experiment_group"].isna().any():
    raise ValueError("Some orders do not have an experiment group.")

# --------------------------------------------------
# 4. Create calendar week starting Monday
# --------------------------------------------------

timestamps = pd.to_datetime(orders["created_at_ist"], utc=True)
local_dates = timestamps.dt.tz_convert("Asia/Kolkata").dt.tz_localize(None)

orders["week_start"] = (
    local_dates.dt.normalize()
    - pd.to_timedelta(local_dates.dt.day_of_week, unit="D")
).dt.strftime("%Y-%m-%d")

# --------------------------------------------------
# 5. Calculate customer-level repeat behaviour
# --------------------------------------------------

group_columns = [
    "city",
    "hour_band",
    "week_start",
    "experiment_group"
]

customer_orders = (
    orders.groupby(group_columns + ["customer_id"])
    .size()
    .reset_index(name="customer_order_count")
)

repeat_metrics = (
    customer_orders.groupby(group_columns)
    .agg(
        unique_customers=("customer_id", "nunique"),
        repeat_customers=(
            "customer_order_count",
            lambda x: (x >= 2).sum()
        )
    )
    .reset_index()
)

repeat_metrics["repeat_rate_pct"] = (
    100 * repeat_metrics["repeat_customers"]
    / repeat_metrics["unique_customers"]
)

# --------------------------------------------------
# 6. Create aggregated dashboard data
# --------------------------------------------------

orders["on_time"] = (
    orders["delivered_minutes"]
    <= orders["promised_minutes"]
)

dashboard_data = (
    orders.groupby(group_columns)
    .agg(
        delivered_orders=("order_id", "nunique"),
        total_gmv=("gmv", "sum"),
        total_contribution=("contribution", "sum"),
        on_time_orders=("on_time", "sum")
    )
    .reset_index()
)

dashboard_data = dashboard_data.merge(
    repeat_metrics,
    on=group_columns,
    how="left",
    validate="one_to_one"
)

dashboard_data["aov"] = (
    dashboard_data["total_gmv"]
    / dashboard_data["delivered_orders"]
)

dashboard_data["contribution_per_order"] = (
    dashboard_data["total_contribution"]
    / dashboard_data["delivered_orders"]
)

dashboard_data["on_time_pct"] = (
    100 * dashboard_data["on_time_orders"]
    / dashboard_data["delivered_orders"]
)

# --------------------------------------------------
# 7. Create aggregated experiment summary
# --------------------------------------------------

experiment_summary = (
    users.groupby("experiment_group")
    .agg(
        assigned_users=("customer_id", "nunique"),
        night_converters=("night_converter", "sum"),
        night_orders=("night_orders", "sum"),
        night_gmv=("night_gmv", "sum"),
        total_night_contribution=("night_contribution", "sum")
    )
    .reset_index()
)

experiment_summary["night_orders_per_user"] = (
    experiment_summary["night_orders"]
    / experiment_summary["assigned_users"]
)

experiment_summary["night_conversion_pct"] = (
    100 * experiment_summary["night_converters"]
    / experiment_summary["assigned_users"]
)

experiment_summary["night_aov"] = (
    experiment_summary["night_gmv"]
    / experiment_summary["night_orders"]
)

experiment_summary["contribution_per_user"] = (
    experiment_summary["total_night_contribution"]
    / experiment_summary["assigned_users"]
)

experiment_summary["contribution_per_night_order"] = (
    experiment_summary["total_night_contribution"]
    / experiment_summary["night_orders"]
)

# --------------------------------------------------
# 8. Save only aggregated data
# --------------------------------------------------

dashboard_file = DASHBOARD_DIR / "dashboard_data.csv"
experiment_file = DASHBOARD_DIR / "experiment_summary.csv"

dashboard_data.to_csv(dashboard_file, index=False)
experiment_summary.to_csv(experiment_file, index=False)

print("\n========== DASHBOARD DATA PREPARATION ==========")
print("Aggregated dashboard rows:", len(dashboard_data))
print("Experiment summary rows:", len(experiment_summary))
print("Dashboard data saved:", dashboard_file)
print("Experiment summary saved:", experiment_file)

# Privacy checks
assert "customer_id" not in dashboard_data.columns
assert "order_id" not in dashboard_data.columns
assert "customer_id" not in experiment_summary.columns

print("\nPrivacy checks passed: no customer or order IDs in output.")
print("\nDashboard data preparation completed successfully.")
