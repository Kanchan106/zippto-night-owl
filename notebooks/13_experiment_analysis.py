
import pandas as pd
import numpy as np
from scipy import stats
from statsmodels.stats.proportion import proportions_ztest
from scipy.stats import chi2_contingency

# --------------------------------------------------
# 1. LOAD AND PREPARE DATA
# --------------------------------------------------

customers = pd.read_csv("data/raw/customers.csv")
assignment = pd.read_csv("data/raw/experiment_assignment.csv")
orders = pd.read_csv("data/processed/contribution_margin_orders.csv")

users = assignment.merge(
    customers,
    on="customer_id",
    how="left",
    validate="one_to_one"
)

orders["order_date"] = pd.to_datetime(orders["order_date"])

# Only night orders are used for this experiment analysis.
night = orders[orders["hour_band"] == "Night"].copy()

# Attach each order to its assigned experiment group.
night = night.merge(
    assignment[["customer_id", "experiment_group"]],
    on="customer_id",
    how="left",
    validate="many_to_one"
)

# --------------------------------------------------
# 2. CREATE ONE ROW PER ASSIGNED USER
# --------------------------------------------------

user_metrics = users[["customer_id", "experiment_group"]].copy()

order_metrics = night.groupby("customer_id").agg(
    night_orders=("order_id", "count"),
    night_gmv=("gmv", "sum"),
    night_contribution=("contribution", "sum")
).reset_index()

user_metrics = user_metrics.merge(
    order_metrics,
    on="customer_id",
    how="left",
    validate="one_to_one"
)

# Users with no night orders must have zero values.
metric_columns = [
    "night_orders",
    "night_gmv",
    "night_contribution"
]

user_metrics[metric_columns] = (
    user_metrics[metric_columns].fillna(0)
)

user_metrics["night_converter"] = (
    user_metrics["night_orders"] > 0
).astype(int)

# --------------------------------------------------
# 3. SUMMARY BY EXPERIMENT GROUP
# --------------------------------------------------

summary = user_metrics.groupby("experiment_group").agg(
    assigned_users=("customer_id", "count"),
    night_converters=("night_converter", "sum"),
    night_orders=("night_orders", "sum"),
    night_gmv=("night_gmv", "sum"),
    total_night_contribution=("night_contribution", "sum"),
    avg_night_orders_per_user=("night_orders", "mean"),
    avg_night_gmv_per_user=("night_gmv", "mean"),
    avg_contribution_per_user=("night_contribution", "mean")
).reset_index()

summary["night_conversion_pct"] = (
    summary["night_converters"] /
    summary["assigned_users"] * 100
)

summary["night_aov"] = (
    summary["night_gmv"] / summary["night_orders"]
)

summary["contribution_per_night_order"] = (
    summary["total_night_contribution"] /
    summary["night_orders"]
)

print("\n========== EXPERIMENT GROUP SUMMARY ==========")
print(summary.round(3).to_string(index=False))

# --------------------------------------------------
# 4. STATISTICAL SIGNIFICANCE
# --------------------------------------------------

control = user_metrics[
    user_metrics["experiment_group"] == "control"
]

treatment = user_metrics[
    user_metrics["experiment_group"] == "free_delivery"
]

print("\n========== SIGNIFICANCE TESTS ==========")

# Conversion: two-proportion z-test.
successes = np.array([
    treatment["night_converter"].sum(),
    control["night_converter"].sum()
])

sample_sizes = np.array([
    len(treatment),
    len(control)
])

z_stat, conversion_p = proportions_ztest(
    successes,
    sample_sizes
)

print("\nNight conversion:")
print("Z statistic:", round(z_stat, 4))
print("P-value:", round(conversion_p, 6))

