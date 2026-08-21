-- ============================================================
-- Retail Sales Data Exploration – SQL Queries
-- Database: data/retail_sales.db  (table: sales)
-- Run with: sqlite3 data/retail_sales.db < sql_queries.sql
-- ============================================================

-- 1. Top 10 customers-by-order-value proxy: highest revenue single orders
SELECT OrderID, Region, Category, Product, Revenue
FROM sales
ORDER BY Revenue DESC
LIMIT 10;

-- 2. Monthly revenue trend
SELECT Month, ROUND(SUM(Revenue), 2) AS TotalRevenue, ROUND(SUM(Profit), 2) AS TotalProfit
FROM sales
GROUP BY Month
ORDER BY Month;

-- 3. Revenue and profit margin by category (JOIN-style subquery)
SELECT
    Category,
    ROUND(SUM(Revenue), 2) AS TotalRevenue,
    ROUND(SUM(Profit), 2) AS TotalProfit,
    ROUND(100.0 * SUM(Profit) / SUM(Revenue), 2) AS ProfitMarginPct
FROM sales
GROUP BY Category
ORDER BY TotalRevenue DESC;

-- 4. Region-wise performance vs overall average (subquery)
SELECT
    Region,
    ROUND(SUM(Revenue), 2) AS RegionRevenue,
    ROUND((SELECT SUM(Revenue) FROM sales) / 5.0, 2) AS AvgRegionRevenue
FROM sales
GROUP BY Region
HAVING RegionRevenue > (SELECT SUM(Revenue) FROM sales) / 5.0
ORDER BY RegionRevenue DESC;

-- 5. Best-selling product per category (window-style using subquery, SQLite compatible)
SELECT s.Category, s.Product, s.TotalUnits
FROM (
    SELECT Category, Product, SUM(UnitsSold) AS TotalUnits
    FROM sales
    GROUP BY Category, Product
) s
JOIN (
    SELECT Category, MAX(TotalUnits) AS MaxUnits
    FROM (
        SELECT Category, Product, SUM(UnitsSold) AS TotalUnits
        FROM sales
        GROUP BY Category, Product
    )
    GROUP BY Category
) m ON s.Category = m.Category AND s.TotalUnits = m.MaxUnits;

-- 6. New vs Returning customer revenue contribution
SELECT CustomerType, COUNT(*) AS Orders, ROUND(SUM(Revenue), 2) AS TotalRevenue
FROM sales
GROUP BY CustomerType;

-- 7. Impact of discounts on profit margin
SELECT
    DiscountPct,
    COUNT(*) AS Orders,
    ROUND(AVG(Profit / NULLIF(Revenue,0)) * 100, 2) AS AvgProfitMarginPct
FROM sales
GROUP BY DiscountPct
ORDER BY DiscountPct;
