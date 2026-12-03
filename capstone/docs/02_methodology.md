# Methodology

## Pipeline
`01_generate_raw_data.py` -> `data/raw/*.csv` (messy) -> `02_clean_data.py` -> `data/clean/*.csv` + `docs/data_quality_log.csv` -> `03_load_sqlite.py` (`sql/01_schema.sql`, FK-checked) -> `04_run_sql.py` (sql 02-07 -> `sql/results/`) -> `05_export_powerbi.py` -> Power BI -> notebook `05_eda_and_statistics.ipynb`.

## Cleaning rules (23 logged checks, ~9,000 row-level fixes)
Duplicates dropped (60 customers, 85 orders); mixed date formats parsed (ISO and DD-MM-YYYY); categorical text standardised (region, gender, channel, status, priority, category); impossible values nulled, not guessed (age 999, CSAT 0/6/9, negative resolution hours); implausible quantities (<=0 or >50) and orphan-customer orders quarantined to `data/clean/_quarantine/`; missing unit_price filled from list price, missing unit_cost from category median margin; `$` text converted to numeric. Post-load SQL checks (`sql/02`) return 0 violations; revenue reconciles to within $0.50 of $5.11M (item-level rounding).

## Analysis choices
- Revenue recognised only on **Completed** orders. Returns are therefore excluded, not netted.
- Revenue/customer is right-skewed -> **non-parametric tests** (Kruskal-Wallis, Mann-Whitney); proportions use chi-square and logistic regression.
- Support-to-repurchase analysis uses only tickets with a complete 180-day follow-up window to avoid censoring bias; prior order count is a control.
- Marketing uses **last-touch** attribution stored on the order; ROI is profit-based and **not incremental** (no holdout available).
- Forecast = damped-trend multiplicative Holt-Winters; treated as directional (36 monthly points).

## Limitations
Synthetic data; findings demonstrate method. Observational data -> associations, not causal effects. Small campaign sample (30). No fixed costs or CAC by acquisition source. Customers with no purchases (854) are excluded from RFM.
