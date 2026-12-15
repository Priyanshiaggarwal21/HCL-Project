# CampusLedger | Student Expense Analytics

A student living-cost scenario for ABES/HCL Data Analyst Project 09: Personal Expense Tracker and Budget Dashboard. This is an adaptation of the earlier Spendwise project scaffold, with a newly generated fictional dataset, student-specific merchants and spending classifications, additional analytical measures and views, and a violet visual identity. Shared implementation is acknowledged in [PROVENANCE.md](PROVENANCE.md). Check course rules on code reuse before individual submission.

## Open the project

- Open `index.html` in any modern browser for the offline interactive dashboard. No installation is required.
- Open `powerbi/CampusLedger.pbip` in Power BI Desktop, click Refresh, apply `powerbi/CampusLedger-theme.json` via View > Themes > Browse for themes, then check both pages and run `powerbi/Acceptance.dax`. Save as `powerbi/CampusLedger.pbix`. **The new native PBIX must be exported in Desktop; it is not included in this archive.**
- Oracle SQL scripts are supplied in `sql/`. The GitHub Actions native Oracle workflow can run after push. Local Docker is optional, not a course requirement. Native Oracle execution has not been verified here.

## Problem

A fictional student needs to understand spending across campus living expenses, distinguish essential and discretionary costs, account for refunds, and identify monthly budget overruns. The pipeline rejects invalid and duplicate transactions and preserves an explicit uncategorised bucket.

## Results from the synthetic 2024 dataset

| KPI | Value |
|---|---:|
| Raw records | 510 |
| Valid transactions | 507 |
| Rejected records | 3 |
| Gross expenses | INR 177,060 |
| Refunds | INR 3,750 |
| Net spending | INR 173,310 |
| Annual budget | INR 183,000 |
| Budget breach months | 4 |
| Essential gross spend | INR 142,890 |
| Discretionary gross spend | INR 33,910 |
| Uncategorised gross spend (review) | INR 260 |

Budget status is based on all transactions within the selected month; category and payment selections narrow expense metrics, not the full monthly budget comparison. Essential/discretionary classifications are illustrative category rules, not universal definitions. All data is fictional, generated locally with seed 184, not an actual student's financial records.

## Repository map

- `data/` raw, cleaned, rejected and aggregate CSVs, budgets and JSON quality report
- `src/` deterministic generation, cleaning, analysis and build scripts
- `sql/` Oracle DDL, data loads, views, analytical queries, PL/SQL procedure and verification script
- `powerbi/` editable PBIP report and semantic model, theme and DAX checks
- `dashboard/`, `index.html` offline dashboard source and generated page
- `notebooks/` executed EDA notebook
- `docs/` technical report, charts, screenshots, demo video and verification evidence
- `tests/` automated Python, SQLite-compatible SQL, PBIP structural and browser tests
- `.github/workflows/` CI and native Oracle acceptance workflow

## Reproduce

Python 3.11+ recommended. Run from project root:

```bash
python -m pip install -r requirements-analysis.txt
python src/generate_data.py
python src/pipeline.py
python src/eda.py
python src/build_sql.py
python src/build_oracle_verify.py
python src/build_dashboard.py
python src/build_powerbi.py
python -m unittest discover -s tests -v
```

Optional browser checks: `python -m pip install playwright`, `python -m playwright install chromium`, then `python tests/browser_check.py`. Set `CHROMIUM_PATH` if using an existing Chromium executable.

## Verification status

25/25 automated tests passed; the new dashboard was tested in headless Chromium, including filters, CSV export and reset. SQLite reconciliation and dialect-adapted SQL checks passed. PBIP embedded CSV bytes, JSON parsing and field bindings passed offline structural checks. Native Power BI refresh, DAX execution, drill-down and PBIX export for this dataset are **pending**. Native Oracle SQL/PLSQL execution is **pending**. No old Spendwise PBIX, screenshots, demo or native verification results are reused as evidence.

## Publish

After Power BI Desktop export, create an empty repository in your own GitHub account and run these from the CampusLedger folder (replace the remote with your actual URL):

```bash
git init
git add .
git commit -m "Add CampusLedger student expense analytics"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git
git push -u origin main
```

Then check GitHub Actions and insert the real repository URL in the submission report. Do not claim independent authorship or use a second submission if your course forbids shared code; ask the instructor when uncertain.
