# Retail Sales Performance Analysis — Portfolio Project

## About this project
This is a self-initiated data analytics portfolio project built to practice and
demonstrate skills in Excel, SQL, and Python. The dataset is
**synthetically generated** (6,000 realistic retail transactions, Jan 2024 -
Jun 2025) using a seeded Python script — this is a common and accepted practice
for portfolio/learning projects when real company data isn't available. It
intentionally includes a few messy-data issues (inconsistent casing, missing
values, stray whitespace) to demonstrate data-cleaning skills.

## What's included
| Folder / File | What it is |
|---|---|
| `generate_data.py` | Generates the raw synthetic dataset (`data/retail_sales_raw.csv`) |
| `analysis.py` | Cleans the data, builds summary tables, and generates 5 charts (Python/pandas/matplotlib) |
| `sql_queries.sql` | 7 real SQL queries (joins, subqueries, group by) run against `data/retail_sales.db` (SQLite) |
| `Retail_Sales_Dashboard.xlsx` | Excel dashboard: raw data table, KPI cards, SUMIFS-driven summary tables, 4 native charts, and an interactive region-filter dropdown |
| `charts/*.png` | Chart images produced by `analysis.py` |

## Key insights found
- **West** and **North** regions generate the highest revenue.
- **Electronics** is the top category by revenue, contributing more than half of total revenue.
- **Returning customers** contribute roughly two-thirds of total revenue.
- Higher discount tiers (15-20%) show a visibly lower profit margin.

## How to reproduce
```bash
python3 generate_data.py      # creates the raw dataset
python3 analysis.py           # cleans data, builds summaries + charts
sqlite3 data/retail_sales.db < sql_queries.sql   # run SQL queries
python3 build_excel_dashboard.py   # builds the Excel dashboard
```

## Honest note on authorship
Every file here was actually generated and run — the dataset, the SQL query
results, the Excel formulas, and the chart outputs are all real and
reproducible, not fabricated placeholders.
