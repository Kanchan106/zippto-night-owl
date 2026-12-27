import pandas as pd

print("\n========== NIGHT ACTIVITY INSPECTION ==========")

# 1. LOAD DATA
orders = pd.read_csv("data/processed/delivered_orders.csv")
stores = pd.read_csv("data/raw/stores.csv")

# 2. CONVERT TIMESTAMP
orders["created_at_ist"] = pd.to_datetime(
    orders["created_at_ist"],
    utc=True
).dt.tz_convert("Asia/Kolkata")

# 3. FILTER SINCE LAUNCH
launch_date = pd.Timestamp("2026-09-28", tz="Asia/Kolkata")

orders = orders[
    orders["created_at_ist"] >= launch_date
].copy()

# 4. IDENTIFY NIGHT ORDERS
orders["order_date"] = orders["created_at_ist"].dt.date
orders["order_hour"] = orders["created_at_ist"].dt.hour

night_orders = orders[
    orders["order_hour"].between(0, 3)
].copy()

# 5. INSPECT DATE RANGE
start_date = pd.Timestamp("2026-09-28").date()
end_date = orders["order_date"].max()

nights = pd.date_range(start_date, end_date, freq="D").date

print("\n--- DATE RANGE ---")
print("Launch date:", start_date)
print("Last delivered order date:", end_date)
print("Number of calendar nights:", len(nights))

# 6. NIGHT-ENABLED STORES
night_stores = stores[
    stores["night_enabled"] == True
].copy()

print("\n--- NIGHT-ENABLED STORES BY CITY ---")
print(night_stores.groupby("city")["store_id"].count())

# 7. COUNT ORDERS PER STORE-NIGHT
store_night_orders = (
    night_orders.groupby(
        ["store_id", "order_date"]
    )
    .size()
    .reset_index(name="night_orders")
)

# 8. BUILD ALL POSSIBLE STORE-NIGHT COMBINATIONS
all_store_nights = pd.MultiIndex.from_product(
    [night_stores["store_id"], nights],
    names=["store_id", "order_date"]
).to_frame(index=False)

# 9. JOIN ACTUAL ORDERS
store_night_activity = all_store_nights.merge(
    store_night_orders,
    on=["store_id", "order_date"],
    how="left"
)

store_night_activity["night_orders"] = (
    store_night_activity["night_orders"].fillna(0).astype(int)
)

# 10. INSPECT ZERO-ORDER NIGHTS
zero_order_nights = store_night_activity[
    store_night_activity["night_orders"] == 0
]

print("\n--- STORE-NIGHT VALIDATION ---")
print("Total possible store-nights:", len(store_night_activity))
print("Store-nights with orders:", (store_night_activity["night_orders"] > 0).sum())
print("Store-nights with zero orders:", len(zero_order_nights))
print("Total night orders:", len(night_orders))

print("\n--- ZERO-ORDER NIGHTS BY CITY ---")
zero_details = zero_order_nights.merge(
    stores[["store_id", "city"]],
    on="store_id",
    how="left"
)

print(zero_details.groupby("city").size())

print("\n========== INSPECTION COMPLETED ==========")