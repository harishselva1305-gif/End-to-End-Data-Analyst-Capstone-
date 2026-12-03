-- 03_views.sql : reusable views. Revenue is recognised only for Completed orders (is_revenue = 1).
DROP VIEW IF EXISTS v_customer_rfm;
DROP VIEW IF EXISTS v_sales_detail;
DROP VIEW IF EXISTS v_date_idx;

-- day index lets us do portable date arithmetic (no DATEDIFF / julianday needed)
CREATE VIEW v_date_idx AS
SELECT date_key, full_date, year, quarter, month_num, year_month,
       ROW_NUMBER() OVER (ORDER BY date_key) AS day_idx
FROM dim_date;

CREATE VIEW v_sales_detail AS
SELECT f.order_item_id, f.order_id, f.customer_id, f.product_id, f.campaign_id,
       d.full_date, d.year, d.quarter, d.year_month, d.month_num,
       f.sales_channel, f.order_status, f.is_revenue,
       p.category, p.sub_category, p.product_name,
       c.region, c.city, c.acquisition_channel, c.loyalty_member, c.age_group, c.gender,
       f.quantity, f.discount_pct, f.gross_revenue, f.net_revenue, f.cost, f.profit
FROM fact_order_items f
JOIN dim_date d     ON d.date_key = f.date_key
JOIN dim_product p  ON p.product_id = f.product_id
JOIN dim_customer c ON c.customer_id = f.customer_id;

CREATE VIEW v_customer_rfm AS
WITH max_day AS (SELECT MAX(day_idx) AS m FROM v_date_idx),
cust AS (
    SELECT f.customer_id,
           MAX(d.day_idx)               AS last_day,
           COUNT(DISTINCT f.order_id)   AS frequency,
           SUM(f.net_revenue)           AS monetary,
           SUM(f.profit)                AS profit
    FROM fact_order_items f JOIN v_date_idx d ON d.date_key = f.date_key
    WHERE f.is_revenue = 1
    GROUP BY f.customer_id
),
scored AS (
    SELECT c.customer_id, c.frequency, ROUND(c.monetary, 2) AS monetary, ROUND(c.profit, 2) AS profit,
           (SELECT m FROM max_day) - c.last_day AS recency_days,
           NTILE(5) OVER (ORDER BY (SELECT m FROM max_day) - c.last_day DESC) AS r_score,  -- most recent buyers = 5
           CASE WHEN c.frequency = 1 THEN 1 WHEN c.frequency <= 3 THEN 2 WHEN c.frequency <= 6 THEN 3
                WHEN c.frequency <= 12 THEN 4 ELSE 5 END AS f_score,
           NTILE(5) OVER (ORDER BY c.monetary ASC) AS m_score
    FROM cust c
)
SELECT s.*,
       CASE WHEN r_score >= 4 AND f_score >= 4 THEN 'Champions'
            WHEN r_score >= 3 AND f_score >= 3 THEN 'Loyal'
            WHEN r_score >= 4                  THEN 'New / Promising'
            WHEN r_score <= 2 AND f_score >= 3 THEN 'At Risk'
            WHEN r_score = 3                   THEN 'Needs Attention'
            ELSE 'Hibernating' END AS segment
FROM scored s;
