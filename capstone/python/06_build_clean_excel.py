"""06_build_clean_excel.py - builds NorthStar_Clean_Data.xlsx (cleaned tables + DQ log + formula-driven KPI summary)."""
import pandas as pd
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
ROOT = Path(__file__).resolve().parents[1]; C = ROOT/"data/clean"
F, FB = Font(name="Arial", size=10), Font(name="Arial", size=10, bold=True, color="FFFFFF")
HF = PatternFill("solid", start_color="1F4E79")
wb = Workbook(); ws0 = wb.active; ws0.title = "README"

def add_table(name, df, widths=None):
    ws = wb.create_sheet(name)
    ws.append(list(df.columns))
    for row in df.itertuples(index=False): ws.append([None if pd.isna(v) else v for v in row])
    for c in ws[1]: c.font, c.fill, c.alignment = FB, HF, Alignment(horizontal="center", vertical="center", wrap_text=True)
    for col in range(1, len(df.columns)+1):
        L = get_column_letter(col); ws.column_dimensions[L].width = min(max(len(str(df.columns[col-1]))+3, 12), 28)
    ws.freeze_panes = "A2"; ws.auto_filter.ref = ws.dimensions
    return ws

dq = pd.read_csv(ROOT/"docs/data_quality_log.csv")
tabs = {"Customers":"dim_customer","Products":"dim_product","Campaigns":"dim_campaign","Orders":"orders","Order_Items":"fact_order_items","Support_Tickets":"fact_support_tickets"}
add_table("DQ_Log", dq)
ws = wb["DQ_Log"]; ws.column_dimensions["B"].width = 18; ws.column_dimensions["C"].width = 55; ws.column_dimensions["E"].width = 55
for k, v in tabs.items(): add_table(k, pd.read_csv(C/f"{v}.csv"))
oi = wb["Order_Items"]; hdr = [c.value for c in oi[1]]
col = lambda n: get_column_letter(hdr.index(n)+1)
n = oi.max_row; rng = lambda name: f"Order_Items!${col(name)}$2:${col(name)}${n}"

ks = wb.create_sheet("KPI_Summary", 1)
ks["A1"] = "NorthStar Retail Co. - KPI Summary (live formulas on Order_Items; revenue = Completed orders only)"; ks["A1"].font = Font(name="Arial", size=12, bold=True)
heads = ["Year", "Date from", "Date to", "Net Revenue ($)", "Profit ($)", "Margin %", "Order lines", "Revenue YoY %"]
for i, h in enumerate(heads, 1):
    c = ks.cell(row=3, column=i, value=h); c.font, c.fill, c.alignment = FB, HF, Alignment(horizontal="center", wrap_text=True)
for r, y in enumerate([2023, 2024, 2025], start=4):
    ks.cell(r, 1, str(y)); ks.cell(r, 2, int(f"{y}0101")); ks.cell(r, 3, int(f"{y}1231"))
    crit = f'{rng("is_revenue")},1,{rng("date_key")},">="&B{r},{rng("date_key")},"<="&C{r}'
    ks.cell(r, 4, f'=SUMIFS({rng("net_revenue")},{crit})'); ks.cell(r, 5, f'=SUMIFS({rng("profit")},{crit})')
    ks.cell(r, 6, f"=IFERROR(E{r}/D{r},0)"); ks.cell(r, 7, f'=COUNTIFS({crit})')
    ks.cell(r, 8, f"=IFERROR(D{r}/D{r-1}-1,0)" if r > 4 else None)
ks.cell(7, 1, "Total"); ks.cell(7, 4, "=SUM(D4:D6)"); ks.cell(7, 5, "=SUM(E4:E6)"); ks.cell(7, 6, "=IFERROR(E7/D7,0)"); ks.cell(7, 7, "=SUM(G4:G6)")
for r in range(4, 8):
    for c in range(1, 9):
        cell = ks.cell(r, c); cell.font = Font(name="Arial", size=10, bold=(r == 7))
    for c in (2, 3): ks.cell(r, c).number_format = "0"
    for c in (4, 5): ks.cell(r, c).number_format = "$#,##0"
    ks.cell(r, 6).number_format = ks.cell(r, 8).number_format = "0.0%"; ks.cell(r, 7).number_format = "#,##0"
for L, w in zip("ABCDEFGH", [10, 12, 12, 16, 14, 11, 13, 14]): ks.column_dimensions[L].width = w
ks["A9"] = "Note: date_key is YYYYMMDD. Net revenue = quantity x price x (1 - discount) for Completed orders (is_revenue = 1)."; ks["A9"].font = Font(name="Arial", size=9, italic=True)

lines = ["NorthStar Retail Co. - CLEANED DATA WORKBOOK (fictional, synthetic data, 2023-2025)", "",
 "Sheets: KPI_Summary (formulas) | DQ_Log (23 quality checks and fixes) | Customers | Products | Campaigns | Orders | Order_Items | Support_Tickets", "",
 "Cleaning applied: duplicates removed; mixed date formats unified; region/gender/channel/status standardised; impossible ages and CSAT set blank;",
 "negative/zero/outlier quantities and orphan-customer orders moved to data/clean/_quarantine; missing prices and costs filled; $ text converted to numbers.",
 "Blank cells are real NULLs (unknown age, open-ticket CSAT) - not imputed on purpose.", "", "Rejected rows are NOT in this workbook; see the _quarantine folder in the project."]
for i, t in enumerate(lines, 1):
    ws0.cell(i, 1, t).font = Font(name="Arial", size=11 if i > 1 else 13, bold=(i == 1))
ws0.column_dimensions["A"].width = 140
out = ROOT/"NorthStar_Clean_Data.xlsx"; wb.save(out); print("saved", out)
