# Native verification to complete

The new Power BI source embeds the exact regenerated cleaned CSV and budget CSV. Run Refresh in Desktop and verify both report pages. Apply the included violet theme via View > Themes > Browse for themes. In DAX Query View, run `powerbi/Acceptance.dax`. Expected annual results from Python and reconciled SQL (not a claimed native DAX result):

| Gross | Refunds | Net | Budget | Breaches | Transactions | Essential | Discretionary |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 177060 | 3750 | 173310 | 183000 | 4 | 507 | 142890 | 33910 |

For monthly rows compare with `data/monthly_summary.csv`. Test selecting February 2024 (net 16,607; budget 14,500; breach 1), category/payment filters, and category-to-merchant drill-down. Save as CampusLedger.pbix in powerbi/ and reopen. Capture actual Desktop screenshots and save the result of the DAX query as evidence. These checks are pending for this dataset.

The SQL compatibility suite adapts the Oracle schema and queries for SQLite; it is not a PL/SQL execution. For actual Oracle testing use the native GitHub Actions workflow on push, or run `sql/run_all.sql` in SQL*Plus/SQLcl against a dedicated empty Oracle schema. The expected final success marker is `CAMPUSLEDGER_ORACLE_ALL_CHECKS_PASSED`. No permanent credentials are required by the disposable test setup. Do not execute against a shared/production schema.
