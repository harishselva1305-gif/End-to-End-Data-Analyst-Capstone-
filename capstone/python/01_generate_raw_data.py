"""
01_generate_raw_data.py
Generates a FICTIONAL multi-channel retailer ("NorthStar Retail Co.") with deliberately
messy raw data (duplicates, bad formats, outliers, orphans) so the cleaning step is real.
Seeded -> fully reproducible.  Period: 2023-01-01 .. 2025-12-31
"""
import numpy as np, pandas as pd
from pathlib import Path

RNG = np.random.default_rng(42)
OUT = Path(__file__).resolve().parents[1] / "data" / "raw"
OUT.mkdir(parents=True, exist_ok=True)
START, END = pd.Timestamp("2023-01-01"), pd.Timestamp("2025-12-31")

# ---------------------------------------------------------------- products
cats = {
    "Electronics":     (["Phones","Laptops","Audio","Wearables","Cameras","Accessories"], 180, 0.22),
    "Home & Kitchen":  (["Cookware","Appliances","Decor","Storage"], 60, 0.38),
    "Fashion":         (["Men","Women","Kids","Footwear"], 45, 0.50),
    "Beauty":          (["Skincare","Makeup","Haircare"], 28, 0.58),
    "Sports":          (["Fitness","Outdoor","Team Sports"], 70, 0.40),
    "Office":          (["Furniture","Stationery","Tech Supplies"], 40, 0.35),
}
prod = []
pid = 1
for c, (subs, base, margin) in cats.items():
    for s in subs:
        for k in range(3):
            price = round(float(base * RNG.lognormal(0, .45)), 2)
            cost = round(price * (1 - margin * RNG.uniform(.8, 1.2)), 2)
            prod.append((f"P{pid:03d}", f"{s} Item {k+1}", c, s, cost, price))
            pid += 1
products = pd.DataFrame(prod, columns=["product_id","product_name","category","sub_category","unit_cost","unit_price"])
N_PROD = len(products)

# --------------------------------------------------------------- customers
N_CUST = 5000
regions = {"North":["Delhi","Chandigarh","Jaipur"],"South":["Chennai","Bengaluru","Hyderabad"],
           "East":["Kolkata","Bhubaneswar","Guwahati"],"West":["Mumbai","Pune","Ahmedabad"]}
reg_w = [.22,.30,.15,.33]
acq = ["Organic","Paid Search","Paid Social","Email","Referral","Affiliate"]
acq_w = [.30,.20,.20,.12,.10,.08]
cust_reg = RNG.choice(list(regions), N_CUST, p=reg_w)
signup = START - pd.to_timedelta(RNG.integers(0, 365, N_CUST), unit="D") + pd.to_timedelta(
        (RNG.beta(1.1, 1.6, N_CUST) * (END - START).days * .93).astype(int), unit="D")
customers = pd.DataFrame({
    "customer_id": [f"C{i:05d}" for i in range(1, N_CUST+1)],
    "customer_name": [f"Customer {i}" for i in range(1, N_CUST+1)],
    "gender": RNG.choice(["Female","Male","Other"], N_CUST, p=[.48,.49,.03]),
    "age": np.clip(RNG.normal(36, 11, N_CUST).round(), 18, 75).astype(int),
    "region": cust_reg,
    "city": [RNG.choice(regions[r]) for r in cust_reg],
    "signup_date": signup,
    "acquisition_channel": RNG.choice(acq, N_CUST, p=acq_w),
    "loyalty_member": RNG.choice(["Y","N"], N_CUST, p=[.35,.65]),
})
customers["signup_date"] = customers["signup_date"].clip(upper=END - pd.Timedelta(days=5))

