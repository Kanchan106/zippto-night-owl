
import pandas as pd
from pathlib import Path

# --------------------------------------------------
# 1. LOAD RAW DATA
# --------------------------------------------------

orders = pd.read_csv("data/raw/orders.csv")

original_row_count = len(orders)

print("\n========== DATA CLEANING STARTED ==========")
print("Original raw rows:", original_row_count)

# --------------------------------------------------
# 2. STANDARDISE TIMESTAMPS TO IST
# --------------------------------------------------

app_mask = orders["source_system"] == "app"
legacy_mask = orders["source_system"] == "legacy_pos"

app_timestamps = (
    pd.to_datetime(orders.loc[app_mask, "created_at"])
    .dt.tz_localize("Asia/Kolkata")
)

legacy_timestamps = (
    pd.to_datetime(
        orders.loc[legacy_mask, "created_at"],
        utc=True
    ).dt.tz_convert("Asia/Kolkata")
)

orders["created_at_ist"] = pd.Series(
    pd.NaT,
    index=orders.index,
    dtype="datetime64[ns, Asia/Kolkata]"
)

orders.loc[app_mask, "created_at_ist"] = app_timestamps
orders.loc[legacy_mask, "created_at_ist"] = legacy_timestamps

print("\nTimestamp conversion completed.")
print("Missing IST timestamps:", orders["created_at_ist"].isna().sum())


# --------------------------------------------------
# 3. STANDARDISE CITY NAMES
# --------------------------------------------------

city_mapping = {
    "Mumbai": "Mumbai",
    "mumbai": "Mumbai",
    "Bombay": "Mumbai",

    "Bengaluru": "Bengaluru",
    "bengaluru": "Bengaluru",
    "Bangalore": "Bengaluru",
    "BLR": "Bengaluru",

    "Gurugram": "Gurugram",
    "gurugram": "Gurugram",
    "Gurgaon": "Gurugram",

    "Hyderabad": "Hyderabad",
    "hyderabad": "Hyderabad",
    "Hyd": "Hyderabad"
}

# Identify values that do not match our mapping
unmapped_mask = ~orders["city"].isin(city_mapping)

print("\n--- UNMAPPED CITY VALUES ---")
print(
    orders.loc[unmapped_mask, "city"]
    .value_counts(dropna=False)
)

print("\n--- UNMAPPED CITY LABELS (EXACT) ---")
for city in orders.loc[unmapped_mask, "city"].unique():
    print(repr(city))

# Remove leading and trailing spaces before mapping
orders["city"] = orders["city"].str.strip()

# Apply standard city mapping
orders["city"] = orders["city"].map(city_mapping)

print("\n--- STANDARDISED CITY COUNTS ---")
print(orders["city"].value_counts(dropna=False))

if orders["city"].isna().any():
    raise ValueError("Unmapped city values found. Review the city mapping.")
# --------------------------------------------------
# 4. REMOVE DUPLICATE ORDER RECORDS
# --------------------------------------------------

rows_before_dedup = len(orders)

# Prefer the app record when both systems contain
# the same order. Otherwise retain the available row.
orders["source_priority"] = orders["source_system"].map({
    "app": 0,
    "legacy_pos": 1
})

orders = orders.sort_values(
    ["order_id", "source_priority"]
)

orders = orders.drop_duplicates(
    subset="order_id",
    keep="first"
).copy()

orders = orders.drop(columns=["source_priority"])

duplicates_removed = rows_before_dedup - len(orders)

print("\nDuplicate rows removed:", duplicates_removed)
print("Rows after deduplication:", len(orders))
print("Remaining duplicate IDs:", orders["order_id"].duplicated().sum())


# --------------------------------------------------
# 5. SEPARATE TEST AND NON-TEST RECORDS
# --------------------------------------------------

test_rows = orders[orders["is_test"] == True].copy()

analysis_transactions = orders[
    orders["is_test"] == False
].copy()

print("\nTest records excluded:", len(test_rows))
print("Non-test transactions:", len(analysis_transactions))


# --------------------------------------------------
# 6. IDENTIFY REFUNDS
# --------------------------------------------------

analysis_transactions["is_refund"] = (
    analysis_transactions["status"] == "REFUNDED"
)

analysis_transactions["original_order_id"] = (
    analysis_transactions["order_id"]
    .str.replace(r"-R$", "", regex=True)
)

refunds = analysis_transactions[
    analysis_transactions["is_refund"]
].copy()

print("\nRefund records retained:", len(refunds))
print("Refund rows with non-negative GMV:",
      (refunds["gmv"] >= 0).sum())


# --------------------------------------------------
# 7. CREATE DELIVERED-ORDERS DATASET
# --------------------------------------------------

delivered_orders = analysis_transactions[
    analysis_transactions["status"] == "DELIVERED"
].copy()

print("\nDelivered orders:", len(delivered_orders))


# --------------------------------------------------
# 8. ADD TIME-BASED ANALYSIS COLUMNS
# --------------------------------------------------

for df in [analysis_transactions, delivered_orders, refunds]:

    df["order_date"] = df["created_at_ist"].dt.date
    df["order_hour"] = df["created_at_ist"].dt.hour

    df["hour_band"] = df["order_hour"].apply(
        lambda hour: (
            "Night" if 0 <= hour < 4 else "Day"
        )
    )

    df["week"] = (
        df["created_at_ist"].dt.isocalendar().week
    )


# --------------------------------------------------
# 9. SAVE PROCESSED DATASETS
# --------------------------------------------------

output_folder = Path("data/processed")
output_folder.mkdir(parents=True, exist_ok=True)

analysis_transactions.to_csv(
    output_folder / "cleaned_transactions.csv",
    index=False
)

delivered_orders.to_csv(
    output_folder / "delivered_orders.csv",
    index=False
)

refunds.to_csv(
    output_folder / "refunds.csv",
    index=False
)


# --------------------------------------------------
# 10. FINAL DATA QUALITY SUMMARY
# --------------------------------------------------

print("\n========== FINAL CLEANING SUMMARY ==========")

print("Original raw rows:", original_row_count)
print("Duplicate rows removed:", duplicates_removed)
print("Rows after deduplication:", rows_before_dedup - duplicates_removed)
print("Test rows excluded:", len(test_rows))
print("Non-test transactions:", len(analysis_transactions))
print("Refund records retained:", len(refunds))
print("Delivered orders:", len(delivered_orders))

print("\nFinal city values:")
print(sorted(delivered_orders["city"].unique()))

print("\nRemaining duplicate IDs:",
      analysis_transactions["order_id"].duplicated().sum())

print("\nProcessed files saved successfully.")
