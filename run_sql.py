
import duckdb

# Create a DuckDB connection
con = duckdb.connect()

# Read the SQL file
with open("sql/answers.sql", "r", encoding="utf-8") as file:
    sql_script = file.read()

# Split the SQL file into individual statements
queries = sql_script.split(";")

print("\n========== ZIPPTO SQL ANALYSIS ==========\n")

query_number = 0

for query in queries:
    query = query.strip()

    if not query:
        continue

    query_number += 1

    print(f"\n---------- QUERY {query_number} ----------")

    result = con.execute(query).fetchall()

    for row in result:
        print(row)

print("\n========== SQL EXECUTION COMPLETED ==========")

con.close()
