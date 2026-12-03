-- 05_customer_analysis.sql  |  BQ2: Which customers create value & who is at risk?  BQ7: Does acquisition channel change lifetime value?
-- @query q2_rfm_segment_summary
SELECT segment, COUNT(*) AS customers,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS customer_share_pct,
       ROUND(SUM(monetary), 0) AS revenue,
       ROUND(100.0 * SUM(monetary) / SUM(SUM(monetary)) OVER (), 1) AS revenue_share_pct,
       ROUND(AVG(monetary), 0) AS avg_revenue, ROUND(AVG(frequency), 1) AS avg_orders, ROUND(AVG(recency_days), 0) AS avg_recency_days
FROM v_customer_rfm GROUP BY segment ORDER BY revenue DESC;

-- @query q2_pareto_top20pct
-- Share of revenue produced by the top 20% of customers (window + running total)
WITH ranked AS (
    SELECT customer_id, monetary,
           ROW_NUMBER() OVER (ORDER BY monetary DESC) AS rn, COUNT(*) OVER () AS n,
           SUM(monetary) OVER (ORDER BY monetary DESC ROWS UNBOUNDED PRECEDING) AS running_rev,
           SUM(monetary) OVER () AS total_rev
    FROM v_customer_rfm
)
SELECT ROUND(100.0 * rn / n, 0) AS pct_of_customers, ROUND(100.0 * running_rev / total_rev, 1) AS cum_revenue_pct
FROM ranked WHERE rn IN (CAST(n * 0.1 AS INT), CAST(n * 0.2 AS INT), CAST(n * 0.5 AS INT));

-- @query q2_quarterly_cohort_retention
-- Cohort = quarter of first completed order. Retention = % of cohort ordering in quarter k after acquisition.
WITH orders_q AS (
    SELECT DISTINCT f.customer_id, d.year * 4 + d.quarter AS q_idx, d.year || '-Q' || d.quarter AS q_label
    FROM fact_order_items f JOIN dim_date d ON d.date_key = f.date_key WHERE f.is_revenue = 1
),
first_q AS (SELECT customer_id, MIN(q_idx) AS cohort_idx FROM orders_q GROUP BY customer_id),
cohort AS (
    SELECT fq.cohort_idx, oq.q_idx - fq.cohort_idx AS q_since, COUNT(DISTINCT oq.customer_id) AS active
    FROM first_q fq JOIN orders_q oq ON oq.customer_id = fq.customer_id GROUP BY fq.cohort_idx, oq.q_idx - fq.cohort_idx
)
-- MySQL: replace '/' with DIV for integer division
SELECT ((cohort_idx - 1) / 4) || '-Q' || (((cohort_idx - 1) % 4) + 1) AS cohort_quarter, q_since, active,
       ROUND(100.0 * active / FIRST_VALUE(active) OVER (PARTITION BY cohort_idx ORDER BY q_since), 1) AS retention_pct
FROM cohort WHERE q_since <= 4 ORDER BY cohort_idx, q_since;

-- @query q7_clv_by_acquisition_channel
SELECT c.acquisition_channel, COUNT(*) AS customers,
       ROUND(AVG(r.frequency), 2) AS avg_orders, ROUND(AVG(r.monetary), 0) AS avg_revenue_per_customer,
       ROUND(AVG(r.profit), 0) AS avg_profit_per_customer,
       ROUND(100.0 * AVG(CASE WHEN r.frequency >= 2 THEN 1.0 ELSE 0 END), 1) AS repeat_rate_pct
FROM v_customer_rfm r JOIN dim_customer c ON c.customer_id = r.customer_id
GROUP BY c.acquisition_channel ORDER BY avg_profit_per_customer DESC;

-- @query q7_loyalty_vs_non_loyalty
SELECT c.loyalty_member, COUNT(*) AS customers, ROUND(AVG(r.frequency), 2) AS avg_orders,
       ROUND(AVG(r.monetary), 0) AS avg_revenue, ROUND(AVG(r.monetary / r.frequency), 0) AS avg_order_value
FROM v_customer_rfm r JOIN dim_customer c ON c.customer_id = r.customer_id GROUP BY c.loyalty_member;
