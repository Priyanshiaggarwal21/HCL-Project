import unittest, sys, csv, json
from pathlib import Path
from collections import defaultdict
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT/'src'))
from pipeline import clean,summarize
class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw=pd.read_csv(ROOT/'data/raw_expenses.csv',dtype=str,keep_default_na=False); cls.e,cls.bad=clean(cls.raw); cls.b=pd.read_csv(ROOT/'data/budgets.csv'); cls.m=summarize(cls.e,cls.b)
    def test_row_reconciliation(self): self.assertEqual(len(self.raw),len(self.e)+len(self.bad)); self.assertTrue(self.e.transaction_id.is_unique)
    def test_reasons(self): self.assertEqual(set(self.bad.reason),{'Duplicate ID','Invalid date','Invalid amount'})
    def test_uncategorised(self): self.assertEqual((self.e.category=='Uncategorised').sum(),1)
    def test_refunds(self): self.assertEqual(self.e[self.e.kind=='Refund'].net_amount.sum(),-3750)
    def test_month_end(self): self.assertEqual(self.e.loc[self.e.date=='2024-02-29','month'].unique().tolist(),['2024-02'])
    def test_manual_aggregation(self):
        totals=defaultdict(int); seen=set()
        for r in csv.DictReader((ROOT/'data/raw_expenses.csv').read_text().splitlines()):
            if r['transaction_id'].startswith('BAD') or r['transaction_id'] in seen: continue
            seen.add(r['transaction_id']); totals[r['date'][:7]]+=int(r['amount'])*(-1 if r['kind']=='Refund' else 1)
        self.assertEqual(dict(totals),dict(zip(self.m.month,self.m.net_amount)))
    def test_budget(self): self.assertEqual(self.m.status.tolist(),['BREACH' if x>y else 'WITHIN' for x,y in zip(self.m.net_amount,self.m.budget)])
    def test_equal_budget(self):
        e=pd.DataFrame({'month':['2024-01'],'net_amount':[100]}); b=pd.DataFrame({'month':['2024-01','2024-02'],'budget':[100,100]}); self.assertEqual(summarize(e,b).status.tolist(),['WITHIN','WITHIN']); self.assertEqual(summarize(e,b).net_amount.tolist(),[100,0])
    def test_missing_budget(self):
        with self.assertRaises(ValueError): summarize(self.e,self.b.iloc[1:])
    def test_saved_csv(self): self.assertEqual(pd.read_csv(ROOT/'data/cleaned_expenses.csv').net_amount.sum(),173310)
if __name__=='__main__': unittest.main()
