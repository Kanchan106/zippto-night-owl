
import pandas as pd

LAUNCH_DATE = pd.Timestamp("2026-09-28")

# --------------------------------------------------
# 1. LOAD DATA
# --------------------------------------------------

delivered = pd.read_csv("data/processed/delivered_orders.csv")
refunds = pd.read_csv("data/processed/refunds.csv")
raw = pd.read_csv("data/raw/orders.csv")

print("\n========== INPUT VALIDATION ==========")
print("Delivered rows:", len(delivered))
print("Refund rows:", len(refunds))

# Use the original order timestamp for all date/hour analysis.
delivered["created_at_ist"] = pd.to_datetime(
    delivered["created_at_ist"],
    utc=True
).dt.tz_convert("Asia/Kolkata")

delivered["order_date"] = delivered["created_at_ist"].dt.date
delivered["order_hour"] = delivered["created_at_ist"].dt.hour

delivered["hour_band"] = delivered["order_hour"].apply(
    lambda h: "Night" if 0 <= h < 4 else "Day"
)

# Post-launch delivered orders only.
post = delivered[
    delivered["created_at_ist"] >= LAUNCH_DATE.tz_localize("Asia/Kolkata")
].copy()

print("Post-launch delivered orders:", len(post))

# --------------------------------------------------
# 2. ATTRIBUTE REFUNDS TO ORIGINAL ORDERS
# --------------------------------------------------

# Match each refund to its original delivered order.
refunds["gmv"] = pd.to_numeric(refunds["gmv"])

refund_totals = (
    refunds.groupby("original_order_id")["gmv"]
    .sum()
    .rename("refund_gmv")
)

post = post.merge(
    refund_totals,
    left_on="order_id",
    right_index=True,
    how="left",
    validate="one_to_one"
)

post["refund_gmv"] = post["refund_gmv"].fillna(0)

# --------------------------------------------------
# 3. Q1 - DELIVERED ORDERS, ALL 16 WEEKS
# --------------------------------------------------

q1 = len(delivered)

# --------------------------------------------------
# 4. Q2 - NET GMV BY CITY SINCE LAUNCH
# --------------------------------------------------

post["net_gmv"] = post["gmv"] + post["refund_gmv"]

q2 = (
    post.groupby("city")
    .agg(
        delivered_orders=("order_id", "count"),
        gross_gmv=("gmv", "sum"),
        refund_gmv=("refund_gmv", "sum"),
        net_gmv=("net_gmv", "sum")
    )
    .sort_values("net_gmv", ascending=False)
)

# --------------------------------------------------
# 5. Q3 - NIGHT ORDER SHARE
# --------------------------------------------------

q3 = (
    post["hour_band"].eq("Night").sum()
    / len(post) * 100
)

# --------------------------------------------------
# 6. Q4 - AOV NIGHT VS DAY
# --------------------------------------------------

q4 = post.groupby("hour_band").agg(
    orders=("order_id", "count"),
    gmv=("gmv", "sum")
)

q4["aov"] = q4["gmv"] / q4["orders"]

# --------------------------------------------------
# 7. Q5 - ON-TIME DELIVERY %
# --------------------------------------------------

post["is_on_time"] = (
    post["delivered_minutes"] <= post["promised_minutes"]
)

q5 = post.groupby("hour_band").agg(
    orders=("order_id", "count"),
    on_time_orders=("is_on_time", "sum")
)

q5["on_time_pct"] = (
    q5["on_time_orders"] / q5["orders"] * 100
)

# --------------------------------------------------
# 8. Q6 - CONTRIBUTION MARGIN PER ORDER
# --------------------------------------------------

contribution = pd.read_csv(
    "data/processed/contribution_margin_orders.csv"
)

q6 = contribution.groupby("hour_band").agg(
    orders=("order_id", "count"),
    total_contribution=("contribution", "sum")
)

q6["contribution_per_order"] = (
    q6["total_contribution"] / q6["orders"]
)

# --------------------------------------------------
# 9. Q7 - CITY WITH MOST NEGATIVE NIGHT CM
# --------------------------------------------------

night_contribution = contribution[
    contribution["hour_band"] == "Night"
]

q7 = night_contribution.groupby("city").agg(
    night_orders=("order_id", "count"),
    total_contribution=("contribution", "sum")
)

q7["contribution_per_order"] = (
    q7["total_contribution"] / q7["night_orders"]
)

q7 = q7.sort_values("contribution_per_order")

# --------------------------------------------------
# 10. Q8 - NIGHT REPEAT RATE
# --------------------------------------------------

night_orders = post[
    post["hour_band"] == "Night"
]

customer_night_orders = (
    night_orders.groupby("customer_id")
    .size()
)

q8_customers = len(customer_night_orders)
q8_repeat_customers = (
    customer_night_orders >= 2
).sum()

q8 = q8_repeat_customers / q8_customers * 100

# --------------------------------------------------
# 11. Q9 - REFUND RATE NIGHT VS DAY
# --------------------------------------------------

q9 = post.groupby("hour_band").agg(
    gross_gmv=("gmv", "sum"),
    refund_gmv=("refund_gmv", "sum")
)

q9["refund_rate_pct"] = (
    q9["refund_gmv"].abs() / q9["gross_gmv"] * 100
)

# --------------------------------------------------
# 12. Q10 - DUPLICATE RAW ORDER ROWS
# --------------------------------------------------

q10 = raw["order_id"].duplicated().sum()

# --------------------------------------------------
# 13. Q11 - RAW UTC-STAMPED TIMESTAMPS
# --------------------------------------------------

q11 = (
    raw["created_at"]
    .astype(str)
    .str.endswith("Z")
    .sum()
)

# --------------------------------------------------
# 14. PRINT RESULTS
# --------------------------------------------------

print("\n========== Q1 ==========")
print("Delivered orders across all 16 weeks:", q1)

print("\n========== Q2 ==========")
print(q2.round(2).to_string())

print("\n========== Q3 ==========")
print("Night order share (%):", round(q3, 2))

print("\n========== Q4 ==========")
print(q4.round(2).to_string())

print("\n========== Q5 ==========")
print(q5.round(2).to_string())

print("\n========== Q6 ==========")
print(q6.round(2).to_string())

print("\n========== Q7 ==========")
print(q7.round(2).to_string())
print("Most negative city:", q7.index[0])

print("\n========== Q8 ==========")
print("Customers with at least one night order:", q8_customers)
print("Customers with at least two night orders:", q8_repeat_customers)
print("Night repeat rate (%):", round(q8, 2))

print("\n========== Q9 ==========")
print(q9.round(2).to_string())

print("\n========== Q10 ==========")
print("Duplicate raw rows removed:", q10)

print("\n========== Q11 ==========")
print("Raw UTC-stamped timestamps:", q11)

# --------------------------------------------------
# 15. SAVE TABLES
# --------------------------------------------------

q2.to_csv("reports/q2_net_gmv_by_city.csv")
q4.to_csv("reports/q4_aov_by_hour_band.csv")
q5.to_csv("reports/q5_on_time_by_hour_band.csv")
q6.to_csv("reports/q6_contribution_by_hour_band.csv")
q7.to_csv("reports/q7_night_contribution_by_city.csv")
q9.to_csv("reports/q9_refund_rate_by_hour_band.csv")

print("\nQuestion calculation files saved.")
