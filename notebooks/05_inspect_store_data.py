import pandas as pd

# Load store data
stores = pd.read_csv("data/raw/stores.csv")

print("\n--- STORE DATA SHAPE ---")
print(stores.shape)

print("\n--- STORE COLUMNS ---")
print(stores.columns.tolist())

print("\n--- STORE DATA TYPES ---")
print(stores.info())

print("\n--- FIRST 10 STORES ---")
print(stores.head(10).to_string(index=False))

print("\n--- MISSING VALUES ---")
print(stores.isnull().sum())

print("\n--- UNIQUE VALUES IN EACH COLUMN ---")
for column in stores.columns:
    print(f"\n{column}:")
    print(stores[column].value_counts(dropna=False).head(20))