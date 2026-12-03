"""03_load_sqlite.py - builds northstar.db from sql/01_schema.sql and data/clean/*.csv, then runs integrity checks."""
import sqlite3, pandas as pd
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
DB = ROOT/"northstar.db"
DB.unlink(missing_ok=True)
con = sqlite3.connect(DB); con.execute("PRAGMA foreign_keys = ON")
con.executescript((ROOT/"sql/01_schema.sql").read_text())
for t in ["dim_date","dim_customer","dim_product","dim_campaign","orders","fact_order_items","fact_support_tickets"]:
    df = pd.read_csv(ROOT/f"data/clean/{t}.csv")
    cols = [r[1] for r in con.execute(f"PRAGMA table_info({t})")]
    df[cols].to_sql(t, con, if_exists="append", index=False)
    print(f"{t:22s}{con.execute(f'select count(*) from {t}').fetchone()[0]:>8,}")
print("FK violations:", con.execute("PRAGMA foreign_key_check").fetchall())
con.commit(); con.close()
