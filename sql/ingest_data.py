import os
import sqlite3
import pandas as pd

print("⏳ Establishing database connection and preparing migration...")

# Paths to our files
csv_path = os.path.join("data", "upi_transactions.csv")
schema_path = os.path.join("sql", "schema.sql")
db_path = os.path.join("data", "upi_analytics.db")  # This will create a local DB file

# 1. Read the CSV data we generated in Session 1
if not os.path.exists(csv_path):
    raise FileNotFoundError(
        f"❌ Could not find {csv_path}. Please run generate_data.py first!"
    )

df = pd.read_csv(csv_path)

# 2. Connect to SQLite (Creates the file if it doesn't exist)
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# 3. Read and execute schema.sql to build the table structural blueprint
with open(schema_path, "r") as schema_file:
    sql_script = schema_file.read()

# SQLite executes multiple statements using executescript
cursor.executescript(sql_script)
print("✅ SQL Schema applied successfully. Table structure created.")

# 4. Ingest the data from Pandas DataFrame into SQL
print(f"📦 Ingesting {len(df)} records into the SQL database...")
df.to_sql("upi_transactions", conn, if_exists="append", index=False)

# Commit changes and close connection safely
conn.commit()
conn.close()

print(f"🎉 Success! Data completely ingested into database.")
print(f"📂 Database file location: {db_path}")