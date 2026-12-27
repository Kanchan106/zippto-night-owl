import pandas as pd

files = {
    "CUSTOMERS": "data/raw/customers.csv",
    "EXPERIMENT ASSIGNMENT": "data/raw/experiment_assignment.csv",
    "RIDERS": "data/raw/riders.csv",
}

for name, path in files.items():
    df = pd.read_csv(path)

    print(f"\n========== {name} ==========")
    print("Shape:", df.shape)
    print("\nColumns:")
    print(df.columns.tolist())

    print("\nData types:")
    print(df.dtypes)

    print("\nFirst 5 rows:")
    print(df.head().to_string(index=False))

    print("\nMissing values:")
    print(df.isna().sum().to_string())

    print("\nDuplicate rows:", df.duplicated().sum())

    if name == "EXPERIMENT ASSIGNMENT":
        print("\nUnique values in each column:")
        for column in df.columns:
            print(f"\n{column}:")
            print(df[column].value_counts(dropna=False).head(20))