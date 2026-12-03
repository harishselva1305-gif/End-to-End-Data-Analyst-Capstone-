# End-to-End Data Analyst Capstone: Multi-Channel Business Insights

**Fictional company:** NorthStar Retail Co. (sales, customers, products, campaigns, support) | **Period:** 2023-2025 | **Data:** synthetic, seeded, reproducible

## Business problem
Leadership needs an evidence-based dashboard to decide where to invest, which marketing to cut, how to treat discounts, and how to retain valuable customers.

## Headline results
- $5.11M revenue, $1.49M profit (29.2% margin); 2025 revenue -10.5% as new-customer sign-ups fell 83%.
- Top 20% of customers = 52% of revenue; 499 At Risk customers hold $589k of lifetime revenue.
- Email ROI +248%; Paid Social and Display lose about 40% of profit per dollar.
- Discounts add no basket size but cut profit per order from $66 to $14 at 21-25% off.
- 48h+ support resolutions drop CSAT to 2.0 and repurchase falls 17 points.

## Skills demonstrated
Data cleaning and quality logging (Python/pandas, Power Query) | SQL: star schema, joins, CTEs, window functions (LAG, NTILE, RANK, running totals), views, cohort and RFM analysis | Python: EDA, hypothesis tests, logistic regression, forecasting | Power BI: star model, DAX time intelligence, drill-through, dynamic titles | Executive storytelling.

## Folder structure
```
capstone/
  README.md
  NorthStar_Executive_Report.docx   <- executive summary, methodology, recommendations
  northstar.db                      <- SQLite database (built by pipeline)
  data/raw/        messy source CSVs
  data/clean/      cleaned CSVs (+ _quarantine/ rejected rows)
  data/powerbi/    star-schema CSVs for Power BI
  python/          01 generate -> 02 clean -> 03 load -> 04 run SQL -> 05 export; run_all.py
  sql/             01_schema, 02_quality_checks, 03_views, 04-07 analysis; results/ = query outputs
  notebooks/       05_eda_and_statistics.ipynb (executed)
  powerbi/         theme, Power Query M, DAX measures, 03_build_guide.md (pages, model, drill-through)
  docs/            business questions + data dictionary, methodology, data_quality_log.csv, report source
  images/          charts used in the notebook and report
```

## How to reproduce
```bash
pip install pandas numpy scipy statsmodels matplotlib seaborn nbformat nbconvert ipykernel
python python/run_all.py                         # regenerates data, database, SQL results, Power BI CSVs
jupyter nbconvert --to notebook --execute --inplace notebooks/05_eda_and_statistics.ipynb
```
Then follow `powerbi/03_build_guide.md` to assemble the dashboard in Power BI Desktop. For MySQL: create a database, run `sql/01_schema.sql`, import `data/clean/*.csv` (Workbench Table Data Import Wizard), then run `sql/03`-`07` (change `/` to `DIV` in the cohort query).

## Notes
- The `.pbix` file must be authored in Power BI Desktop; everything needed (data, M, DAX, theme, layout) is provided.
- Findings are associations from synthetic observational data.
