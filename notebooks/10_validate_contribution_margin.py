import pandas as pd
import json

orders = pd.read_csv(
    "data/processed/contribution_margin_orders.csv"
)

stores = pd.read_csv("data/raw/stores.csv")
rider_costs = pd.read_csv("data/raw/cost_rider_by_hour.csv")

with open("data/raw/cost_sheet.json") as f:
    costs = json.load(f)

print("\n========== CONTRIBUTION VALIDATION ==========")

# 1. Check order uniqueness
print("\n--- ORDER VALIDATION ---")
print("Rows:", len(orders))
print("Unique order IDs:", orders["order_id"].nunique())
print("Duplicate order IDs:", orders["order_id"].duplicated().sum())

# 2. Check missing rider costs
print("\n--- RIDER COST VALIDATION ---")
print("Missing rider costs:", orders["rider_cost_per_order"].isna().sum())

# 3. Check store-night allocation
night = orders[orders["hour_band"] == "Night"].copy()
day = orders[orders["hour_band"] == "Day"].copy()

print("\n--- STORE COST VALIDATION ---")
print("Night orders:", len(night))
print("Day orders:", len(day))
print("Night store cost allocated:", round(night["store_cost_per_order"].sum(), 2))
print("Day store cost allocated:", round(day["store_cost_per_order"].sum(), 2))

expected_store_cost = (
    stores["night_enabled"].sum()
    * 56
    * costs["night_store_cost_per_store_per_night_inr"]
)

print("Expected total store cost:", expected_store_cost)
print(
    "Store cost reconciliation:",
    round(night["store_cost_per_order"].sum(), 2) == expected_store_cost
)

# 4. Check night orders belong to night-enabled stores
night_store_ids = set(
    stores.loc[stores["night_enabled"], "store_id"]
)

invalid_night_stores = night[
    ~night["store_id"].isin(night_store_ids)
]

print("Night orders from non-night-enabled stores:",
      len(invalid_night_stores))

# 5. Recalculate contribution independently
expected_net_revenue = (
    (orders["gmv"] - orders["discount"])
    * costs["gross_margin_on_goods"]
    + orders["delivery_fee"]
    + orders["refund_gmv"]
    * costs["gross_margin_on_goods"]
)

expected_contribution = (
    expected_net_revenue
    - orders["rider_cost_per_order"]
    - costs["packaging_cost_per_order"]
    - orders["store_cost_per_order"]
)

difference = (
    orders["contribution"] - expected_contribution
).abs()

print("\n--- FORMULA RECONCILIATION ---")
print("Maximum calculation difference:", difference.max())

# 6. Contribution by city and hour
print("\n--- CONTRIBUTION BY CITY AND HOUR ---")

hourly = orders.groupby(
    ["city", "order_hour"]
).agg(
    orders=("order_id", "count"),
    total_contribution=("contribution", "sum")
).reset_index()

hourly["contribution_per_order"] = (
    hourly["total_contribution"] / hourly["orders"]
)

print(hourly.to_string(index=False))

# 7. Contribution by rider-cost hour band and city
orders["cost_hour_band"] = pd.cut(
    orders["order_hour"],
    bins=[-1, 3, 5, 21, 23],
    labels=["00-03 Night", "04-05", "06-21", "22-23"],
)

print("\n--- CONTRIBUTION BY COST HOUR BAND AND CITY ---")

band_summary = orders.groupby(
    ["city", "cost_hour_band"],
    observed=False
).agg(
    orders=("order_id", "count"),
    total_contribution=("contribution", "sum")
).reset_index()

band_summary["contribution_per_order"] = (
    band_summary["total_contribution"] / band_summary["orders"]
)

print(band_summary.to_string(index=False))

print("\n========== VALIDATION COMPLETED ==========")