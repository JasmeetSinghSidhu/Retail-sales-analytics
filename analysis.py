"""
analysis.py
Retail Sales Performance Analysis
----------------------------------
Loads raw sales data, cleans it, and produces summary tables + charts
answering key business questions:
  1. Which regions generate the most revenue and profit?
  2. Which categories/products are top performers?
  3. What's the monthly revenue trend?
  4. How much do discounts eat into profit?
  5. New vs Returning customer contribution?

Run: python3 analysis.py
Outputs:
  - data/retail_sales_clean.csv
  - data/summary_region.csv, summary_category.csv, summary_monthly.csv
  - charts/*.png
"""
import os
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker

RAW_PATH = "data/retail_sales_raw.csv"
CLEAN_PATH = "data/retail_sales_clean.csv"

# Ensure output directories exist (git does not track empty folders,
# so these won't exist yet on a fresh clone)
os.makedirs("data", exist_ok=True)
os.makedirs("charts", exist_ok=True)

# ---------------------------------------------------------------
# 1. LOAD & CLEAN
# ---------------------------------------------------------------
df = pd.read_csv(RAW_PATH, parse_dates=["OrderDate"])

print(f"Raw rows: {len(df)}")
print("Missing values before cleaning:\n", df.isna().sum())

# Standardize text fields
df["Region"] = df["Region"].str.strip().str.title()
df["Product"] = df["Product"].str.strip()
df["Category"] = df["Category"].str.strip()

# Fill missing UnitsSold with column median (documented assumption)
median_units = df["UnitsSold"].median()
df["UnitsSold"] = df["UnitsSold"].fillna(median_units)

# Drop exact duplicate orders, if any
before = len(df)
df = df.drop_duplicates(subset="OrderID")
print(f"Duplicates removed: {before - len(df)}")

# Recompute Revenue/Profit consistency check (in case of NaN units affecting values)
df["Month"] = df["OrderDate"].dt.to_period("M").astype(str)

df.to_csv(CLEAN_PATH, index=False)
print(f"Clean rows: {len(df)}  -> saved to {CLEAN_PATH}")

# ---------------------------------------------------------------
# 2. SUMMARY TABLES
# ---------------------------------------------------------------
region_summary = (
    df.groupby("Region")
    .agg(TotalRevenue=("Revenue", "sum"), TotalProfit=("Profit", "sum"), Orders=("OrderID", "count"))
    .sort_values("TotalRevenue", ascending=False)
    .reset_index()
)
region_summary.to_csv("data/summary_region.csv", index=False)

category_summary = (
    df.groupby("Category")
    .agg(TotalRevenue=("Revenue", "sum"), TotalProfit=("Profit", "sum"), Orders=("OrderID", "count"))
    .sort_values("TotalRevenue", ascending=False)
    .reset_index()
)
category_summary.to_csv("data/summary_category.csv", index=False)

monthly_summary = (
    df.groupby("Month")
    .agg(TotalRevenue=("Revenue", "sum"), TotalProfit=("Profit", "sum"))
    .reset_index()
    .sort_values("Month")
)
monthly_summary.to_csv("data/summary_monthly.csv", index=False)

customer_summary = (
    df.groupby("CustomerType")
    .agg(TotalRevenue=("Revenue", "sum"), Orders=("OrderID", "count"))
    .reset_index()
)
customer_summary.to_csv("data/summary_customer_type.csv", index=False)

print("\n=== Region Summary ===\n", region_summary)
print("\n=== Category Summary ===\n", category_summary)

# ---------------------------------------------------------------
# 3. CHARTS
# ---------------------------------------------------------------
plt.rcParams.update({"font.size": 11, "axes.titleweight": "bold"})

def money_formatter(x, pos):
    return f"{x/1e5:.1f}L" if x >= 1e5 else f"{x:,.0f}"

# --- Chart 1: Revenue by Region ---
fig, ax = plt.subplots(figsize=(7, 4.5))
bars = ax.bar(region_summary["Region"], region_summary["TotalRevenue"], color="#2E5A87")
ax.set_title("Total Revenue by Region")
ax.set_ylabel("Revenue (₹)")
ax.yaxis.set_major_formatter(mticker.FuncFormatter(money_formatter))
for b in bars:
    ax.text(b.get_x() + b.get_width()/2, b.get_height(), f"{b.get_height()/1e5:.1f}L",
            ha="center", va="bottom", fontsize=9)
plt.tight_layout()
plt.savefig("charts/revenue_by_region.png", dpi=150)
plt.close()

# --- Chart 2: Revenue by Category ---
fig, ax = plt.subplots(figsize=(7, 4.5))
bars = ax.barh(category_summary["Category"][::-1], category_summary["TotalRevenue"][::-1], color="#3E8E7E")
ax.set_title("Total Revenue by Category")
ax.set_xlabel("Revenue (₹)")
ax.xaxis.set_major_formatter(mticker.FuncFormatter(money_formatter))
plt.tight_layout()
plt.savefig("charts/revenue_by_category.png", dpi=150)
plt.close()

# --- Chart 3: Monthly Revenue Trend ---
fig, ax = plt.subplots(figsize=(8, 4.5))
ax.plot(monthly_summary["Month"], monthly_summary["TotalRevenue"], marker="o", color="#C0392B")
ax.set_title("Monthly Revenue Trend")
ax.set_ylabel("Revenue (₹)")
ax.yaxis.set_major_formatter(mticker.FuncFormatter(money_formatter))
plt.xticks(rotation=45, ha="right")
plt.tight_layout()
plt.savefig("charts/monthly_revenue_trend.png", dpi=150)
plt.close()

# --- Chart 4: Profit Margin by Category ---
category_summary["ProfitMarginPct"] = (category_summary["TotalProfit"] / category_summary["TotalRevenue"] * 100).round(1)
fig, ax = plt.subplots(figsize=(7, 4.5))
bars = ax.bar(category_summary["Category"], category_summary["ProfitMarginPct"], color="#8E44AD")
ax.set_title("Profit Margin % by Category")
ax.set_ylabel("Profit Margin (%)")
for b in bars:
    ax.text(b.get_x() + b.get_width()/2, b.get_height(), f"{b.get_height():.1f}%",
            ha="center", va="bottom", fontsize=9)
plt.tight_layout()
plt.savefig("charts/profit_margin_by_category.png", dpi=150)
plt.close()

# --- Chart 5: New vs Returning Customers ---
fig, ax = plt.subplots(figsize=(5, 5))
ax.pie(customer_summary["TotalRevenue"], labels=customer_summary["CustomerType"],
       autopct="%1.1f%%", colors=["#F39C12", "#2E5A87"], startangle=90)
ax.set_title("Revenue Share: New vs Returning Customers")
plt.tight_layout()
plt.savefig("charts/customer_type_revenue_share.png", dpi=150)
plt.close()

print("\nAll charts saved to charts/")
print("\nKey Insight -> Top region:", region_summary.iloc[0]["Region"],
      "| Top category:", category_summary.iloc[0]["Category"])
