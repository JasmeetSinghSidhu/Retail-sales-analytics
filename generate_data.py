"""
generate_data.py
Generates a realistic SYNTHETIC retail sales dataset for the portfolio project.
This is clearly a self-generated dataset (common practice for learning/portfolio
projects) - not real company data. Seeded for reproducibility.
"""
import numpy as np
import pandas as pd

np.random.seed(42)

regions = ["North", "South", "East", "West", "Central"]
categories = {
    "Electronics": ["Smartphone", "Laptop", "Headphones", "Smartwatch", "Tablet"],
    "Apparel": ["T-Shirt", "Jeans", "Jacket", "Shoes", "Cap"],
    "Home & Kitchen": ["Mixer Grinder", "Cookware Set", "Vacuum Cleaner", "Table Lamp"],
    "Groceries": ["Rice Pack", "Cooking Oil", "Snacks Combo", "Tea Pack"],
    "Beauty": ["Face Wash", "Shampoo", "Perfume", "Skin Cream"],
}
price_ranges = {
    "Smartphone": (8000, 45000), "Laptop": (25000, 90000), "Headphones": (500, 5000),
    "Smartwatch": (1500, 12000), "Tablet": (9000, 35000),
    "T-Shirt": (300, 1200), "Jeans": (800, 2500), "Jacket": (1200, 4000),
    "Shoes": (900, 4500), "Cap": (150, 600),
    "Mixer Grinder": (1500, 5000), "Cookware Set": (1000, 6000),
    "Vacuum Cleaner": (3000, 15000), "Table Lamp": (400, 2500),
    "Rice Pack": (200, 900), "Cooking Oil": (150, 700),
    "Snacks Combo": (100, 500), "Tea Pack": (80, 400),
    "Face Wash": (100, 600), "Shampoo": (150, 800), "Perfume": (500, 4000), "Skin Cream": (150, 1200),
}

n_rows = 6000
dates = pd.date_range("2024-01-01", "2025-06-30", freq="D")

rows = []
order_id = 100000
for _ in range(n_rows):
    order_id += 1
    date = np.random.choice(dates)
    region = np.random.choice(regions, p=[0.22, 0.20, 0.18, 0.22, 0.18])
    category = np.random.choice(list(categories.keys()), p=[0.28, 0.24, 0.18, 0.18, 0.12])
    product = np.random.choice(categories[category])
    low, high = price_ranges[product]
    unit_price = round(np.random.uniform(low, high), 2)
    units_sold = np.random.choice([1, 1, 1, 2, 2, 3, 4, 5], p=[0.35, 0.15, 0.1, 0.15, 0.1, 0.08, 0.04, 0.03])
    discount_pct = np.random.choice([0, 0, 5, 10, 15, 20], p=[0.45, 0.15, 0.15, 0.15, 0.06, 0.04])
    revenue = round(unit_price * units_sold * (1 - discount_pct / 100), 2)
    cost_ratio = np.random.uniform(0.55, 0.75)  # cost as % of unit price
    profit = round(revenue - (unit_price * units_sold * cost_ratio), 2)
    customer_type = np.random.choice(["New", "Returning"], p=[0.35, 0.65])

    rows.append([
        order_id, pd.Timestamp(date).strftime("%Y-%m-%d"), region, category, product,
        units_sold, unit_price, discount_pct, revenue, profit, customer_type
    ])

df = pd.DataFrame(rows, columns=[
    "OrderID", "OrderDate", "Region", "Category", "Product",
    "UnitsSold", "UnitPrice", "DiscountPct", "Revenue", "Profit", "CustomerType"
])

# introduce a few realistic messy-data issues to demonstrate cleaning skills
messy_idx = np.random.choice(df.index, size=40, replace=False)
df.loc[messy_idx[:15], "Region"] = df.loc[messy_idx[:15], "Region"].str.lower()
df.loc[messy_idx[15:25], "UnitsSold"] = np.nan
df.loc[messy_idx[25:], "Product"] = df.loc[messy_idx[25:], "Product"] + "  "  # trailing spaces

df.to_csv("data/retail_sales_raw.csv", index=False)
print("Rows generated:", len(df))
print(df.head())
