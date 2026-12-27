import pandas as pd
import json

print("\n========== VALIDATION AND COST INSPECTION ==========")

# 1. LOAD CLEANED DATA
transactions = pd.read_csv("data/processed/cleaned_transactions.csv")
delivered = pd.read_csv("data/processed/delivered_orders.csv")
refunds = pd.read_csv("data/processed/refunds.csv")

# 2. VERIFY REFUND LINKS
print("\n--- REFUND VALIDATION ---")

refunds["original_order_id"] = (
    refunds["order_id"].str.replace(r"-R$", "", regex=True)
)

original_orders = transactions[
    transactions["status"] != "REFUNDED"
]

original_order_ids = set(original_orders["order_id"])

refunds["parent_found"] = refunds["original_order_id"].isin(
    original_order_ids
)

print("Total refund records:", len(refunds))
print("Unique original order IDs:", refunds["original_order_id"].nunique())
print("Refunds with matching original order:", refunds["parent_found"].sum())
print("Refunds without matching original order:", (~refunds["parent_found"]).sum())

# 3. CHECK TEST ORDER COUNTS IN RAW DATA
raw = pd.read_csv("data/raw/orders.csv")

print("\n--- TEST ORDER VALIDATION ---")
print("Raw test rows:", raw["is_test"].sum())
print(
    "Unique test order IDs:",
    raw.loc[raw["is_test"] == True, "order_id"].nunique()
)

# 4. INSPECT COST SHEET
print("\n--- COST SHEET JSON ---")

with open("data/raw/cost_sheet.json", "r") as file:
    cost_sheet = json.load(file)

print(json.dumps(cost_sheet, indent=4))

# 5. INSPECT RIDER COST BY HOUR
print("\n--- RIDER COST BY HOUR ---")

rider_cost = pd.read_csv("data/raw/cost_rider_by_hour.csv")

print("Shape:", rider_cost.shape)
print("Columns:", rider_cost.columns.tolist())
print(rider_cost.to_string(index=False))

print("\n========== INSPECTION COMPLETED ==========")