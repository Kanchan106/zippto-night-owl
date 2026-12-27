
import pandas as pd

# Load the original dataset
orders = pd.read_csv("data/raw/orders.csv")

# 1. Check order statuses
print("\n--- ORDER STATUS COUNTS ---")
print(orders["status"].value_counts(dropna=False))

# 2. Check city spellings
print("\n--- CITY VALUES ---")
print(orders["city"].value_counts(dropna=False))

# 3. Check source systems
print("\n--- SOURCE SYSTEM COUNTS ---")
print(orders["source_system"].value_counts(dropna=False))

# 4. Check test orders
print("\n--- TEST ORDER COUNTS ---")
print(orders["is_test"].value_counts(dropna=False))

# 5. Check duplicate order IDs
print("\n--- DUPLICATE ORDER IDS ---")
print("Rows belonging to duplicate IDs:",
      orders["order_id"].duplicated(keep=False).sum())

print("Extra duplicate rows:",
      orders["order_id"].duplicated().sum())

# 6. Check negative GMV rows
print("\n--- NEGATIVE GMV ROWS ---")
print(orders[orders["gmv"] < 0][
    ["order_id", "status", "gmv", "discount"]
].head(10))

# 7. Check refund rows
print("\n--- REFUND ROWS ---")
print(orders[orders["status"] == "REFUNDED"][
    ["order_id", "customer_id", "status", "gmv", "discount"]
].head(10))

# 8. Inspect timestamp examples by source system
print("\n--- TIMESTAMP EXAMPLES ---")
for source, group in orders.groupby("source_system"):
    print(f"\nSource: {source}")
    print(group["created_at"].head(5).to_string(index=False))

# 9. Inspect repeated order IDs in detail

duplicate_rows = orders[
    orders["order_id"].duplicated(keep=False)
].sort_values("order_id")

print("\n--- DUPLICATE RECORD DETAILS ---")

print(
    duplicate_rows[
        ["order_id", "status", "gmv", "discount",
         "created_at", "source_system", "is_test"]
    ].head(30).to_string(index=False)
)


# 10. Check whether duplicate rows are exact copies

print("\n--- EXACT DUPLICATE ROWS ---")

print(
    "Exact duplicate rows:",
    orders.duplicated().sum()
)


# 11. Check how many duplicate IDs have different statuses

print("\n--- STATUS COMBINATIONS FOR DUPLICATE IDs ---")

duplicate_statuses = (
    duplicate_rows.groupby("order_id")["status"]
    .nunique()
)

print(duplicate_statuses.value_counts().sort_index())


# 12. Check whether duplicate IDs have different GMV values

print("\n--- GMV VARIATIONS FOR DUPLICATE IDs ---")

gmv_variations = (
    duplicate_rows.groupby("order_id")["gmv"]
    .nunique()
)

print(gmv_variations.value_counts().sort_index())

# 13. Normalize all timestamps to IST

app_mask = orders["source_system"] == "app"
legacy_mask = orders["source_system"] == "legacy_pos"

# Parse app timestamps and localize them to IST
app_timestamps = (
    pd.to_datetime(orders.loc[app_mask, "created_at"])
    .dt.tz_localize("Asia/Kolkata")
)

# Parse legacy POS timestamps as UTC and convert to IST
legacy_timestamps = (
    pd.to_datetime(
        orders.loc[legacy_mask, "created_at"],
        utc=True
    )
    .dt.tz_convert("Asia/Kolkata")
)

# Create a consistent timezone-aware column
orders["created_at_ist"] = pd.Series(
    pd.NaT,
    index=orders.index,
    dtype="datetime64[ns, Asia/Kolkata]"
)

orders.loc[app_mask, "created_at_ist"] = app_timestamps
orders.loc[legacy_mask, "created_at_ist"] = legacy_timestamps


# 14. Compare duplicate records after timestamp normalization

duplicate_rows = orders[
    orders["order_id"].duplicated(keep=False)
].copy()

comparison_columns = [
    col for col in orders.columns
    if col not in ["created_at", "source_system"]
]

variations = (
    duplicate_rows.groupby("order_id")[comparison_columns]
    .nunique(dropna=False)
)

varying_ids = variations.gt(1).any(axis=1)

print("\n--- DUPLICATE GROUP SIZE ---")
print(duplicate_rows.groupby("order_id").size().value_counts())

print("\n--- DUPLICATE BUSINESS FIELD COMPARISON ---")
print("Duplicate IDs checked:", len(variations))
print("IDs with matching business fields:", (~varying_ids).sum())
print("IDs with differing business fields:", varying_ids.sum())

if varying_ids.any():
    print("\n--- EXAMPLES WITH DIFFERENCES ---")

    differing_ids = varying_ids[varying_ids].index[:5]

    print(
        duplicate_rows[
            duplicate_rows["order_id"].isin(differing_ids)
        ][
            ["order_id", "source_system", "created_at",
             "created_at_ist", "city", "gmv", "discount",
             "delivery_fee", "status"]
        ].to_string(index=False)
    )

    # 15. Identify which columns differ across duplicate IDs

print("\n--- DIFFERING COLUMNS ---")

for column in comparison_columns:

    different_count = (
        duplicate_rows.groupby("order_id")[column]
        .nunique(dropna=False)
        .gt(1)
        .sum()
    )

    if different_count > 0:
        print(f"{column}: {different_count} duplicate IDs")


# 16. Inspect examples of city variations

print("\n--- CITY VARIATIONS IN DUPLICATE GROUPS ---")

city_variations = (
    duplicate_rows.groupby("order_id")["city"]
    .nunique()
    .gt(1)
)

city_ids = city_variations[city_variations].index[:10]

print(
    duplicate_rows[
        duplicate_rows["order_id"].isin(city_ids)
    ][["order_id", "city", "source_system", "created_at_ist"]]
    .sort_values("order_id")
    .to_string(index=False)
)