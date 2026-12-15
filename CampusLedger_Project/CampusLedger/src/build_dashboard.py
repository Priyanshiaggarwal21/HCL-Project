import csv,json
from pathlib import Path
r=Path(__file__).resolve().parents[1]
with (r/'data/cleaned_expenses.csv').open() as f: rows=list(csv.DictReader(f))
for x in rows:
    for k in ['amount','net_amount']: x[k]=int(x[k])
with (r/'data/budgets.csv').open() as f: b=list(csv.DictReader(f))
for x in b:x['budget']=int(x['budget'])
(r/'index.html').write_text((r/'dashboard/template.html').read_text().replace('__ROWS__',json.dumps(rows).replace('<','\\u003c')).replace('__BUDGETS__',json.dumps(b)),encoding='utf-8')