# User-level metrics: Welch's t-test.
for column in [
    "night_orders",
    "night_gmv",
    "night_contribution"
]:
    result = stats.ttest_ind(
        treatment[column],
        control[column],
        equal_var=False
    )

    print(f"\n{column}:")
    print("Treatment mean:", round(treatment[column].mean(), 4))
    print("Control mean:", round(control[column].mean(), 4))
    print("P-value:", round(result.pvalue, 6))

# --------------------------------------------------
# 5. BOOTSTRAP CONFIDENCE INTERVALS
# --------------------------------------------------

rng = np.random.default_rng(42)
iterations = 2000

def bootstrap_difference(column):
    treatment_values = treatment[column].to_numpy()
    control_values = control[column].to_numpy()

    differences = []

    for _ in range(iterations):
        t_sample = rng.choice(
            treatment_values,
            size=len(treatment_values),
            replace=True
        )

        c_sample = rng.choice(
            control_values,
            size=len(control_values),
            replace=True
        )

        differences.append(
            t_sample.mean() - c_sample.mean()
        )

    return np.percentile(differences, [2.5, 97.5])

print("\n========== 95% BOOTSTRAP CONFIDENCE INTERVALS ==========")

for column in [
    "night_orders",
    "night_gmv",
    "night_contribution"
]:
    ci = bootstrap_difference(column)

    difference = (
        treatment[column].mean() -
        control[column].mean()
    )

    print(f"\n{column}:")
    print("Difference:", round(difference, 4))
    print("95% CI:", tuple(np.round(ci, 4)))

# --------------------------------------------------
# 6. AOV COMPARISON
# --------------------------------------------------

def bootstrap_aov(group_name):
    group_orders = night[
        night["experiment_group"] == group_name
    ]

    customer_ids = users.loc[
        users["experiment_group"] == group_name,
        "customer_id"
    ].to_numpy()

    # Create per-user GMV and order totals.
    per_user = group_orders.groupby("customer_id").agg(
        gmv=("gmv", "sum"),
        order_count=("order_id", "count")
    )

    per_user = per_user.reindex(
        customer_ids,
        fill_value=0
    )

    values = []

    for _ in range(iterations):
        sample_indices = rng.integers(
            0, len(per_user), len(per_user)
        )

        sample = per_user.iloc[sample_indices]

        total_orders = sample["order_count"].sum()

        if total_orders > 0:
            values.append(
                sample["gmv"].sum() / total_orders
            )

    return np.percentile(values, [2.5, 97.5])

print("\n========== AOV CONFIDENCE INTERVALS ==========")

for group_name in ["control", "free_delivery"]:
    print(
        group_name,
        "95% CI:",
        np.round(bootstrap_aov(group_name), 2)
    )

# --------------------------------------------------
# 7. WEEKLY NOVELTY / TREND
# --------------------------------------------------

night["week_start"] = (
    night["order_date"]
    .dt.to_period("W-SUN")
    .dt.start_time
)

weekly_orders = night.groupby(
    ["week_start", "experiment_group"]
).agg(
    night_orders=("order_id", "count"),
    night_gmv=("gmv", "sum"),
    night_contribution=("contribution", "sum")
).reset_index()

weekly = weekly_orders.merge(
    users.groupby("experiment_group").size().rename(
        "assigned_users"
    ),
    on="experiment_group"
)

weekly["night_orders_per_assigned_user"] = (
    weekly["night_orders"] / weekly["assigned_users"]
)

weekly["night_gmv_per_assigned_user"] = (
    weekly["night_gmv"] / weekly["assigned_users"]
)

print("\n========== WEEKLY EXPERIMENT TREND ==========")
print(weekly.round(3).to_string(index=False))

# --------------------------------------------------
# 8. SAVE OUTPUTS
# --------------------------------------------------

summary.to_csv(
    "reports/experiment_group_summary.csv",
    index=False
)

weekly.to_csv(
    "reports/experiment_weekly_trend.csv",
    index=False
)

user_metrics.to_csv(
    "data/processed/experiment_user_metrics.csv",
    index=False
)

print("\nExperiment analysis files saved successfully.")
