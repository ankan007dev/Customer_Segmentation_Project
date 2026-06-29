import os
import sqlite3
import pandas as pd

# Set up directory paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DATA_DIR = os.path.join(BASE_DIR, "data", "raw")
PROCESSED_DATA_DIR = os.path.join(BASE_DIR, "data", "processed")
os.makedirs(PROCESSED_DATA_DIR, exist_ok=True)

# Define database path
DB_PATH = os.path.join(PROCESSED_DATA_DIR, "ecommerce_analytics.db")

print("--- Step 1: Initializing SQLite Database Engine ---")
conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

print("--- Step 2: Loading Raw CSV Data into SQL Tables ---")
# Read raw CSV data into Pandas DataFrames
df_customers = pd.read_csv(os.path.join(RAW_DATA_DIR, "customers.csv"))
df_products = pd.read_csv(os.path.join(RAW_DATA_DIR, "products.csv"))
df_orders = pd.read_csv(os.path.join(RAW_DATA_DIR, "orders.csv"))
df_order_details = pd.read_csv(os.path.join(RAW_DATA_DIR, "order_details.csv"))

# Write DataFrames directly into SQL tables
df_customers.to_sql("Customers", conn, if_exists="replace", index=False)
df_products.to_sql("Products", conn, if_exists="replace", index=False)
df_orders.to_sql("Orders", conn, if_exists="replace", index=False)
df_order_details.to_sql("OrderDetails", conn, if_exists="replace", index=False)

print("Tables created successfully: Customers, Products, Orders, OrderDetails.")

print("\n--- Step 3: Executing RFM Segmentation Query ---")
# Load the RFM query from the SQL file
sql_file_path = os.path.join(BASE_DIR, "scripts", "rfm_analysis.sql")
with open(sql_file_path, "r") as sql_file:
    rfm_query = sql_file.read()

# Run query and store directly back into a processed CSV for Power BI ingestion
df_rfm_output = pd.read_sql_query(rfm_query, conn)
output_csv_path = os.path.join(PROCESSED_DATA_DIR, "rfm_segmented_customers.csv")
df_rfm_output.to_csv(output_csv_path, index=False)

print(f"Success! RFM analysis compiled. Data saved to: {output_csv_path}")

# Close database connection
conn.close()