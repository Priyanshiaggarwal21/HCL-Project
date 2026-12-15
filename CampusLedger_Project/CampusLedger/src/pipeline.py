"""Validate, normalize and aggregate; all amounts are integer INR."""
import json, csv, sqlite3
from pathlib import Path
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data'
CATEGORIES={'Housing','Utilities','Food','Transport','Shopping','Health','Entertainment','Education','Uncategorised'}
PAYMENTS={'UPI','Card','Cash','Bank transfer'}
def clean(raw):
    df=raw.copy().fillna(''); df=df.apply(lambda col: col.astype(str).str.strip()); accepted=[]; rejected=[]; seen=set()
    for r in df.to_dict('records'):
        reason=None; date=pd.to_datetime(r['date'],format='%Y-%m-%d',errors='coerce'); amount=pd.to_numeric(r['amount'],errors='coerce')
        if not r['transaction_id']: reason='Missing ID'
        elif r['transaction_id'] in seen: reason='Duplicate ID'
        elif pd.isna(date) or date.strftime('%Y-%m-%d')!=r['date']: reason='Invalid date'
        elif pd.isna(amount) or not (0<amount<=10**9) or amount%1!=0: reason='Invalid amount'
        elif r['kind'] not in {'Expense','Refund'}: reason='Invalid transaction type'
        elif r['payment'] not in PAYMENTS: reason='Invalid payment'
        if reason: rejected.append({**r,'reason':reason}); continue
        seen.add(r['transaction_id']); r['category']=r['category'] if r['category'] in CATEGORIES else 'Uncategorised'; r['amount']=int(amount); r['month']=date.strftime('%Y-%m'); r['net_amount']=int(amount)*(1 if r['kind']=='Expense' else -1); accepted.append(r)
    return pd.DataFrame(accepted,columns=['transaction_id','date','category','merchant','amount','kind','payment','month','net_amount']),pd.DataFrame(rejected,columns=list(df.columns)+['reason'])
def summarize(exp,budgets):
    if budgets.month.duplicated().any() or (budgets.budget<=0).any() or not set(exp.month)<=set(budgets.month): raise ValueError('Invalid or missing monthly budget')
    m=budgets.merge(exp.groupby('month',as_index=False).net_amount.sum(),on='month',how='left').fillna({'net_amount':0}); m.net_amount=m.net_amount.astype(int); m['remaining']=m.budget-m.net_amount; m['status']=m.remaining.map(lambda x:'BREACH' if x<0 else 'WITHIN'); return m

def run():
    raw=pd.read_csv(DATA/'raw_expenses.csv',dtype=str,keep_default_na=False); exp,rejected=clean(raw); budgets=pd.read_csv(DATA/'budgets.csv'); monthly=summarize(exp,budgets)
    exp.to_csv(DATA/'cleaned_expenses.csv',index=False); rejected.to_csv(DATA/'rejected_rows.csv',index=False); monthly.to_csv(DATA/'monthly_summary.csv',index=False)
    category=exp.groupby('category',as_index=False).agg(net_amount=('net_amount','sum'),gross_expense=('net_amount',lambda s:s.clip(lower=0).sum()),refunds=('net_amount',lambda s:-s.clip(upper=0).sum())); category.to_csv(DATA/'category_summary.csv',index=False)
    with sqlite3.connect(':memory:') as db:
        exp.to_sql('expenses',db,index=False); budgets.to_sql('budgets',db,index=False); q=pd.read_sql_query('SELECT b.month,b.budget,COALESCE(SUM(e.net_amount),0) AS net_amount FROM budgets b LEFT JOIN expenses e ON e.month=b.month GROUP BY b.month,b.budget ORDER BY b.month',db); assert q.net_amount.tolist()==monthly.net_amount.tolist()
    report={'raw_rows':len(raw),'accepted_rows':len(exp),'rejected_rows':len(rejected),'rejection_reasons':rejected.reason.value_counts().to_dict(),'uncategorised_rows':int((exp.category=='Uncategorised').sum()),'gross_expenses':int(exp.net_amount.clip(lower=0).sum()),'refunds':int(-exp.net_amount.clip(upper=0).sum()),'net_spend':int(exp.net_amount.sum()),'budget':int(budgets.budget.sum()),'breach_months':monthly.loc[monthly.status=='BREACH','month'].tolist(),'sqlite_monthly_reconciliation':'PASS'}
    (DATA/'quality_report.json').write_text(json.dumps(report,indent=2)); return report
if __name__=='__main__': print(json.dumps(run(),indent=2))