# --------------------------------------------------------------- campaigns
camp_spec = []
cid = 1
BUDGET_SCALE = 0.15   # keeps total marketing spend at a realistic share of revenue
chan_cfg = {  # channel: (monthly budget, cpm, ctr, relative conversion power)
    "Email":(6000,4,.040,1.9),"Paid Search":(22000,11,.035,1.2),"Paid Social":(26000,8,.018,.55),
    "Affiliate":(12000,6,.025,.95),"Display":(15000,3.5,.006,.35)}
for y in (2023, 2024, 2025):
    for ch, (b, cpm, ctr, _) in chan_cfg.items():
        for half in (0, 1):
            s = pd.Timestamp(y, 1 + half*6, 1) + pd.Timedelta(days=int(RNG.integers(0, 20)))
            e = s + pd.Timedelta(days=int(RNG.integers(60, 120)))
            budget = round(b * BUDGET_SCALE * RNG.uniform(2, 4) * (1 + .1*(y-2023)), 2)
            spend = round(budget * RNG.uniform(.85, 1.02), 2)
            imps = int(spend / cpm * 1000 * RNG.uniform(.9, 1.1))
            clicks = int(imps * ctr * RNG.uniform(.85, 1.15))
            camp_spec.append((f"CMP{cid:03d}", f"{ch} {y} H{half+1}", ch, s, e, budget, spend, imps, clicks))
            cid += 1
campaigns = pd.DataFrame(camp_spec, columns=["campaign_id","campaign_name","channel","start_date","end_date","budget","spend","impressions","clicks"])
conv_power = {k: v[3] for k, v in chan_cfg.items()}

# ------------------------------------------------------------------ orders
days = pd.date_range(START, END)
mw = np.array([.9,.85,.95,.95,1.0,1.0,.95,1.0,1.05,1.15,1.45,1.55])   # monthly seasonality (Nov/Dec peak)
dw = np.array([mw[d.month-1] * (1 + .35 * (d - START).days / len(days)) * (1.12 if d.dayofweek >= 5 else 1) for d in days])
dw /= dw.sum()
N_ORD = 31000
activity = RNG.gamma(.9, 1.0, N_CUST)
activity[customers["loyalty_member"].eq("Y").values] *= 1.5
activity /= activity.sum()
o_cust = RNG.choice(N_CUST, N_ORD, p=activity)
o_date = days[RNG.choice(len(days), N_ORD, p=dw)]
sg = customers["signup_date"].values[o_cust]
o_date = pd.DatetimeIndex(np.maximum(o_date.values, sg + np.timedelta64(1, "D")))
o_date = o_date.where(o_date <= END, END)
chan_w_early, chan_w_late = np.array([.45,.18,.28,.09]), np.array([.62,.24,.08,.06])
sales_ch = ["Online","Mobile App","Retail Store","Marketplace"]
frac = ((o_date - START).days / len(days)).values
ch_p = chan_w_early[None,:]*(1-frac[:,None]) + chan_w_late[None,:]*frac[:,None]
ch_p /= ch_p.sum(1, keepdims=True)
o_chan = np.array([RNG.choice(sales_ch, p=p) for p in ch_p])

# campaign attribution
c_start, c_end = campaigns["start_date"].values, campaigns["end_date"].values
o_camp = np.full(N_ORD, None, dtype=object)
for i, d in enumerate(o_date.values):
    active = np.where((c_start <= d) & (d <= c_end))[0]
    if len(active) and RNG.random() < .42 and o_chan[i] != "Retail Store":
        w = np.array([conv_power[campaigns.channel[j]] * (campaigns.spend[j] ** .35) for j in active])
        o_camp[i] = campaigns.campaign_id[RNG.choice(active, p=w / w.sum())]
has_camp = pd.notna(o_camp)
disc = np.where(has_camp, RNG.choice([.05,.10,.15,.20,.25], N_ORD, p=[.2,.3,.25,.15,.10]),
                np.where(RNG.random(N_ORD) < .25, RNG.choice([.05,.10], N_ORD), 0.0))
