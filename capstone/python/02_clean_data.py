"""
02_clean_data.py  - cleans raw CSVs, logs every quality issue, writes clean star-schema CSVs.
Outputs: data/clean/*.csv, data/clean/_quarantine/*.csv, docs/data_quality_log.csv
"""
import re, numpy as np, pandas as pd
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW, CLEAN, DOCS = ROOT/"data/raw", ROOT/"data/clean", ROOT/"docs"
(CLEAN/"_quarantine").mkdir(parents=True, exist_ok=True)
log = []
def note(table, issue, n, action):
    log.append({"check_id": f"DQ{len(log)+1:02d}", "table": table, "issue": issue, "rows_affected": int(n), "action": action})

def parse_dates(s):
    """Handles mixed ISO (YYYY-MM-DD) and DD-MM-YYYY strings."""
    s = s.astype(str).str.strip()
    iso = s.str.match(r"^\d{4}-\d{2}-\d{2}")
    out = pd.to_datetime(s.where(iso), format="%Y-%m-%d", errors="coerce")
    out = out.fillna(pd.to_datetime(s.where(~iso), format="%d-%m-%Y", errors="coerce"))
    return out, int((~iso).sum())

# ---------------------------------------------------------------- customers
c = pd.read_csv(RAW/"customers_raw.csv")
n0 = len(c); c = c.drop_duplicates("customer_id"); note("customers", "Duplicate customer_id rows", n0-len(c), "Dropped duplicates (kept first)")
c["signup_date"], nfmt = parse_dates(c.signup_date); note("customers", "signup_date in DD-MM-YYYY instead of ISO", nfmt, "Parsed both formats to DATE")
bad_case = (c.region != c.region.str.strip().str.title()).sum(); c["region"] = c.region.str.strip().str.title()
note("customers", "Inconsistent region case/whitespace", bad_case, "Trimmed and title-cased")
gmap = {"f":"Female","female":"Female","m":"Male","male":"Male","other":"Other"}
raw_g = c.gender.copy(); c["gender"] = c.gender.str.strip().str.lower().map(gmap)
note("customers", "Gender coded inconsistently (F/M/female/'male ')", (raw_g != c.gender).sum(), "Standardised to Female/Male/Other")
out = (c.age > 90) | (c.age < 16); note("customers", "Impossible ages (999)", out.sum(), "Set to NULL (age_group = 'Unknown')"); c.loc[out, "age"] = np.nan
note("customers", "Missing age", c.age.isna().sum() - out.sum(), "Left NULL; age_group = 'Unknown' (no imputation to avoid bias)")
c["age_group"] = pd.cut(c.age, [0,24,34,44,54,200], labels=["18-24","25-34","35-44","45-54","55+"]).astype(object).fillna("Unknown")
c["age"] = c.age.astype("Int64")

# ----------------------------------------------------------------- products
p = pd.read_csv(RAW/"products_raw.csv")
n_case = (p.category != p.category.str.title()).sum()
p["category"] = p.category.str.strip().str.title().str.replace("& K", "& K").replace({"Home & Kitchen":"Home & Kitchen"})
p["category"] = p.category.replace({"Home & Kitchen":"Home & Kitchen"})
note("products", "Category case inconsistent (e.g. ELECTRONICS)", n_case, "Title-cased")
miss = p.unit_cost.isna(); margin = (1 - p.unit_cost/p.unit_price).groupby(p.category).median()
p.loc[miss, "unit_cost"] = (p.unit_price * (1 - p.category.map(margin)))[miss].round(2)
note("products", "Missing unit_cost", miss.sum(), "Imputed with category median margin")
p["unit_margin_pct"] = ((p.unit_price - p.unit_cost) / p.unit_price).round(4)

# ------------------------------------------------------------------- orders
o = pd.read_csv(RAW/"orders_raw.csv")
n0 = len(o); o = o.drop_duplicates("order_id"); note("orders", "Duplicate order rows", n0-len(o), "Dropped duplicates")
o["order_date"], nfmt = parse_dates(o.order_date); note("orders", "order_date in DD-MM-YYYY", nfmt, "Parsed both formats")
raw = o.sales_channel.copy(); o["sales_channel"] = o.sales_channel.str.strip().str.title().replace({"Mobile App":"Mobile App"})
note("orders", "sales_channel case/whitespace variants", (raw != o.sales_channel).sum(), "Trimmed and title-cased")
raw = o.order_status.copy(); o["order_status"] = o.order_status.str.strip().str.title()
note("orders", "order_status lower-case variants", (raw != o.order_status).sum(), "Title-cased")
orphan = ~o.customer_id.isin(c.customer_id)
o[orphan].to_csv(CLEAN/"_quarantine/orders_orphan_customers.csv", index=False)
note("orders", "Orders referencing unknown customer_id (C99999)", orphan.sum(), "Quarantined (excluded from analysis)")
o = o[~orphan]

