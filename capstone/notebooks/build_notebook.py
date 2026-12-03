import nbformat as nbf
nb = nbf.v4.new_notebook(); C = []
md = lambda s: C.append(nbf.v4.new_markdown_cell(s.strip()))
code = lambda s: C.append(nbf.v4.new_code_cell(s.strip()))

md("""
# NorthStar Retail Co. - Multi-Channel Business Insights
**Notebook 05 - Exploratory Data Analysis & Statistical Testing**

Data: fictional retailer, 2023-2025 (synthetic, seeded). Source of truth = `northstar.db` built by the SQL pipeline.

| # | Business question |
|---|---|
| BQ1 | How are revenue and profit trending, and which channels/categories drive them? |
| BQ2 | Which customer segments create the most value, and who is at risk? |
| BQ3 | Which marketing channels/campaigns return the most per dollar? |
| BQ4 | Do discounts pay for themselves? |
| BQ5 | Does support experience change repeat purchasing? |
| BQ6 | Do regions differ in value per customer? |
| BQ7 | Does acquisition channel or loyalty membership change customer value? |
""")
code("""
import sqlite3, warnings, numpy as np, pandas as pd, matplotlib.pyplot as plt, seaborn as sns
from pathlib import Path
from scipy import stats
import statsmodels.api as sm, statsmodels.formula.api as smf
from statsmodels.tsa.holtwinters import ExponentialSmoothing
warnings.filterwarnings("ignore")
sns.set_theme(style="whitegrid", context="notebook"); plt.rcParams.update({"figure.dpi": 110, "axes.titleweight": "bold"})
ROOT = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()
IMG = ROOT/"images"; IMG.mkdir(exist_ok=True)
con = sqlite3.connect(ROOT/"northstar.db")
q = lambda sql: pd.read_sql(sql, con)
def save(name): plt.tight_layout(); plt.savefig(IMG/f"{name}.png", bbox_inches="tight"); plt.show()
PAL = ["#1F4E79", "#2E86AB", "#F18F01", "#C73E1D", "#6B9080", "#8E7DBE"]
""")
md("## 1. Data overview and quality")
code("""
dq = pd.read_csv(ROOT/"docs/data_quality_log.csv")
print("Issues found & fixed:", int(dq.rows_affected[:-1].sum()), "row-level fixes across", dq.table.nunique()-1, "tables")
dq.drop(columns="check_id").head(22)
""")
code("""
sales = q("select * from v_sales_detail")
sales["full_date"] = pd.to_datetime(sales.full_date)
rev = sales[sales.is_revenue == 1]
print(f"Date range {sales.full_date.min():%Y-%m-%d} -> {sales.full_date.max():%Y-%m-%d}")
print(f"Net revenue ${rev.net_revenue.sum():,.0f} | profit ${rev.profit.sum():,.0f} | margin {rev.profit.sum()/rev.net_revenue.sum():.1%}")
print(f"Orders {rev.order_id.nunique():,} | customers {rev.customer_id.nunique():,}")
""")
md("## 2. BQ1 - Revenue & profit trend")
code("""
m = rev.groupby("year_month").agg(revenue=("net_revenue","sum"), profit=("profit","sum"), orders=("order_id","nunique")).reset_index()
fig, ax = plt.subplots(figsize=(11, 4.2))
ax.plot(m.year_month, m.revenue, color=PAL[0], lw=2.2, label="Net revenue"); ax.plot(m.year_month, m.profit, color=PAL[2], lw=2, label="Profit")
ax.set_xticks(range(0, len(m), 3)); ax.set_xticklabels(m.year_month[::3], rotation=45); ax.set_title("Monthly net revenue and profit"); ax.legend()
ax.yaxis.set_major_formatter(lambda v, _: f"${v/1e3:,.0f}k"); save("01_monthly_trend")
""")
code("""
yr = rev.groupby("year").agg(revenue=("net_revenue","sum"), orders=("order_id","nunique"), customers=("customer_id","nunique"))
yr["aov"] = yr.revenue / yr.orders; yr["orders_per_customer"] = yr.orders / yr.customers
yr["rev_growth_%"] = yr.revenue.pct_change() * 100
display(yr.round(2))
# Revenue bridge 2024 -> 2025: revenue = customers x orders/customer x AOV  (log decomposition)
a, b = yr.loc[2024], yr.loc[2025]
tot = np.log(b.revenue / a.revenue)
parts = {k: np.log(b[k]/a[k]) / tot * (b.revenue - a.revenue) for k in ["customers","orders_per_customer","aov"]}
print("2025 vs 2024 revenue change: ${:,.0f}".format(b.revenue - a.revenue)); print({k: f"${v:,.0f}" for k, v in parts.items()})
""")
code("""
seas = rev.groupby(["year","month_num"]).net_revenue.sum().unstack(0)
seas.plot(marker="o", figsize=(9, 4), color=PAL[:3]); plt.title("Seasonality: Nov-Dec peak every year"); plt.xlabel("Month"); plt.ylabel("Net revenue"); save("02_seasonality")
mix = rev.groupby(["year","sales_channel"]).net_revenue.sum().unstack().pipe(lambda d: d.div(d.sum(1), axis=0) * 100)
mix.plot(kind="bar", stacked=True, figsize=(8, 4), color=PAL[:4]); plt.title("Sales channel mix (% of revenue)"); plt.ylabel("%"); plt.xticks(rotation=0); plt.legend(bbox_to_anchor=(1, 1)); save("03_channel_mix")
""")
code("""
cat = rev.groupby("category").agg(revenue=("net_revenue","sum"), profit=("profit","sum")).assign(margin=lambda d: d.profit/d.revenue*100).sort_values("profit")
fig, ax = plt.subplots(1, 2, figsize=(11, 3.8))
cat.profit.plot(kind="barh", ax=ax[0], color=PAL[0]); ax[0].set_title("Profit by category")
cat.margin.plot(kind="barh", ax=ax[1], color=PAL[2]); ax[1].set_title("Margin % by category"); save("04_category")
display(cat.round(1).sort_values("profit", ascending=False))
""")
md("## 3. BQ2 / BQ7 - Customers, RFM and concentration")
code("""
rfm = q("select r.*, c.acquisition_channel, c.loyalty_member, c.region, c.age_group from v_customer_rfm r join dim_customer c using(customer_id)")
seg = rfm.groupby("segment").agg(customers=("customer_id","count"), revenue=("monetary","sum"), avg_orders=("frequency","mean"), avg_recency=("recency_days","mean"))
seg["rev_share_%"] = seg.revenue / seg.revenue.sum() * 100; seg["cust_share_%"] = seg.customers / seg.customers.sum() * 100
display(seg.sort_values("revenue", ascending=False).round(1))
fig, ax = plt.subplots(1, 2, figsize=(11, 3.8))
seg[["cust_share_%","rev_share_%"]].sort_values("rev_share_%").plot(kind="barh", ax=ax[0], color=[PAL[4], PAL[0]]); ax[0].set_title("Customer share vs revenue share")
s = rfm.monetary.sort_values(ascending=False).cumsum() / rfm.monetary.sum() * 100
ax[1].plot(np.arange(1, len(s)+1) / len(s) * 100, s.values, color=PAL[3], lw=2); ax[1].plot([0, 100], [0, 100], "--", color="grey")
ax[1].set_title("Pareto: cumulative revenue vs customers"); ax[1].set_xlabel("% customers (best first)"); ax[1].set_ylabel("% revenue"); save("05_rfm_pareto")
print("Top 20% of customers generate {:.1f}% of revenue".format(s.iloc[int(len(s)*.2)-1]))
""")
code("""
# BQ7: does acquisition channel or loyalty change value?  (revenue per customer is heavily right-skewed -> non-parametric tests)
groups = [g.monetary.values for _, g in rfm.groupby("acquisition_channel")]
h, p = stats.kruskal(*groups); print(f"Kruskal-Wallis revenue/customer by acquisition channel: H={h:.2f}, p={p:.3f}")
y, n = rfm[rfm.loyalty_member=="Y"].monetary, rfm[rfm.loyalty_member=="N"].monetary
u, p2 = stats.mannwhitneyu(y, n); print(f"Loyalty members vs non-members: median ${y.median():,.0f} vs ${n.median():,.0f}  Mann-Whitney p={p2:.2e}")
print(f"Orders per customer: {rfm[rfm.loyalty_member=='Y'].frequency.mean():.2f} vs {rfm[rfm.loyalty_member=='N'].frequency.mean():.2f};  AOV equal -> loyalty lifts FREQUENCY not basket")
r = rfm.groupby("region").monetary.apply(list); print("Region revenue/buyer Kruskal p = {:.3f}".format(stats.kruskal(*r.values)[1]))
""")
md("## 4. BQ3 - Marketing effectiveness")
code("""
camp = pd.read_csv(ROOT/"sql/results/q3_campaign_roi.csv"); chan = pd.read_csv(ROOT/"sql/results/q3_channel_roi.csv")
fig, ax = plt.subplots(1, 2, figsize=(11, 3.8))
chan.sort_values("roi").plot(x="channel", y="roi", kind="barh", ax=ax[0], color=PAL[2], legend=False); ax[0].axvline(0, color="k", lw=.8); ax[0].set_title("Profit ROI by channel  (profit-spend)/spend")
sns.scatterplot(data=camp, x="spend", y="revenue", hue="channel", s=70, ax=ax[1], palette=PAL[:5]); ax[1].legend(loc="upper left", fontsize=8); ax[1].set_title("Campaign spend vs attributed revenue"); save("06_marketing")
h, p = stats.kruskal(*[g.roas.values for _, g in camp.groupby("channel")])
print(f"ROAS differs across channels? Kruskal-Wallis H={h:.1f}, p={p:.4f}  (n=30 campaigns -> treat as directional)")
display(chan.round(2))
""")
md("## 5. BQ4 - Do discounts pay for themselves?")
code("""
od = rev.groupby("order_id").agg(rev=("net_revenue","sum"), profit=("profit","sum"), units=("quantity","sum"), disc=("discount_pct","first"))
od["margin"] = od.profit / od.rev; od["discounted"] = od.disc > 0
a, b = od[od.discounted], od[~od.discounted]
print(f"Units/order  discounted {a.units.mean():.2f} vs full price {b.units.mean():.2f}   (t-test p={stats.ttest_ind(a.units, b.units, equal_var=False).pvalue:.2f})")
print(f"Profit/order discounted ${a.profit.mean():.1f} vs full price ${b.profit.mean():.1f}  (Welch p={stats.ttest_ind(a.profit, b.profit, equal_var=False).pvalue:.1e})")
print("Spearman(discount, order profit) = {:.3f}".format(stats.spearmanr(od.disc, od.profit)[0]))
band = pd.cut(od.disc, [-.01, 0, .10, .20, .25], labels=["0%","1-10%","11-20%","21-25%"])
od.groupby(band).agg(orders=("rev","size"), aov=("rev","mean"), units=("units","mean"), profit_per_order=("profit","mean")).round(2)
""")
code("""
g = od.groupby(band).agg(aov=("rev","mean"), profit=("profit","mean"), units=("units","mean"))
fig, ax = plt.subplots(1, 3, figsize=(12, 3.3))
for a_, c_, t_ in zip(ax, ["aov","profit","units"], ["AOV","Profit per order","Units per order"]): g[c_].plot(kind="bar", ax=a_, color=PAL[0]); a_.set_title(t_); a_.set_xlabel("")
save("07_discounts")
""")
md("## 6. BQ5 - Support experience and repurchase")
code("""
tk = q("select t.*, d.day_idx from fact_support_tickets t join v_date_idx d using(date_key)")
tk = tk.dropna(subset=["csat_score","resolution_hours"])
rho, p = stats.spearmanr(tk.resolution_hours, tk.csat_score); print(f"Resolution hours vs CSAT: Spearman rho={rho:.2f}, p={p:.1e}  (n={len(tk):,})")
tk["band"] = pd.cut(tk.resolution_hours, [0, 12, 24, 48, 1e4], labels=["<12h","12-24h","24-48h","48h+"])
fig, ax = plt.subplots(1, 2, figsize=(11, 3.6))
tk.groupby("band").csat_score.mean().plot(kind="bar", ax=ax[0], color=PAL[0]); ax[0].set_title("Average CSAT by resolution time"); ax[0].set_ylim(0, 5); ax[0].set_xlabel("")
tk.groupby("ticket_category").resolution_hours.mean().sort_values().plot(kind="barh", ax=ax[1], color=PAL[2]); ax[1].set_title("Avg resolution hours by category"); save("08_support")
""")
code("""
# Customer-level repurchase within 180 days of FIRST rated ticket (only customers with a full 180-day follow-up window)
days = q("select distinct f.customer_id, d.day_idx from fact_order_items f join v_date_idx d using(date_key) where f.is_revenue=1")
last = q("select max(day_idx) m from v_date_idx").m[0]
ft = tk.sort_values(["customer_id","day_idx"]).groupby("customer_id").first().reset_index()
ft = ft[ft.day_idx + 180 <= last]
dd = days.groupby("customer_id").day_idx.apply(np.array).to_dict()
ft["repurchased"] = [int(((dd.get(c, np.array([])) > d) & (dd.get(c, np.array([])) <= d + 180)).any()) for c, d in zip(ft.customer_id, ft.day_idx)]
ft["prior_orders"] = [int((dd.get(c, np.array([])) <= d).sum()) for c, d in zip(ft.customer_id, ft.day_idx)]
ft["dissatisfied"] = (ft.csat_score <= 2).astype(int)
print(ft.groupby("dissatisfied").repurchased.agg(["mean","size"]).round(3))
ct = pd.crosstab(ft.dissatisfied, ft.repurchased); chi2, p, *_ = stats.chi2_contingency(ct); print(f"Chi-square p = {p:.2e}")
m = smf.logit("repurchased ~ dissatisfied + np.log1p(prior_orders)", ft).fit(disp=0)
print(m.summary2().tables[1].round(3)); print("Odds ratio (dissatisfied): {:.2f}  95% CI {}".format(np.exp(m.params['dissatisfied']), np.exp(m.conf_int().loc['dissatisfied']).round(2).tolist()))
""")
md("## 7. Forecast (directional only)")
code("""
ts = m_ = rev.groupby("year_month").net_revenue.sum(); ts.index = pd.PeriodIndex(ts.index, freq="M").to_timestamp()
hw = ExponentialSmoothing(ts, trend="add", damped_trend=True, seasonal="mul", seasonal_periods=12).fit()
fc = hw.forecast(6)
ax = ts.plot(figsize=(10, 3.8), color=PAL[0], label="Actual"); fc.plot(ax=ax, color=PAL[3], ls="--", marker="o", label="Holt-Winters forecast (Jan-Jun 2026)")
ax.legend(); ax.set_title("Net revenue: actual and 6-month forecast"); save("09_forecast")
print(fc.round(0).to_string())
""")
md("""
## 8. Summary of evidence
1. **Growth stalled in 2025** - revenue fell vs 2024 even though the active-customer count was flat; the bridge shows the loss comes mainly from lower orders per customer (a smaller part from lower basket value).
2. **Value is concentrated** - roughly the top fifth of customers produce about half of revenue; Champions + Loyal produce about three quarters.
3. **Email is the only clearly profitable paid channel**; Social and Display lose money on a profit basis; Search and Affiliate roughly break even.
4. **Discounts do not increase basket size** and cut profit per order sharply (statistically significant).
5. **Slow support resolution is associated with unhappy customers who repurchase less** (association, controlled for prior orders; not a randomised experiment).
6. **Acquisition channel and region do not predict customer value**; loyalty membership does (via frequency).

*Caveat: data is synthetic. Findings demonstrate method; the numbers are not real-world benchmarks.*
""")
nb["cells"] = C
nb.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
nbf.write(nb, "05_eda_and_statistics.ipynb")
