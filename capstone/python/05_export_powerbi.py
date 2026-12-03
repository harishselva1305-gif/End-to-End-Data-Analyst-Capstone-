"""05_export_powerbi.py - writes the star-schema CSVs Power BI imports (data/powerbi/) incl. RFM segments from SQL view."""
import sqlite3, pandas as pd
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; OUT = ROOT/"data/powerbi"; OUT.mkdir(exist_ok=True)
con = sqlite3.connect(ROOT/"northstar.db")
con.executescript((ROOT/"sql/03_views.sql").read_text())
for t in ["dim_date","dim_product","dim_campaign","orders","fact_order_items","fact_support_tickets"]:
    pd.read_sql(f"select * from {t}", con).to_csv(OUT/f"{t}.csv", index=False)
cust = pd.read_sql("""select c.*, r.recency_days, r.frequency, r.monetary, r.profit as customer_profit, r.r_score, r.f_score, r.m_score,
                      coalesce(r.segment,'No Purchases') as rfm_segment
                      from dim_customer c left join v_customer_rfm r on r.customer_id=c.customer_id""", con)
cust.to_csv(OUT/"dim_customer.csv", index=False)
print("Power BI files:", sorted(p.name for p in OUT.glob("*.csv")))