status = RNG.choice(["Completed","Returned","Cancelled"], N_ORD, p=[.905,.055,.04])
orders = pd.DataFrame({
    "order_id": [f"O{i:06d}" for i in range(1, N_ORD+1)],
    "customer_id": customers.customer_id.values[o_cust],
    "order_date": o_date, "sales_channel": o_chan, "campaign_id": o_camp,
    "discount_pct": disc, "order_status": status,
    "payment_method": RNG.choice(["Card","UPI","COD","Wallet"], N_ORD, p=[.38,.34,.16,.12]),
}).sort_values("order_date", kind="stable").reset_index(drop=True)
orders["order_id"] = [f"O{i:06d}" for i in range(1, N_ORD+1)]

# ------------------------------------------------------------- order items
pop = RNG.dirichlet(np.ones(N_PROD) * .8)
n_items = 1 + RNG.poisson(.9, N_ORD).clip(0, 5)
rows = []
for oid, n in zip(orders.order_id, n_items):
    for p_ in RNG.choice(N_PROD, n, replace=False, p=pop):
        rows.append((oid, products.product_id[p_], int(1 + RNG.poisson(.25)),
                     round(products.unit_price[p_] * RNG.uniform(.97, 1.03), 2)))
items = pd.DataFrame(rows, columns=["order_id","product_id","quantity","unit_price"])
items.insert(0, "order_item_id", [f"OI{i:07d}" for i in range(1, len(items)+1)])

# ----------------------------------------------------------------- tickets
first_cat = items.assign(cat=items.product_id.map(products.set_index("product_id").category)).groupby("order_id").cat.first()
od = orders.merge(first_cat.rename("cat"), left_on="order_id", right_index=True)
p_ticket = .11 + .38*(od.order_status == "Returned") + .06*(od.cat == "Electronics") + .04*(od.sales_channel == "Marketplace")
t = od[RNG.random(len(od)) < p_ticket].copy()
t["ticket_category"] = np.where(t.order_status == "Returned", "Returns",
        RNG.choice(["Delivery","Product Defect","Billing","How-To"], len(t), p=[.38,.27,.2,.15]))
t["priority"] = RNG.choice(["Low","Medium","High","Critical"], len(t), p=[.3,.4,.22,.08])
base_h = t.priority.map({"Low":30,"Medium":20,"High":12,"Critical":6}).values
t["resolution_hours"] = np.round(base_h * RNG.lognormal(0, .7, len(t)) * np.where(t.ticket_category == "Delivery", 1.3, 1), 1)
t["created_date"] = t.order_date + pd.to_timedelta(RNG.integers(1, 12, len(t)), unit="D")
t["created_date"] = t.created_date.where(t.created_date <= END, END)
t["csat_score"] = np.clip(np.round(5 - .045*t.resolution_hours - (t.ticket_category=="Product Defect")*.5 + RNG.normal(0, .85, len(t))), 1, 5)
t["ticket_status"] = np.where(RNG.random(len(t)) < .03, "Open", "Closed")
t.loc[t.ticket_status == "Open", ["csat_score","resolution_hours"]] = np.nan
tickets = t[["customer_id","order_id","created_date","ticket_category","priority","resolution_hours","csat_score","ticket_status"]].reset_index(drop=True)
tickets.insert(0, "ticket_id", [f"T{i:06d}" for i in range(1, len(tickets)+1)])

# churn effect: poor CSAT (<=2) -> 55% of the customer's LATER orders vanish
bad = tickets[tickets.csat_score <= 2]
first_bad = bad.groupby("customer_id").created_date.min()
o2 = orders.merge(first_bad.rename("bad_date"), left_on="customer_id", right_index=True, how="left")
drop = (o2.bad_date.notna() & (o2.order_date > o2.bad_date) & (RNG.random(len(o2)) < .55)).values
dropped_ids = set(o2.order_id[drop])
orders = orders[~orders.order_id.isin(dropped_ids)].reset_index(drop=True)
items = items[~items.order_id.isin(dropped_ids)].reset_index(drop=True)
tickets = tickets[~tickets.order_id.isin(dropped_ids)].reset_index(drop=True)

