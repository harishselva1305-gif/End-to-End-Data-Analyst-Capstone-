-- 06_marketing_analysis.sql | BQ3: Which channels/campaigns return the most per $?   BQ4: Do discounts pay for themselves?
-- Attribution = last-touch campaign stored on the order. Revenue counted for Completed orders only.
-- @query q3_campaign_roi
WITH attributed AS (
    SELECT campaign_id, COUNT(DISTINCT order_id) AS orders, COUNT(DISTINCT customer_id) AS customers,
           SUM(net_revenue) AS revenue, SUM(profit) AS profit
    FROM fact_order_items WHERE is_revenue = 1 AND campaign_id IS NOT NULL GROUP BY campaign_id
)
SELECT c.campaign_id, c.campaign_name, c.channel, ROUND(c.spend, 0) AS spend,
       a.orders, ROUND(a.revenue, 0) AS revenue, ROUND(a.profit, 0) AS profit,
       ROUND(a.revenue / c.spend, 2) AS roas,
       ROUND((a.profit - c.spend) / c.spend, 2) AS roi,
       ROUND(c.spend / a.orders, 2) AS cost_per_order,
       ROUND(100.0 * c.clicks / c.impressions, 2) AS ctr_pct,
       RANK() OVER (PARTITION BY c.channel ORDER BY (a.profit - c.spend) / c.spend DESC) AS roi_rank_in_channel
FROM dim_campaign c JOIN attributed a ON a.campaign_id = c.campaign_id ORDER BY roi DESC;

-- @query q3_channel_roi
WITH attributed AS (
    SELECT campaign_id, COUNT(DISTINCT order_id) AS orders, SUM(net_revenue) AS revenue, SUM(profit) AS profit
    FROM fact_order_items WHERE is_revenue = 1 AND campaign_id IS NOT NULL GROUP BY campaign_id
)
SELECT c.channel, ROUND(SUM(c.spend), 0) AS spend, SUM(a.orders) AS orders,
       ROUND(SUM(a.revenue), 0) AS revenue, ROUND(SUM(a.profit), 0) AS profit,
       ROUND(SUM(a.revenue) / SUM(c.spend), 2) AS roas,
       ROUND((SUM(a.profit) - SUM(c.spend)) / SUM(c.spend), 2) AS roi,
       ROUND(SUM(c.spend) / SUM(a.orders), 2) AS cost_per_order,
       ROUND(100.0 * SUM(c.spend) / SUM(SUM(c.spend)) OVER (), 1) AS spend_share_pct
FROM dim_campaign c JOIN attributed a ON a.campaign_id = c.campaign_id GROUP BY c.channel ORDER BY roi DESC;

-- @query q4_discount_effectiveness
WITH ord AS (
    SELECT o.order_id, o.order_status,
           CASE WHEN o.discount_pct = 0 THEN '0% (none)' WHEN o.discount_pct <= .10 THEN '1-10%'
                WHEN o.discount_pct <= .20 THEN '11-20%' ELSE '21-25%' END AS discount_band,
           SUM(f.quantity) AS units, SUM(f.net_revenue) AS revenue, SUM(f.profit) AS profit
    FROM orders o JOIN fact_order_items f ON f.order_id = o.order_id GROUP BY o.order_id, o.order_status, discount_band
)
SELECT discount_band, COUNT(*) AS orders,
       ROUND(AVG(CASE WHEN order_status = 'Completed' THEN revenue END), 2) AS aov,
       ROUND(AVG(units), 2) AS units_per_order,
       ROUND(AVG(CASE WHEN order_status = 'Completed' THEN profit END), 2) AS profit_per_order,
       ROUND(100.0 * SUM(CASE WHEN order_status = 'Completed' THEN profit END) / SUM(CASE WHEN order_status = 'Completed' THEN revenue END), 1) AS margin_pct,
       ROUND(100.0 * SUM(CASE WHEN order_status = 'Returned' THEN 1 ELSE 0 END) / COUNT(*), 2) AS return_rate_pct
FROM ord GROUP BY discount_band ORDER BY discount_band;
