import csv
from pathlib import Path
R=Path(__file__).resolve().parents[1]
def q(s): return "'"+s.replace("'","''")+"'"
with (R/'sql/02_load.sql').open('w') as f:
    f.write('-- Generated from cleaned CSV; run after schema creation.\nWHENEVER SQLERROR EXIT SQL.SQLCODE ROLLBACK\nSET DEFINE OFF\n')
    for b in csv.DictReader((R/'data/budgets.csv').open()): f.write(f"INSERT INTO budgets(month,budget) VALUES ({q(b['month'])},{int(b['budget'])});\n")
    for e in csv.DictReader((R/'data/cleaned_expenses.csv').open()):
        f.write('INSERT INTO expenses(transaction_id,transaction_date,category,merchant,amount,kind,payment,month) VALUES ('+','.join([q(e['transaction_id']),'DATE '+q(e['date']),q(e['category']),q(e['merchant']),str(int(e['amount'])),q(e['kind']),q(e['payment']),q(e['month'])])+');\n')
    f.write('COMMIT;\n')
