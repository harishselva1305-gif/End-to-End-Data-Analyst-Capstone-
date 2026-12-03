# Business Questions & Data Dictionary

**Company (fictional):** NorthStar Retail Co. - omni-channel retailer (Online, Mobile App, Retail Store, Marketplace), 6 product categories, 4 regions.
**Period:** 1 Jan 2023 - 31 Dec 2025. **Data is synthetic** (seeded generator in `python/01_generate_raw_data.py`).

## Business questions
| ID | Question | Decision it supports | Tools | Output |
|---|---|---|---|---|
| BQ1 | How are revenue, profit and margin trending, and which sales channels and categories drive them? | Where to invest / what to fix in 2026 plan | SQL `04`, Python, Power BI p.1-2 | `q1_*` CSVs, charts 01-04 |
| BQ2 | Which customer segments create the most value and who is at risk of lapsing? | Retention budget and win-back targeting | SQL `03/05` (RFM, cohorts), Power BI p.3 | `q2_*`, chart 05 |
| BQ3 | Which marketing channels and campaigns return the most per dollar? | Budget reallocation | SQL `06`, Power BI p.4 | `q3_*`, chart 06 |
| BQ4 | Do discounts increase basket size enough to pay for themselves? | Promotion policy | SQL `06`, t-tests | `q4_*`, chart 07 |
| BQ5 | Does support speed/satisfaction change repeat purchasing? | Support SLA investment | SQL `07`, logistic regression, Power BI p.5 | `q5_*`, chart 08 |
| BQ6 | Do regions differ in value per customer? | Regional targets | SQL `04`, Kruskal-Wallis | `q6_*` |
| BQ7 | Do acquisition channel or loyalty membership change customer value? | Acquisition mix, loyalty program | SQL `05`, Mann-Whitney | `q7_*` |

## KPI definitions
| KPI | Definition |
|---|---|
| Net revenue | `quantity x unit_price x (1 - order discount)`, **Completed orders only** (Returned and Cancelled excluded) |
| Profit | Net revenue - `quantity x unit_cost` |
| Margin % | Profit / Net revenue |
| AOV | Net revenue / completed orders |
| Return rate | Returned orders / (Completed + Returned) |
| ROAS | Attributed net revenue / campaign spend (last-touch attribution on the order) |
| Marketing ROI | (Attributed profit - spend) / spend |
| RFM | Recency (days to 31-Dec-2025, NTILE 1-5), Frequency (order-count bands 1 / 2-3 / 4-6 / 7-12 / 13+), Monetary (NTILE 1-5) |
| Repurchase | Another Completed order within 180 days of the customer's first rated ticket (full follow-up window only) |

## Tables (clean star schema)
**dim_customer** (5,000) - `customer_id` PK, `customer_name`, `gender`, `age`, `age_group`, `region`, `city`, `signup_date`, `acquisition_channel` (Organic, Paid Search, Paid Social, Email, Referral, Affiliate), `loyalty_member` (Y/N). Power BI copy adds RFM fields: `recency_days`, `frequency`, `monetary`, `customer_profit`, `r_score`, `f_score`, `m_score`, `rfm_segment`.

**dim_product** (69) - `product_id` PK, `product_name`, `category`, `sub_category`, `unit_cost`, `unit_price`, `unit_margin_pct`.

**dim_campaign** (30) - `campaign_id` PK, `campaign_name`, `channel` (Email, Paid Search, Paid Social, Affiliate, Display), `start_date`, `end_date`, `budget`, `spend`, `impressions`, `clicks`, `conversions`.

**dim_date** (1,461) - `date_key` PK (YYYYMMDD), `full_date`, `year`, `quarter`, `month_num`, `month_name`, `year_month`, `day_name`, `is_weekend`.

**orders** (28,844) - `order_id` PK, `customer_id` FK, `date_key` FK, `sales_channel` (Online, Mobile App, Retail Store, Marketplace), `campaign_id` FK (nullable = not attributed), `discount_pct`, `order_status` (Completed/Returned/Cancelled), `payment_method`.

**fact_order_items** (54,544) - grain = one product line on an order. `order_item_id` PK, `order_id`, `customer_id`, `product_id`, `campaign_id`, `date_key`, `sales_channel`, `order_status`, `quantity`, `unit_price`, `unit_cost`, `discount_pct`, `gross_revenue`, `net_revenue`, `cost`, `profit`, `is_revenue` (1 = Completed).

**fact_support_tickets** (4,104) - `ticket_id` PK, `customer_id`, `order_id`, `date_key` (created), `ticket_category` (Delivery, Product Defect, Returns, Billing, How-To), `priority`, `resolution_hours`, `csat_score` (1-5), `ticket_status`. Open tickets have NULL CSAT/resolution.
