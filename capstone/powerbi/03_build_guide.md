# Power BI Build Guide (about 60-90 minutes)

A `.pbix` is a binary built in Power BI Desktop, so this folder gives you everything needed to assemble it exactly: data, Power Query, DAX, theme and page specs.

## 1. Load
1. Home > Transform data > **New parameter** `DataFolder` (Text) = full path to `data/powerbi/` ending with `\`.
2. Create 7 blank queries from `01_power_query_m.pq` (names: dim_date, dim_customer, dim_product, dim_campaign, orders, fact_order_items, fact_support_tickets). Close & Apply.
3. View > Themes > Browse for themes > `theme_northstar.json`.

## 2. Model (star schema, all single-direction, many-to-one)
| From (many) | To (one) |
|---|---|
| fact_order_items[date_key] | dim_date[date_key] |
| fact_order_items[customer_id] | dim_customer[customer_id] |
| fact_order_items[product_id] | dim_product[product_id] |
| fact_order_items[campaign_id] | dim_campaign[campaign_id] |
| fact_order_items[order_id] | orders[order_id] |
| fact_support_tickets[date_key] | dim_date[date_key] |
| fact_support_tickets[customer_id] | dim_customer[customer_id] |
| fact_support_tickets[order_id] | orders[order_id] |
| (inactive) dim_customer[signup_date] | dim_date[full_date] |

Mark **dim_date** as a Date table (column `full_date`). Sort `month_name` by `month_num`; `rfm_segment` by `segment_order`. Hide keys and raw numeric columns. Add the measures from `02_dax_measures.dax` into a `_Measures` table, with folders: KPIs, Time, Customer, Marketing, Support.

## 3. Pages
| # | Page | Visuals |
|---|---|---|
| 1 | **Executive Overview** | Cards: Net Revenue, Profit, Margin %, Orders, AOV, Active Customers (each with YoY via KPI/ callout). Line: Net Revenue + 3M Avg by month. Slicers: Year (tile), Region, Sales channel. Dynamic title `[Revenue Title]`. Bookmark buttons "Revenue / Profit / Orders" driven by `[Selected Metric]`. |
| 2 | **Sales & Products** | 100% stacked column: channel mix by year. Matrix: category > sub_category with Net Revenue, Margin %, Return Rate % + data bars, conditional-format margin. Scatter: revenue vs margin per product. Decomposition tree: Profit by category > channel > region. |
| 3 | **Customers** | Donut/bar: customers vs revenue share by `rfm_segment`. Table: At Risk customers with `monetary`, `recency_days`. Matrix cohort: signup year x Orders per Customer. Cards: Repeat Rate %, At-Risk Revenue at Stake. Loyalty vs non-loyalty clustered bar (Orders per Customer). |
| 4 | **Marketing & Discounts** | Bar: Marketing ROI by channel with `[ROI Flag]` colour (green >0.5, amber, red). Scatter: spend vs attributed revenue by campaign. Column: Profit per order by `discount_band` (orders[discount_band]). Table: campaign ROAS, CTR, cost per order. |
| 5 | **Support & Retention** | Column: Avg CSAT by `resolution_band`. Bar: Avg resolution hours by ticket_category. Cards: Avg CSAT, % Dissatisfied, Tickets per 100 Orders. |
| 6 | **Drill-through: Customer 360** | Drill-through field `dim_customer[customer_id]` (keep all filters on). Cards: segment, orders, revenue, profit, last purchase; table of orders; ticket history. Add a back button. |
| 7 | **Drill-through: Product / Category** | Drill-through field `dim_product[category]`; trend line, top 10 products, margin by channel. |
| 8 | **Insights & Recommendations** | Text boxes with the five recommendations from the executive report. |

Right-click any customer in page 3's At-Risk table > **Drill through > Customer 360**. Add a Tooltip page (hidden) with mini revenue trend for category bars.

## 4. Polish checklist
Consistent 16:9 canvas, KPI cards across the top, no more than 6-7 visuals per page, axis titles on, alt text on every visual, Sync slicers (View > Sync slicers) for Year/Region, Performance analyzer < 1s per visual, save as `NorthStar_Dashboard.pbix`, export a PDF of all pages.

## 5. Optional Tableau view
Connect to the same 7 CSVs, relate on the keys above, and build one dashboard: (a) monthly revenue line with year parameter, (b) segment treemap, (c) channel ROI bar with reference line at 0, (d) a drill-down action from segment to customer list. Rebuild `Net Revenue` as `SUM(IF [is_revenue]=1 THEN [net_revenue] END)`.
