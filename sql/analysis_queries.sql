-- Awesome Chocolates: analysis questions in SQL (MySQL / SQL Server style)
-- Tables: sales(SPID, GeoID, PID, SaleDate, Amount, Customers, Boxes)
--         people(SPID, Salesperson, Team, Location)
--         products(PID, Product, Category, Size, Cost_per_box)
--         geo(GeoID, Geo, Region)

-- 1. Headline KPIs
SELECT COUNT(*) AS shipments, SUM(Amount) AS revenue, SUM(Boxes) AS boxes,
       SUM(Customers) AS customers,
       SUM(Amount) / SUM(Boxes) AS revenue_per_box,
       AVG(Amount) AS avg_shipment_value
FROM sales;

-- 2. Profit and margin (product cost only)
SELECT SUM(s.Amount) AS revenue,
       SUM(s.Amount - s.Boxes * p.Cost_per_box) AS profit,
       SUM(s.Amount - s.Boxes * p.Cost_per_box) / SUM(s.Amount) * 100
           AS margin_pct
FROM sales s JOIN products p ON p.PID = s.PID;

-- 3. Monthly trend with MoM growth
SELECT DATE_FORMAT(SaleDate, '%Y-%m') AS month, SUM(Amount) AS revenue,
       SUM(Boxes) AS boxes, COUNT(*) AS shipments,
       SUM(Amount) / LAG(SUM(Amount)) OVER (ORDER BY DATE_FORMAT(SaleDate,'%Y-%m'))
           - 1 AS mom_growth
FROM sales GROUP BY month ORDER BY month;

-- 4. Top products by revenue, with margin
SELECT p.Product, p.Category, SUM(s.Amount) AS revenue,
       SUM(s.Amount - s.Boxes * p.Cost_per_box) / SUM(s.Amount) * 100
           AS margin_pct
FROM sales s JOIN products p ON p.PID = s.PID
GROUP BY p.Product, p.Category ORDER BY revenue DESC;

-- 5. Revenue by country / region
SELECT g.Region, g.Geo, SUM(s.Amount) AS revenue, COUNT(*) AS shipments
FROM sales s JOIN geo g ON g.GeoID = s.GeoID
GROUP BY g.Region, g.Geo ORDER BY revenue DESC;

-- 6. Salesperson and team leaderboard
SELECT pe.Team, pe.Salesperson, SUM(s.Amount) AS revenue,
       SUM(s.Boxes) AS boxes, COUNT(*) AS shipments,
       SUM(s.Amount) / SUM(s.Boxes) AS amount_per_box
FROM sales s JOIN people pe ON pe.SPID = s.SPID
GROUP BY pe.Team, pe.Salesperson ORDER BY revenue DESC;

-- 7. Low-box shipments (<50 boxes): share and value
SELECT COUNT(*) AS low_box_shipments,
       COUNT(*) * 100.0 / (SELECT COUNT(*) FROM sales) AS low_box_share_pct,
       SUM(Amount) AS low_box_revenue
FROM sales WHERE Boxes < 50;

-- 8. Data-quality checks: missing teams, monthly volume anomalies
SELECT Salesperson FROM people WHERE Team IS NULL OR Team = '';
SELECT DATE_FORMAT(SaleDate,'%Y-%m') AS month, COUNT(*) AS shipments
FROM sales GROUP BY month ORDER BY shipments DESC;
