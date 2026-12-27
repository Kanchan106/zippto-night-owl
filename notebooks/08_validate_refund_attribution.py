import pandas as pd

transactions = pd.read_csv(
    "data/processed/cleaned_transactions.csv"
)

refunds = transactions[
    transactions["status"] == "REFUNDED"
].copy()

originals = transactions[
    transactions["status"] != "REFUNDED"
].copy()

# Match each refund to its original order
check = refunds.merge(
    originals[
        [
            "order_id",
            "created_at_ist",
            "city",
            "store_id",
            "gmv"
        ]
    ],
    left_on="original_order_id",
    right_on="order_id",
    how="left",
    suffixes=("_refund", "_original"),
    indicator=True
)

print("\n========== REFUND ATTRIBUTION VALIDATION ==========")

print("\n--- MATCH STATUS ---")
print(check["_merge"].value_counts())

# Compare refund timestamp with original order timestamp
refund_time = pd.to_datetime(check["created_at_ist_refund"], utc=True)
original_time = pd.to_datetime(check["created_at_ist_original"], utc=True)

time_difference = (
    refund_time - original_time
).dt.total_seconds() / 3600

print("\n--- REFUND TIMESTAMP DIFFERENCE (HOURS) ---")
print(time_difference.describe())

print("\nRefunds with same timestamp as original:",
      (time_difference == 0).sum())

print("Refunds with different timestamp:",
      (time_difference != 0).sum())

print("\n--- REFUND VS ORIGINAL CITY ---")
print(
    (check["city_refund"] == check["city_original"])
    .value_counts(dropna=False)
)

print("\n--- SAMPLE MATCHED RECORDS ---")
print(
    check[
        [
            "original_order_id",
            "created_at_ist_refund",
            "created_at_ist_original",
            "city_refund",
            "city_original",
            "gmv_refund",
            "gmv_original"
        ]
    ].head(15).to_string(index=False)
)

print("\n========== VALIDATION COMPLETED ==========")