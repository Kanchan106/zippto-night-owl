import pandas as pd

refunds = pd.read_csv("data/processed/refunds.csv")
delivered = pd.read_csv("data/processed/delivered_orders.csv")

print("\n--- REFUND COLUMNS ---")
print(refunds.columns.tolist())

print("\n--- REFUND SAMPLE ---")
print(refunds.head(10).to_string(index=False))

print("\n--- REFUND FINANCIAL TOTALS ---")
print(refunds[["gmv", "discount", "delivery_fee"]].sum())

print("\n--- DELIVERED FINANCIAL TOTALS ---")
print(delivered[["gmv", "discount", "delivery_fee"]].sum())

print("\n--- REFUND STATUS COUNTS ---")
print(refunds["status"].value_counts())

print("\n--- REFUND TIMESTAMP SAMPLE ---")
print(refunds[["order_id", "created_at_ist"]].head(10).to_string(index=False))