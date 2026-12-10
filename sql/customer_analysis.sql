-- Mall Customer Segmentation: SQLite-compatible SQL
-- Run from DB Browser for SQLite or Python sqlite3.
CREATE TABLE IF NOT EXISTS customers (
    CustomerID INTEGER PRIMARY KEY,
    Gender TEXT NOT NULL,
    Age INTEGER NOT NULL,
    AnnualIncomeK REAL NOT NULL,
    SpendingScore REAL NOT NULL,
    Cluster INTEGER
);

-- Import dataset/cleaned_customers.csv into the customers table.
-- 1. Overall customer KPIs
SELECT COUNT(*) AS total_customers,
       ROUND(AVG(Age),2) AS avg_age,
       ROUND(AVG(AnnualIncomeK),2) AS avg_income_k,
       ROUND(AVG(SpendingScore),2) AS avg_spending
FROM customers;

-- 2. Gender distribution
SELECT Gender, COUNT(*) AS customers,
       ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM customers),2) AS share_pct
FROM customers GROUP BY Gender;

-- 3. Segment profile (after importing outputs/customer_segments.csv)
SELECT Cluster, COUNT(*) AS customers,
       ROUND(AVG(Age),1) AS avg_age,
       ROUND(AVG(AnnualIncomeK),1) AS avg_income_k,
       ROUND(AVG(SpendingScore),1) AS avg_spending
FROM customers GROUP BY Cluster ORDER BY Cluster;

-- 4. High-value customers: high income and high spending
SELECT * FROM customers
WHERE AnnualIncomeK >= (SELECT AVG(AnnualIncomeK) FROM customers)
  AND SpendingScore >= (SELECT AVG(SpendingScore) FROM customers)
ORDER BY SpendingScore DESC;

-- 5. Age bands
SELECT CASE
    WHEN Age < 25 THEN '18-24'
    WHEN Age < 35 THEN '25-34'
    WHEN Age < 45 THEN '35-44'
    WHEN Age < 55 THEN '45-54'
    ELSE '55+'
END AS AgeBand,
COUNT(*) AS Customers,
ROUND(AVG(SpendingScore),2) AS AvgSpending
FROM customers GROUP BY AgeBand ORDER BY MIN(Age);

-- 6. Income bands
SELECT CASE
    WHEN AnnualIncomeK < 40 THEN 'Low'
    WHEN AnnualIncomeK < 80 THEN 'Medium'
    ELSE 'High'
END AS IncomeBand,
COUNT(*) AS Customers,
ROUND(AVG(SpendingScore),2) AS AvgSpending
FROM customers GROUP BY IncomeBand;
