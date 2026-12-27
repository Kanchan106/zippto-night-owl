
import pandas as pd

# Step 1: Define the location of the orders dataset
file_path = "data/raw/orders.csv"

# Step 2: Read the CSV file
orders = pd.read_csv(file_path)

# Step 3: Display the number of rows and columns
print("\n--- DATASET SHAPE ---")
print(orders.shape)

# Step 4: Display all column names
print("\n--- COLUMN NAMES ---")
print(orders.columns.tolist())

# Step 5: Display data types and non-null counts
print("\n--- DATASET INFORMATION ---")
orders.info()

# Step 6: Count missing values in each column
print("\n--- MISSING VALUES ---")
print(orders.isnull().sum())

# Step 7: Display the first five records
print("\n--- FIRST FIVE RECORDS ---")
print(orders.head())