conv = orders[orders.order_status == "Completed"].groupby("campaign_id").size()
campaigns["conversions"] = campaigns.campaign_id.map(conv).fillna(0).astype(int)

# ================================================= INJECT REAL-WORLD MESS
def messy_dates(s, frac=.04, fmt="%d-%m-%Y"):
    s = s.dt.strftime("%Y-%m-%d").astype(object)
    idx = RNG.choice(len(s), int(len(s)*frac), replace=False)
    s.iloc[idx] = pd.to_datetime(s.iloc[idx]).dt.strftime(fmt)
    return s

c = customers.copy()
c["signup_date"] = messy_dates(c.signup_date)
c["age"] = c["age"].astype(float)
c.loc[RNG.choice(N_CUST, 150, replace=False), "age"] = np.nan
c.loc[RNG.choice(N_CUST, 12, replace=False), "age"] = 999
gmap = {"Female":["Female","F","female"],"Male":["Male","M","male "],"Other":["Other","Other"]}
c["gender"] = c.gender.map(lambda g: RNG.choice(gmap[g]))
c["region"] = c.region.map(lambda r: RNG.choice([r, r.lower(), r.upper(), r + " "], p=[.9,.04,.03,.03]))
c = pd.concat([c, c.sample(60, random_state=1)]).sample(frac=1, random_state=2).reset_index(drop=True)
c.to_csv(OUT/"customers_raw.csv", index=False)

p = products.copy()
p["category"] = p.category.map(lambda x: RNG.choice([x, x.upper(), x.lower()], p=[.92,.04,.04]))
p.loc[RNG.choice(N_PROD, 2, replace=False), "unit_cost"] = np.nan
p.to_csv(OUT/"products_raw.csv", index=False)

o = orders.copy()
o["order_date"] = messy_dates(o.order_date)
o["sales_channel"] = o.sales_channel.map(lambda x: RNG.choice([x, x.lower(), x.upper(), x + " "], p=[.92,.03,.03,.02]))
o["order_status"] = o.order_status.map(lambda x: RNG.choice([x, x.lower()], p=[.96,.04]))
o.loc[RNG.choice(len(o), 18, replace=False), "customer_id"] = "C99999"
o = pd.concat([o, o.sample(85, random_state=3)]).sample(frac=1, random_state=4).reset_index(drop=True)
o.to_csv(OUT/"orders_raw.csv", index=False)

i = items.copy()
i.loc[RNG.choice(len(i), 22, replace=False), "quantity"] = -1
i.loc[RNG.choice(len(i), 15, replace=False), "quantity"] = 0
i.loc[RNG.choice(len(i), 30, replace=False), "unit_price"] = np.nan
i.loc[RNG.choice(len(i), 8, replace=False), "quantity"] = 250
i.to_csv(OUT/"order_items_raw.csv", index=False)

tk = tickets.copy()
tk["created_date"] = messy_dates(tk.created_date)
tk.loc[RNG.choice(len(tk), 20, replace=False), "csat_score"] = RNG.choice([0, 6, 9], 20)
tk.loc[RNG.choice(len(tk), 10, replace=False), "resolution_hours"] = -5.0
tk["priority"] = tk.priority.map(lambda x: RNG.choice([x, x.lower()], p=[.95,.05]))
tk.to_csv(OUT/"support_tickets_raw.csv", index=False)

cm = campaigns.copy()
cm["budget"] = cm.budget.map(lambda v: f"${v:,.2f}")
cm["spend"] = cm.spend.map(lambda v: f"${v:,.2f}")
cm.to_csv(OUT/"campaigns_raw.csv", index=False)

for n, d in {"customers":c,"products":p,"orders":o,"order_items":i,"support_tickets":tk,"campaigns":cm}.items():
    print(f"{n:16s}{len(d):>8,} rows")
