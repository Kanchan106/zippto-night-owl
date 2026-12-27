import pandas as pd

customers = pd.read_csv("data/raw/customers.csv")
assignment = pd.read_csv("data/raw/experiment_assignment.csv")
orders = pd.read_csv("data/processed/contribution_margin_orders.csv")

print("\n========== CONTRIBUTION FILE STRUCTURE ==========")
print(orders.columns.tolist())

# Combine assignment and customer information.
users = assignment.merge(
    customers,
    on="customer_id",
    how="left",
    validate="one_to_one"
)

print("\n========== ASSIGNMENT VALIDATION ==========")
print("Assigned users:", len(users))
print("Unique assigned users:", users["customer_id"].nunique())
print("\nGroup sizes:")
print(users["experiment_group"].value_counts())

print("\n========== CITY BALANCE ==========")
city_counts = pd.crosstab(
    users["city"],
    users["experiment_group"]
)
city_percent = pd.crosstab(
    users["city"],
    users["experiment_group"],
    normalize="columns"
) * 100

print("\nUser counts by city:")
print(city_counts)

print("\nCity distribution within each group (%):")
print(city_percent.round(2))

print("\n========== SIGNUP COHORT BALANCE ==========")
users["signup_date"] = pd.to_datetime(users["signup_date"])
users["signup_month"] = users["signup_date"].dt.to_period("M").astype(str)

signup_counts = pd.crosstab(
    users["signup_month"],
    users["experiment_group"]
)

signup_percent = pd.crosstab(
    users["signup_month"],
    users["experiment_group"],
    normalize="columns"
) * 100

print("\nSignup counts by month:")
print(signup_counts)

print("\nSignup month distribution within each group (%):")
print(signup_percent.round(2))

print("\n========== ORDER CUSTOMER MATCH ==========")
print("Contribution rows:", len(orders))
print("Unique ordering customers:", orders["customer_id"].nunique())
print(
    "Orders whose customers are not assigned:",
    (~orders["customer_id"].isin(users["customer_id"])).sum()
)
