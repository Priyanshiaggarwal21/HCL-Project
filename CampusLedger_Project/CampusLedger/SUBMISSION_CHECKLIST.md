# ABES Project 09 acceptance checklist

| Requirement from project list | Evidence | Status |
|---|---|---|
| Problem statement / KPI definitions | README and technical report | Included |
| ER or star-schema diagram | Technical report and docs/er-diagram.png | Included |
| Python cleaning script/notebook | src/pipeline.py, notebooks/CampusLedger_EDA.ipynb | Tested |
| Oracle DDL, load, queries, views | sql/01..03 and run_all.sql | Included; SQLite-adapted checks passed |
| PL/SQL flags budget breaches | sql/04_budget_check.sql, sql/05_verify.sql | Code included; native execution pending |
| Power BI pie and monthly trend | powerbi/CampusLedger.Report | Source included; native refresh pending |
| Power BI .pbix, slicers and drill-down | PBIP and Acceptance.dax | Export and native checks pending |
| Reconcile monthly totals | data/monthly_summary.csv and tests | Passed |
| Uncategorised, refunds, month-end boundaries | tests/test_pipeline.py | Passed |
| Quality report | data/quality_report.json and charts | Included |
| Insights summary | docs/project-report.md | Included |
| README | README.md | Included |
| GitHub repository | Actual URL not yet provided | Pending user publication |
| Demo video | docs/dashboard-demo.mp4 | Web dashboard walkthrough included |

A native Oracle or Power BI pass must be supported by actual runtime evidence, not the earlier Spendwise run. Confirm whether shared implementation is permitted by your instructor and acknowledge its provenance.
