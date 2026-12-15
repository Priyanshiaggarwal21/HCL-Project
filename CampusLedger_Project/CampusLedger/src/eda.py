"""Reproducible, descriptive expense analytics from validated synthetic ledger."""
from pathlib import Path
import json
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1]

def run():
    d=ROOT/'data'; out=ROOT/'docs'/'analytics'; out.mkdir(parents=True,exist_ok=True)
    e=pd.read_csv(d/'cleaned_expenses.csv'); m=pd.read_csv(d/'monthly_summary.csv'); raw=pd.read_csv(d/'raw_expenses.csv',keep_default_na=False)
    q=json.loads((d/'quality_report.json').read_text())
    assert len(raw)==len(e)+q['rejected_rows'] and e.transaction_id.is_unique
    assert e.net_amount.sum()==m.net_amount.sum()==q['net_spend']
    e['gross']=e.amount.where(e.kind.eq('Expense'),0); e['refund']=e.amount.where(e.kind.eq('Refund'),0)
    payment=e.groupby('payment',as_index=False).agg(transactions=('transaction_id','size'),gross=('gross','sum'),refunds=('refund','sum'),net=('net_amount','sum'))
    payment.to_csv(out/'payment_summary.csv',index=False)
    merchant=e.groupby(['category','merchant'],as_index=False).agg(transactions=('transaction_id','size'),gross=('gross','sum'),refunds=('refund','sum'),net=('net_amount','sum'))
    merchant.to_csv(out/'merchant_summary.csv',index=False)
    m['utilisation_pct']=(100*m.net_amount/m.budget).round(2); m['overspend']=(-m.remaining).clip(lower=0)
    m.to_csv(out/'budget_utilisation.csv',index=False)
    quality=pd.DataFrame({'issue':['Duplicate transaction ID','Invalid date','Invalid amount','Blank/unknown category'], 'before':[q['rejection_reasons']['Duplicate ID'],q['rejection_reasons']['Invalid date'],q['rejection_reasons']['Invalid amount'],q['uncategorised_rows']], 'after':[int(e.transaction_id.duplicated().sum()),int(pd.to_datetime(e.date,format='%Y-%m-%d',errors='coerce').isna().sum()),int((e.amount<=0).sum()),int((~e.category.isin(['Housing','Utilities','Food','Transport','Shopping','Health','Entertainment','Education','Uncategorised'])).sum())]})
    quality.to_csv(out/'quality_comparison.csv',index=False)
    plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False})
    fig,ax=plt.subplots(figsize=(8,2.7)); y=range(len(quality)); ax.barh(list(y),quality.before,color='#BA6045',label='Raw issues'); ax.scatter(quality.after,list(y),color='#6943A5',zorder=3,label='Remaining invalid values'); ax.set_yticks(list(y),quality.issue); ax.invert_yaxis(); ax.set_xticks([0,1]); ax.set_xlim(-.08,1.25); ax.set_xlabel('Records'); ax.legend(frameon=False,loc='lower right'); fig.tight_layout(); fig.savefig(out/'quality.png',dpi=180); plt.close(fig)
    fig,ax=plt.subplots(figsize=(8,2.7)); p=payment.sort_values('net'); ax.barh(p.payment,p.net/1000,color='#6943A5'); ax.set_xlabel('Net spending (INR thousands)'); ax.grid(axis='x',alpha=.2); fig.tight_layout(); fig.savefig(out/'payment.png',dpi=180); plt.close(fig)
    fig,ax=plt.subplots(figsize=(8,2.7)); ax.bar(m.month.str[-2:],m.utilisation_pct,color=['#BA6045' if x>100 else '#6943A5' for x in m.utilisation_pct]); ax.axhline(100,color='#35254F',linestyle='--',label='Budget limit'); ax.set_ylim(0,max(125, m.utilisation_pct.max()*1.15)); ax.set_ylabel('Budget utilisation (%)'); ax.set_xlabel('Month of 2024'); ax.legend(frameon=False,loc='lower right'); fig.tight_layout(); fig.savefig(out/'utilisation.png',dpi=180); plt.close(fig)
    essential={'Housing','Utilities','Food','Transport','Health','Education'}
    e['priority']=e.category.map(lambda c:'Essential' if c in essential else 'Review' if c=='Uncategorised' else 'Discretionary')
    priority=e.groupby('priority',as_index=False).agg(gross=('gross','sum'),refunds=('refund','sum'),net=('net_amount','sum'),transactions=('transaction_id','size'))
    priority.to_csv(out/'priority_summary.csv',index=False)
    fig,ax=plt.subplots(figsize=(8,2.7)); ax.barh(priority.priority,priority.gross/1000,color=['#C47A37','#6943A5','#9993A7']); ax.set_xlabel('Gross expenses (INR thousands)'); ax.grid(axis='x',alpha=.2); fig.tight_layout(); fig.savefig(out/'priority.png',dpi=180); plt.close(fig)
    assert priority.net.sum()==q['net_spend']
    assert payment.net.sum()==merchant.net.sum()==m.net_amount.sum()
    assert payment.gross.sum()==q['gross_expenses'] and payment.refunds.sum()==q['refunds']
    return {'payment':payment,'merchant':merchant,'monthly':m,'quality':quality}

if __name__=='__main__':
    result=run(); print(result['payment'].to_string(index=False)); print('EDA reconciled to cleaned ledger.')
