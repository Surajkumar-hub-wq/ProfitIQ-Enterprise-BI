SET search_path=profitiq;
-- Aggregate sales BEFORE joining monthly finance, avoiding fan-out.
CREATE OR REPLACE VIEW monthly_branch AS
WITH s AS (SELECT date_trunc('month',date)::date AS month,branch_id,
SUM(net_sales) revenue,SUM(cogs) cogs,COUNT(*) orders,SUM(quantity-returned_units) units
FROM fact_sales GROUP BY 1,2)
SELECT f.date AS month,f.branch_id,COALESCE(s.revenue,0) revenue,COALESCE(s.cogs,0) cogs,
COALESCE(s.revenue-s.cogs,0) gross_profit,f.opex,COALESCE(s.revenue-s.cogs,0)-f.opex operating_profit,
f.revenue_budget,f.profit_budget,COALESCE(s.revenue,0)-f.revenue_budget revenue_variance,
COALESCE(s.orders,0) orders,COALESCE(s.units,0) units
FROM fact_finance f LEFT JOIN s ON s.month=f.date AND s.branch_id=f.branch_id;
SELECT SUM(revenue),SUM(gross_profit),SUM(opex),SUM(operating_profit),SUM(revenue_budget) FROM monthly_branch;
-- Growth versus same month last year (complete monthly grid).
WITH m AS (SELECT month,SUM(revenue) revenue FROM monthly_branch GROUP BY month)
SELECT *,LAG(revenue,12) OVER (ORDER BY month) prior_year,
(revenue-LAG(revenue,12) OVER (ORDER BY month))/NULLIF(LAG(revenue,12) OVER (ORDER BY month),0) yoy
FROM m ORDER BY month;
-- Product profitability (gross, not operating, as opex not allocated).
SELECT p.category,p.product,SUM(s.net_sales) revenue,SUM(s.net_sales-s.cogs) gross_profit,
SUM(s.net_sales-s.cogs)/NULLIF(SUM(s.net_sales),0) gross_margin
FROM fact_sales s JOIN dim_product p USING(product_id) GROUP BY 1,2 ORDER BY gross_profit DESC;
-- Latest stock: snapshot, never sum stock across months.
SELECT b.branch,SUM(i.ending_value) stock_value,COUNT(*) FILTER(WHERE ending_units<=reorder_point) low_stock_positions
FROM fact_inventory i JOIN dim_branch b USING(branch_id)
WHERE i.date=(SELECT MAX(date) FROM fact_inventory) GROUP BY 1;
-- Customer repeat purchases.
WITH c AS (SELECT customer_id,COUNT(*) orders,SUM(net_sales) revenue FROM fact_sales GROUP BY 1)
SELECT COUNT(*) active_customers,COUNT(*) FILTER(WHERE orders>1) repeat_customers,
SUM(revenue) revenue FROM c;
-- Rolling three-month baseline (not a trained forecast).
WITH m AS (SELECT month,SUM(revenue) revenue FROM monthly_branch GROUP BY month)
SELECT month,revenue,AVG(revenue) OVER (ORDER BY month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW) trailing_three_month_mean FROM m;
