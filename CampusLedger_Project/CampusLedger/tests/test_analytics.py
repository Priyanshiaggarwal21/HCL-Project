import unittest
from pathlib import Path
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]

class AnalyticsTests(unittest.TestCase):
    def test_payment_reconciliation(self):
        p=pd.read_csv(ROOT/'docs/analytics/payment_summary.csv')
        self.assertEqual((int(p.gross.sum()),int(p.refunds.sum()),int(p.net.sum()),int(p.transactions.sum())),(177060,3750,173310,507))
    def test_merchant_reconciliation(self):
        m=pd.read_csv(ROOT/'docs/analytics/merchant_summary.csv')
        self.assertEqual(int(m.net.sum()),173310)
        self.assertEqual(int(m.transactions.sum()),507)
        self.assertEqual(int(m.refunds.sum()),3750)
    def test_budget_utilisation(self):
        b=pd.read_csv(ROOT/'docs/analytics/budget_utilisation.csv')
        self.assertEqual(len(b),12)
        self.assertEqual(int(b.utilisation_pct.gt(100).sum()),4)
        self.assertEqual(int(b.overspend.max()),2107)
    def test_quality_export(self):
        q=pd.read_csv(ROOT/'docs/analytics/quality_comparison.csv')
        self.assertEqual(q.before.tolist(),[1,1,1,1])
        self.assertEqual(q.after.tolist(),[0,0,0,0])

    def test_priority_reconciliation(self):
        p=pd.read_csv(ROOT/'docs/analytics/priority_summary.csv').set_index('priority')
        self.assertEqual(int(p.gross.sum()),177060)
        self.assertEqual(int(p.net.sum()),173310)
        self.assertEqual(int(p.loc['Essential','gross']),142890)
        self.assertEqual(int(p.loc['Discretionary','gross']),33910)