# -------------------------------------------------------------- order items
i = pd.read_csv(RAW/"order_items_raw.csv")
bad_q = i.quantity <= 0; big_q = i.quantity > 50
i[bad_q | big_q].to_csv(CLEAN/"_quarantine/order_items_bad_quantity.csv", index=False)
note("order_items", "Zero/negative quantity", bad_q.sum(), "Quarantined"); note("order_items", "Bulk-entry outlier quantity (>50)", big_q.sum(), "Quarantined")
i = i[~(bad_q | big_q)]
mp = i.unit_price.isna(); i.loc[mp, "unit_price"] = i.product_id[mp].map(p.set_index("product_id").unit_price)
note("order_items", "Missing unit_price", mp.sum(), "Filled with product list price")
orph = ~i.order_id.isin(o.order_id); note("order_items", "Items whose order was removed", orph.sum(), "Dropped (referential integrity)"); i = i[~orph]

# ------------------------------------------------------------------ tickets
t = pd.read_csv(RAW/"support_tickets_raw.csv")
t["created_date"], nfmt = parse_dates(t.created_date); note("support_tickets", "created_date in DD-MM-YYYY", nfmt, "Parsed both formats")
t["priority"] = t.priority.str.strip().str.title()
bad = ~t.csat_score.between(1, 5) & t.csat_score.notna(); note("support_tickets", "CSAT outside 1-5 (0/6/9)", bad.sum(), "Set to NULL"); t.loc[bad, "csat_score"] = np.nan
neg = t.resolution_hours < 0; note("support_tickets", "Negative resolution_hours", neg.sum(), "Set to NULL"); t.loc[neg, "resolution_hours"] = np.nan
orph = ~t.order_id.isin(o.order_id); note("support_tickets", "Tickets whose order was removed", orph.sum(), "Dropped"); t = t[~orph]
t["csat_score"] = t.csat_score.astype("Int64")

# ---------------------------------------------------------------- campaigns
m = pd.read_csv(RAW/"campaigns_raw.csv")
for col in ("budget", "spend"): m[col] = m[col].astype(str).str.replace(r"[$,]", "", regex=True).astype(float)
note("campaigns", "budget/spend stored as text with $ and commas", len(m)*2, "Converted to numeric")
m["start_date"], m["end_date"] = pd.to_datetime(m.start_date), pd.to_datetime(m.end_date)

# =================================================== BUILD ANALYTICAL TABLES
disc = o.set_index("order_id")
f = i.merge(o[["order_id","customer_id","order_date","sales_channel","campaign_id","discount_pct","order_status"]], on="order_id")
f = f.merge(p[["product_id","unit_cost"]], on="product_id")
f["gross_revenue"] = (f.quantity * f.unit_price).round(2)
f["net_revenue"]   = (f.gross_revenue * (1 - f.discount_pct)).round(2)
f["cost"]          = (f.quantity * f.unit_cost).round(2)
f["profit"]        = (f.net_revenue - f.cost).round(2)
f["date_key"]      = f.order_date.dt.strftime("%Y%m%d").astype(int)
f["is_revenue"]    = (f.order_status == "Completed").astype(int)
fact = f[["order_item_id","order_id","customer_id","product_id","campaign_id","date_key","sales_channel","order_status",
          "quantity","unit_price","unit_cost","discount_pct","gross_revenue","net_revenue","cost","profit","is_revenue"]]
note("fact_order_items", "Rows in final fact table", len(fact), "Loaded to analytical model")

d = pd.DataFrame({"full_date": pd.date_range("2022-01-01", "2025-12-31")})
d["date_key"] = d.full_date.dt.strftime("%Y%m%d").astype(int)
d["year"], d["quarter"], d["month_num"] = d.full_date.dt.year, d.full_date.dt.quarter, d.full_date.dt.month
d["month_name"], d["year_month"] = d.full_date.dt.strftime("%b"), d.full_date.dt.strftime("%Y-%m")
d["day_name"], d["is_weekend"] = d.full_date.dt.strftime("%a"), (d.full_date.dt.dayofweek >= 5).astype(int)
d["full_date"] = d.full_date.dt.strftime("%Y-%m-%d")

t_out = t.copy(); t_out["date_key"] = t_out.created_date.dt.strftime("%Y%m%d").astype(int)
t_out = t_out.drop(columns="created_date")
o_out = o.copy(); o_out["date_key"] = o_out.order_date.dt.strftime("%Y%m%d").astype(int)
o_out = o_out.drop(columns="order_date")
c["signup_date"] = c.signup_date.dt.strftime("%Y-%m-%d")
for col in ("start_date","end_date"): m[col] = m[col].dt.strftime("%Y-%m-%d")

for name, df in {"dim_customer":c,"dim_product":p,"dim_campaign":m,"dim_date":d,"orders":o_out,
                 "fact_order_items":fact,"fact_support_tickets":t_out}.items():
    df.to_csv(CLEAN/f"{name}.csv", index=False)
pd.DataFrame(log).to_csv(DOCS/"data_quality_log.csv", index=False)
print(pd.DataFrame(log).to_string(index=False))
