"""run_all.py - rebuilds the whole pipeline: raw data -> clean -> SQLite -> SQL results -> Power BI exports."""
import subprocess, sys
from pathlib import Path
here = Path(__file__).parent
for s in ["01_generate_raw_data.py","02_clean_data.py","03_load_sqlite.py","04_run_sql.py","05_export_powerbi.py"]:
    print(f"\n=== {s}"); subprocess.run([sys.executable, here/s], check=True)
