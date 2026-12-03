-- 07_support_analysis.sql | BQ5: Does support experience influence repeat purchasing?
-- @query q5_ticket_summary
SELECT ticket_category, COUNT(*) AS tickets, ROUND(AVG(resolution_hours), 1) AS avg_resolution_hrs,
       ROUND(AVG(csat_score), 2) AS avg_csat,
       ROUND(100.0 * SUM(CASE WHEN csat_score <= 2 THEN 1 ELSE 0 END) / COUNT(csat_score), 1) AS pct_dissatisfied
FROM fact_support_tickets GROUP BY ticket_category ORDER BY tickets DESC;

-- @query q5_resolution_time_vs_csat
SELECT CASE WHEN resolution_hours < 12 THEN '1) <12h' WHEN resolution_hours < 24 THEN '2) 12-24h'
            WHEN resolution_hours < 48 THEN '3) 24-48h' ELSE '4) 48h+' END AS resolution_band,
       COUNT(*) AS tickets, ROUND(AVG(csat_score), 2) AS avg_csat,
       ROUND(100.0 * SUM(CASE WHEN csat_score <= 2 THEN 1 ELSE 0 END) / COUNT(*), 1) AS pct_dissatisfied
FROM fact_support_tickets WHERE resolution_hours IS NOT NULL AND csat_score IS NOT NULL
GROUP BY resolution_band ORDER BY resolution_band;

-- @query q5_csat_vs_repurchase_180d
-- For each customer's FIRST rated ticket: did they place another completed order within 180 days?
-- Only tickets with a full 180-day follow-up window are included (avoids censoring bias).
WITH first_ticket AS (
    SELECT customer_id, date_key, csat_score,
           ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY date_key, ticket_id) AS rn
    FROM fact_support_tickets WHERE csat_score IS NOT NULL
),
t AS (
    SELECT ft.customer_id, ft.csat_score, di.day_idx AS t_day,
           CASE WHEN ft.csat_score <= 2 THEN '1) Dissatisfied (1-2)' WHEN ft.csat_score = 3 THEN '2) Neutral (3)' ELSE '3) Satisfied (4-5)' END AS csat_band
    FROM first_ticket ft JOIN v_date_idx di ON di.date_key = ft.date_key WHERE ft.rn = 1
),
flag AS (
    SELECT t.customer_id, t.csat_band,
           MAX(CASE WHEN od.day_idx > t.t_day AND od.day_idx <= t.t_day + 180 THEN 1 ELSE 0 END) AS repurchased
    FROM t
    LEFT JOIN (SELECT DISTINCT f.customer_id, d.day_idx FROM fact_order_items f JOIN v_date_idx d ON d.date_key = f.date_key WHERE f.is_revenue = 1) od
           ON od.customer_id = t.customer_id
    WHERE t.t_day + 180 <= (SELECT MAX(day_idx) FROM v_date_idx)
    GROUP BY t.customer_id, t.csat_band
)
SELECT csat_band, COUNT(*) AS customers, SUM(repurchased) AS repurchased,
       ROUND(100.0 * SUM(repurchased) / COUNT(*), 1) AS repurchase_rate_pct
FROM flag GROUP BY csat_band ORDER BY csat_band;

-- @query q5_tickets_per_100_orders_by_category
SELECT p.category, COUNT(DISTINCT t.ticket_id) AS tickets, COUNT(DISTINCT f.order_id) AS orders,
       ROUND(100.0 * COUNT(DISTINCT t.ticket_id) / COUNT(DISTINCT f.order_id), 1) AS tickets_per_100_orders
FROM fact_order_items f JOIN dim_product p ON p.product_id = f.product_id
LEFT JOIN fact_support_tickets t ON t.order_id = f.order_id
GROUP BY p.category ORDER BY tickets_per_100_orders DESC;
