import pandas as pd
import json

print("\n========== CONTRIBUTION MARGIN ANALYSIS ==========")

# 1. LOAD DATA
orders = pd.read_csv("data/processed/delivered_orders.csv")
refunds = pd.read_csv("data/processed/refunds.csv")
stores = pd.read_csv("data/raw/stores.csv")
rider_costs = pd.read_csv("data/raw/cost_rider_by_hour.csv")

with open("data/raw/cost_sheet.json", "r") as file:
    costs = json.load(file)

# 2. RESTORE IST TIMESTAMPS
for df in [orders, refunds]:
    df["created_at_ist"] = pd.to_datetime(
        df["created_at_ist"], utc=True
    ).dt.tz_convert("Asia/Kolkata")

# 3. FILTER ORDERS SINCE LAUNCH
launch_date = pd.Timestamp("2026-09-28", tz="Asia/Kolkata")

orders = orders[
    orders["created_at_ist"] >= launch_date
].copy()

# 4. PREPARE ORIGINAL ORDER INFORMATION
orders["order_date"] = orders["created_at_ist"].dt.date
orders["order_hour"] = orders["created_at_ist"].dt.hour

orders["hour_band"] = orders["order_hour"].apply(
    lambda hour: "Night" if 0 <= hour < 4 else "Day"
)

# 5. ATTRIBUTE REFUNDS TO ORIGINAL ORDERS
refunds["original_order_id"] = refunds["order_id"].str.replace(
    r"-R$", "", regex=True
)

refund_summary = (
    refunds.groupby("original_order_id")["gmv"]
    .sum()
    .reset_index(name="refund_gmv")
)

orders = orders.merge(
    refund_summary,
    left_on="order_id",
    right_on="original_order_id",
    how="left"
)

orders["refund_gmv"] = orders["refund_gmv"].fillna(0)

# 6. CALCULATE NET REVENUE
gross_margin = costs["gross_margin_on_goods"]

orders["net_revenue"] = (
    (orders["gmv"] - orders["discount"]) * gross_margin
    + orders["delivery_fee"]
    + gross_margin * orders["refund_gmv"]
)

# 7. ADD RIDER COST
orders = orders.merge(
    rider_costs,
    left_on="order_hour",
    right_on="hour",
    how="left"
)

# 8. ADD PACKAGING COST
orders["packaging_cost"] = costs["packaging_cost_per_order"]

# 9. CALCULATE STORE-NIGHT COST ALLOCATION

night_orders = orders[
    orders["hour_band"] == "Night"
][["order_id", "store_id", "order_date"]].copy()

store_night_counts = (
    night_orders.groupby(["store_id", "order_date"])
    .size()
    .reset_index(name="orders_in_store_night")
)

night_orders = night_orders.merge(
    store_night_counts,
    on=["store_id", "order_date"],
    how="left"
)

night_orders["store_cost_per_order"] = (
    costs["night_store_cost_per_store_per_night_inr"]
    / night_orders["orders_in_store_night"]
)

orders = orders.merge(
    night_orders[
        ["order_id", "store_cost_per_order"]
    ],
    on="order_id",
    how="left"
)

orders["store_cost_per_order"] = (
    orders["store_cost_per_order"].fillna(0)
)

# 10. CALCULATE CONTRIBUTION
orders["contribution"] = (
    orders["net_revenue"]
    - orders["rider_cost_per_order"]
    - orders["packaging_cost"]
    - orders["store_cost_per_order"]
)

# 11. OVERALL NIGHT VS DAY
print("\n--- CONTRIBUTION BY HOUR BAND ---")

summary = orders.groupby("hour_band").agg(
    delivered_orders=("order_id", "count"),
    net_revenue=("net_revenue", "sum"),
    total_contribution=("contribution", "sum")
)

summary["contribution_per_order"] = (
    summary["total_contribution"] / summary["delivered_orders"]
)

print(summary)

# 12. CITY-WISE CONTRIBUTION
print("\n--- CONTRIBUTION BY CITY AND HOUR BAND ---")

city_summary = orders.groupby(
    ["city", "hour_band"]
).agg(
    delivered_orders=("order_id", "count"),
    total_contribution=("contribution", "sum")
).reset_index()

city_summary["contribution_per_order"] = (
    city_summary["total_contribution"]
    / city_summary["delivered_orders"]
)

print(city_summary.to_string(index=False))

# 13. SAVE RESULTS
orders.to_csv(
    "data/processed/contribution_margin_orders.csv",
    index=False
)

city_summary.to_csv(
    "reports/contribution_margin_city_hour.csv",
    index=False
)

print("\nContribution margin analysis completed.")