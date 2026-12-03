---
title: "NorthStar Retail Co. - Multi-Channel Business Insights"
subtitle: "Executive Summary, Methodology and Recommendations (2023-2025)"
---

*Fictional company, synthetic data. Figures demonstrate the analytical method and are not real-world benchmarks.*

# 1. Executive summary

NorthStar earned **$5.11M net revenue and $1.49M profit (29.2% margin)** from 26,120 completed orders and 4,146 buying customers over three years. Revenue doubled in 2024 (+102%) and then **fell 10.5% in 2025 to $1.91M**. Five findings explain where the money is made and lost:

1. **Growth has stalled because acquisition dried up.** New sign-ups fell from 2,181 (2023) to 1,444 (2024) to 253 (2025). Revenue lost in 2025 ($226k) came mainly from fewer orders per customer (-$197k), with lower basket value a smaller drag (-$47k). A baseline forecast puts H1 2026 revenue near $0.82M, about 8% below H1 2025.
2. **Value is concentrated.** The top 20% of customers produce 52% of revenue. Champions (24% of customers) generate 51% and Loyal customers another 25%. **499 At Risk customers hold $589k of lifetime revenue** and have been inactive for about 10 months.
3. **Email is the only clearly profitable paid channel.** Email returns $15.81 revenue per $1 (profit ROI +248%) on 6.6% of spend. Paid Social and Display take 51% of spend and lose about 40 cents of profit per dollar. Search and Affiliate roughly break even.
4. **Discounts do not pay for themselves.** Units per order are identical with or without a discount (2.37 vs 2.38, p = 0.42), yet profit per order falls from $66 at full price to $14 at 21-25% off.
5. **Slow support costs repeat sales.** Tickets resolved in 48h+ score CSAT 1.99 (71% dissatisfied) versus 4.36 under 12 hours. Dissatisfied customers repurchase within 180 days at 48% versus 65% (odds ratio 0.47, 95% CI 0.37-0.60, controlling for prior orders).

# 2. Business questions and answers

| Question | Answer | Evidence |
|--------|------------------------------------------|-----|
| BQ1 Trend and drivers | Online grew from 48% to 60% of revenue while Retail Store shrank from 25% to 11% (it has the best margin, 31%). Electronics is 52% of revenue but only 19.6% margin; Beauty (56%) and Fashion (46%) are the margin leaders. Seasonality peaks in Nov-Dec each year. | Charts 1-4 |
| BQ2 Segments | Champions + Loyal = 76% of revenue from 46% of customers. Hibernating customers are 28% of the base but 7.6% of revenue. | Chart 5 |
| BQ3 Marketing | ROI by channel: Email +2.48, Affiliate +0.02, Search 0.00, Social -0.39, Display -0.41. Cost per attributed order is $11 for Email versus $64-66 for Social and Display. Differences in ROAS between channels are statistically significant (Kruskal-Wallis p = 0.004, n = 30 campaigns). | Chart 6 |
| BQ4 Discounts | Discounted orders earn $44.5 profit vs $66.2 at full price; margin drops from 32.4% to 8.8% at the deepest tier. No basket-size lift. | Chart 7 |
| BQ5 Support | Resolution time and CSAT correlate strongly (Spearman -0.63). Delivery tickets are slowest (34 hours) and Electronics generates the most tickets (16.6 per 100 orders vs about 13.8 elsewhere). | Chart 8 |
| BQ6 Regions | West and South are 63% of revenue because they have more customers; revenue per buyer is the same across regions (about $1,200-1,250, p = 0.74). No regional performance gap exists. | SQL q6 |
| BQ7 Acquisition and loyalty | Acquisition channel does not predict lifetime value (p = 0.91). Loyalty members order 28% more often (7.3 vs 5.7) at the same order value; median revenue $988 vs $788. | SQL q7 |

![Monthly net revenue and profit](../images/01_monthly_trend.png){width=6in}

![Marketing ROI by channel and campaign scatter](../images/06_marketing.png){width=6in}

# 3. Recommendations

| # | Action | Rationale | Suggested measure of success |
|-|--------------------------|------------------------|--------------------|
| 1 | **Move 30-50% of Paid Social and Display budget** (about $115k over three years) into Email, Search and a controlled test of new acquisition channels. Run a geo or audience holdout to confirm incrementality before cutting fully. | Social/Display lose about 40% on profit; Email returns +248%. | Blended marketing ROI above 0.5; cost per order below $40 |
| 2 | **Cap promotions at 10% and retire the 21-25% tier** unless a promo is clearing stock. Test targeted offers instead of blanket discounts. | No basket lift; 21-25% orders earn $14 profit vs $66. | Margin back toward 30%; unchanged units per order |
| 3 | **Set a 48-hour resolution SLA**, prioritising Delivery and Electronics tickets. | 48h+ tickets are 16% of rated tickets with 71% dissatisfied; dissatisfied customers repurchase 17 points less. | Share of tickets over 48h below 5%; % dissatisfied below 10% |
| 4 | **Launch an Email win-back for the 499 At Risk customers**, then Needs Attention. | $589k lifetime revenue; Email is the cheapest channel. | Reactivation rate; recovered revenue |
| 5 | **Rebuild the acquisition engine and grow loyalty enrolment.** Target several hundred new customers per quarter; push the 63% of customers without loyalty status. | Sign-ups collapsed 83% in 2025; members buy 28% more often. | New customers per quarter; loyalty share above 50% |

Secondary: review Electronics pricing or supplier cost (largest revenue line, lowest margin), and keep margin-rich Retail Store traffic from eroding further.

# 4. Methodology (summary)

Raw files from six sources (customers, products, orders, order items, campaigns, support tickets) were cleaned in Python with 23 logged checks (about 9,000 row-level fixes: duplicates, mixed date formats, inconsistent categories, impossible values, orphans, missing prices). The clean star schema was loaded into SQL (7 tables, foreign keys enforced; 0 integrity violations; revenue reconciles within $0.50). Analysis used CTEs, window functions (LAG, NTILE, RANK, running totals), RFM scoring and cohort retention in SQL, then EDA and hypothesis tests in Python (Welch t-test, Mann-Whitney, Kruskal-Wallis, chi-square, logistic regression, Holt-Winters forecast). A Power BI dashboard (six pages plus two drill-through pages) presents the results. Revenue counts Completed orders only.

# 5. Limitations and next steps

- Data are synthetic; effects were not validated against a real business.
- Observational design: support, discount and loyalty results are associations, not causal proof.
- Marketing uses last-touch attribution on 30 campaigns and ignores incrementality and fixed costs.
- Next: customer-level acquisition cost, price-elasticity test for discounts, churn-risk model on RFM plus support features, and a rolling forecast.
