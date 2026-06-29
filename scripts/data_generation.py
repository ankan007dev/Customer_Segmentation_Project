import os
import random
import pandas as pd
from faker import Faker
from datetime import datetime, timedelta

# Initialize Faker and seed for reproducibility
fake = Faker()
Faker.seed(42)
random.seed(42)

# Set up paths relative to project layout
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DATA_DIR = os.path.join(BASE_DIR, "data", "raw")
os.makedirs(RAW_DATA_DIR, exist_ok=True)

# ----------------------------------------------------------------
# 1. GENERATE PRODUCTS (Dimension Table)
# ----------------------------------------------------------------
categories = {
    "Electronics": ["Wireless Headphones", "Mechanical Keyboard", "Ergonomic Mouse", "Smart Watch"],
    "Apparel": ["Leather Jacket", "Running Shoes", "Denim Jeans", "Cotton Hoodie"],
    "Home Goods": ["Desk Lamp", "Coffee Maker", "Memory Foam Pillow", "Scented Candle"]
}

product_records = []
product_id_counter = 101

for category, items in categories.items():
    for item in items:
        product_records.append({
            "ProductID": product_id_counter,
            "ProductName": item,
            "Category": category,
            "Price": round(random.uniform(15.0, 250.0), 2)
        })
        product_id_counter += 1

df_products = pd.DataFrame(product_records)

# ----------------------------------------------------------------
# 2. GENERATE CUSTOMERS (Dimension Table)
# ----------------------------------------------------------------
num_customers = 250
customer_records = []
# Fixed timeline context setting analysis framework at mid-2026
end_date = datetime(2026, 5, 30)
start_date = end_date - timedelta(days=365)

for cid in range(1, num_customers + 1):
    join_date = fake.date_between(start_date=start_date, end_date=end_date)
    customer_records.append({
        "CustomerID": cid,
        "CustomerName": fake.name(),
        "JoinDate": join_date,
        "Country": random.choices(["USA", "Canada", "UK", "Germany", "India"], weights=[40, 15, 15, 15, 15])[0]
    })

df_customers = pd.DataFrame(customer_records)

# ----------------------------------------------------------------
# 3. GENERATE ORDERS & ORDER DETAILS (Fact Tables)
# ----------------------------------------------------------------
order_records = []
order_details_records = []
order_id_counter = 10001
order_detail_id_counter = 50001

for _, customer in df_customers.iterrows():
    # Artificially segment behavior profiles to make data interesting
    behavior_profile = random.choice(["champion", "loyal", "at_risk", "new", "regular"])
    
    if behavior_profile == "champion":
        num_orders = random.randint(6, 12)
        days_range = 60  # Active recently
    elif behavior_profile == "loyal":
        num_orders = random.randint(4, 7)
        days_range = 120
    elif behavior_profile == "at_risk":
        num_orders = random.randint(3, 5)
        days_range = 300  # Hasn't bought lately
    elif behavior_profile == "new":
        num_orders = 1
        days_range = 20   # Brand new purchase
    else:
        num_orders = random.randint(1, 3)
        days_range = 180

    customer_start_date = datetime.combine(customer["JoinDate"], datetime.min.time())
    
    for _ in range(num_orders):
        # Calculate sequential timeline bounds
        days_diff = (end_date - customer_start_date).days
        if days_diff <= 0:
            order_date = end_date
        else:
            if behavior_profile in ["at_risk", "lost"]:
                order_date = customer_start_date + timedelta(days=random.randint(0, min(days_diff, 100)))
            else:
                order_date = end_date - timedelta(days=random.randint(0, min(days_diff, days_range)))

        # Determine transaction item counts
        num_items = random.randint(1, 4)
        order_total = 0.0
        
        for _ in range(num_items):
            selected_product = random.choice(product_records)
            qty = random.randint(1, 3)
            unit_price = selected_product["Price"]
            line_total = qty * unit_price
            order_total += line_total
            
            order_details_records.append({
                "OrderDetailID": order_detail_id_counter,
                "OrderID": order_id_counter,
                "ProductID": selected_product["ProductID"],
                "Quantity": qty,
                "UnitPrice": unit_price
            })
            order_detail_id_counter += 1
            
        order_records.append({
            "OrderID": order_id_counter,
            "CustomerID": customer["CustomerID"],
            "OrderDate": order_date.strftime("%Y-%m-%d"),
            "TotalAmount": round(order_total, 2)
        })
        order_id_counter += 1

df_orders = pd.DataFrame(order_records)
df_order_details = pd.DataFrame(order_details_records)

# Save arrays directly to target data layer
df_products.to_csv(os.path.join(RAW_DATA_DIR, "products.csv"), index=False)
df_customers.to_csv(os.path.join(RAW_DATA_DIR, "customers.csv"), index=False)
df_orders.to_csv(os.path.join(RAW_DATA_DIR, "orders.csv"), index=False)
df_order_details.to_csv(os.path.join(RAW_DATA_DIR, "order_details.csv"), index=False)

print(f"Success! Generated raw transaction files inside: {RAW_DATA_DIR}")