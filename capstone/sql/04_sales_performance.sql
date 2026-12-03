-- 04_sales_performance.sql  |  BQ1: How are revenue and profit trending, and which channels/categories drive them?
-- @query q1_monthly_kpis
-- CTE + window functions: month-over-month and year-over-year growth
WITH monthly AS (
    SELECT year_month, year, month_num,
           SUM(net_revenue) AS revenue, SUM(profit) AS profit, COUNT(DISTINCT order_id) AS orders
    FROM v_sales_detail WHERE is_revenue = 1
    GROUP BY year_month, year, month_num
)
SELECT year_month, ROUND(revenue, 0) AS revenue, ROUND(profit, 0) AS profit, orders,
       ROUND(100.0 * profit / revenue, 1) AS margin_pct,
       ROUND(revenue / orders, 2) AS aov,
       ROUND(100.0 * (revenue / LAG(revenue, 1)  OVER (ORDER BY year_month) - 1), 1) AS mom_growth_pct,
       ROUND(100.0 * (revenue / LAG(revenue, 12) OVER (ORDER BY year_month) - 1), 1) AS yoy_growth_pct,
       ROUND(AVG(revenue) OVER (ORDER BY year_month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW), 0) AS revenue_3m_avg
FROM monthly ORDER BY year_month;

-- @query q1_yearly_summary
SELECT year, ROUND(SUM(net_revenue), 0) AS revenue, ROUND(SUM(profit), 0) AS profit,
       COUNT(DISTINCT order_id) AS orders, COUNT(DISTINCT customer_id) AS active_customers,
       ROUND(100.0 * SUM(profit) / SUM(net_revenue), 1) AS margin_pct,
       ROUND(SUM(net_revenue) / COUNT(DISTINCT order_id), 2) AS aov
FROM v_sales_detail WHERE is_revenue = 1 GROUP BY year ORDER BY year;

-- @query q1_channel_mix
SELECT year, sales_channel, ROUND(SUM(net_revenue), 0) AS revenue,
       ROUND(100.0 * SUM(net_revenue) / SUM(SUM(net_revenue)) OVER (PARTITION BY year), 1) AS share_pct,
       ROUND(100.0 * SUM(profit) / SUM(net_revenue), 1) AS margin_pct
FROM v_sales_detail WHERE is_revenue = 1 GROUP BY year, sales_channel ORDER BY year, revenue DESC;

-- @query q1_category_performance
-- return rate = returned items / (completed + returned) items
SELECT category, ROUND(SUM(CASE WHEN is_revenue = 1 THEN net_revenue END), 0) AS revenue,
       ROUND(SUM(CASE WHEN is_revenue = 1 THEN profit END), 0) AS profit,
       ROUND(100.0 * SUM(CASE WHEN is_revenue = 1 THEN profit END) / SUM(CASE WHEN is_revenue = 1 THEN net_revenue END), 1) AS margin_pct,
       ROUND(100.0 * SUM(CASE WHEN order_status = 'Returned' THEN 1 ELSE 0 END)
             / SUM(CASE WHEN order_status IN ('Completed','Returned') THEN 1 ELSE 0 END), 2) AS return_rate_pct,
       RANK() OVER (ORDER BY SUM(CASE WHEN is_revenue = 1 THEN profit END) DESC) AS profit_rank
FROM v_sales_detail GROUP BY category ORDER BY revenue DESC;

-- @query q1_top3_products_per_category
WITH prod AS (
    SELECT category, product_name, ROUND(SUM(net_revenue), 0) AS revenue, ROUND(SUM(profit), 0) AS profit,
           ROW_NUMBER() OVER (PARTITION BY category ORDER BY SUM(profit) DESC) AS rn
    FROM v_sales_detail WHERE is_revenue = 1 GROUP BY category, product_name
)
SELECT category, product_name, revenue, profit, rn AS rank_in_category FROM prod WHERE rn <= 3 ORDER BY category, rn;

-- @query q6_regional_performance
-- BQ6: Which regions over/under-perform per customer?
SELECT region, COUNT(DISTINCT customer_id) AS buyers, ROUND(SUM(net_revenue), 0) AS revenue,
       ROUND(SUM(net_revenue) / COUNT(DISTINCT customer_id), 0) AS revenue_per_buyer,
       ROUND(100.0 * SUM(profit) / SUM(net_revenue), 1) AS margin_pct,
       ROUND(100.0 * SUM(net_revenue) / SUM(SUM(net_revenue)) OVER (), 1) AS revenue_share_pct
FROM v_sales_detail WHERE is_revenue = 1 GROUP BY region ORDER BY revenue DESC;
