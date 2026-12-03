-- 02_data_quality_checks.sql : post-load validation. Every check should return 0 unless noted.
-- @query dq_row_counts
SELECT 'dim_customer' AS tbl, COUNT(*) AS n FROM dim_customer UNION ALL
SELECT 'dim_product', COUNT(*) FROM dim_product UNION ALL
SELECT 'dim_campaign', COUNT(*) FROM dim_campaign UNION ALL
SELECT 'orders', COUNT(*) FROM orders UNION ALL
SELECT 'fact_order_items', COUNT(*) FROM fact_order_items UNION ALL
SELECT 'fact_support_tickets', COUNT(*) FROM fact_support_tickets;

-- @query dq_integrity_checks
SELECT 'orders without customer' AS check_name, COUNT(*) AS violations
FROM orders o LEFT JOIN dim_customer c ON c.customer_id = o.customer_id WHERE c.customer_id IS NULL
UNION ALL
SELECT 'items without order', COUNT(*) FROM fact_order_items f LEFT JOIN orders o ON o.order_id = f.order_id WHERE o.order_id IS NULL
UNION ALL
SELECT 'items without product', COUNT(*) FROM fact_order_items f LEFT JOIN dim_product p ON p.product_id = f.product_id WHERE p.product_id IS NULL
UNION ALL
SELECT 'orders dated before customer signup', COUNT(*)
FROM orders o JOIN dim_date d ON d.date_key = o.date_key JOIN dim_customer c ON c.customer_id = o.customer_id
WHERE d.full_date < c.signup_date
UNION ALL
SELECT 'non-positive quantity or price', COUNT(*) FROM fact_order_items WHERE quantity <= 0 OR unit_price <= 0
UNION ALL
SELECT 'discount outside 0-50%', COUNT(*) FROM orders WHERE discount_pct < 0 OR discount_pct > .5
UNION ALL
SELECT 'CSAT outside 1-5', COUNT(*) FROM fact_support_tickets WHERE csat_score NOT BETWEEN 1 AND 5
UNION ALL
SELECT 'campaign end before start', COUNT(*) FROM dim_campaign WHERE end_date < start_date
UNION ALL
SELECT 'duplicate order ids', COUNT(*) - COUNT(DISTINCT order_id) FROM orders;

-- @query dq_null_profile
SELECT 'dim_customer.age' AS col, SUM(CASE WHEN age IS NULL THEN 1 ELSE 0 END) AS nulls, COUNT(*) AS total FROM dim_customer
UNION ALL SELECT 'fact_support_tickets.csat_score', SUM(CASE WHEN csat_score IS NULL THEN 1 ELSE 0 END), COUNT(*) FROM fact_support_tickets
UNION ALL SELECT 'fact_support_tickets.resolution_hours', SUM(CASE WHEN resolution_hours IS NULL THEN 1 ELSE 0 END), COUNT(*) FROM fact_support_tickets
UNION ALL SELECT 'orders.campaign_id (expected: not attributed)', SUM(CASE WHEN campaign_id IS NULL THEN 1 ELSE 0 END), COUNT(*) FROM orders;

-- @query dq_revenue_reconciliation
-- item-level net revenue must equal order-level recompute
SELECT ROUND(SUM(f.net_revenue), 2) AS fact_net_revenue,
       ROUND(SUM(f.quantity * f.unit_price * (1 - o.discount_pct)), 2) AS recomputed,
       ROUND(SUM(f.net_revenue) - SUM(f.quantity * f.unit_price * (1 - o.discount_pct)), 2) AS diff
FROM fact_order_items f JOIN orders o ON o.order_id = f.order_id WHERE f.is_revenue = 1;
