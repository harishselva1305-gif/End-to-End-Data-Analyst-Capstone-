"""04_run_sql.py - executes sql/02..07 in order against northstar.db; each '-- @query name' block is saved to sql/results/<name>.csv"""
import re, sqlite3, pandas as pd
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
con = sqlite3.connect(ROOT/"northstar.db")
con.executescript((ROOT/"sql/03_views.sql").read_text())
for f in sorted((ROOT/"sql").glob("0[2,4-7]_*.sql")):
    for block in re.split(r"^-- @query ", f.read_text(), flags=re.M)[1:]:
        name, _, body = block.partition("\n")
        df = pd.read_sql(body.strip().rstrip(";"), con)
        df.to_csv(ROOT/f"sql/results/{name.strip()}.csv", index=False)
        print(f"[{f.name}] {name.strip():38s}{len(df):>5} rows")
con.close()
