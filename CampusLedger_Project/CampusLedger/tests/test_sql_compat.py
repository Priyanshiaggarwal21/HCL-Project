"""Execute the supplied SQL on SQLite with explicit Oracle dialect adaptations.
Not a test of Oracle or PL/SQL. The native acceptance workflow remains required.
"""
import csv, re, sqlite3, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class SQLCompatibilityTests(unittest.TestCase):
    def setUp(self):
        self.db=sqlite3.connect(':memory:')
        self.addCleanup(self.db.close)
        self.db.execute('PRAGMA foreign_keys=ON')
        self.db.create_function('NVL',2,lambda x,y:y if x is None else x)
        self.db.create_function('TO_CHAR',2,lambda x,f:x[:7] if f=='YYYY-MM' else None)
        schema=(ROOT/'sql/01_schema.sql').read_text().replace('CREATE OR REPLACE VIEW','CREATE VIEW')
        self.db.executescript(schema)
        load=(ROOT/'sql/02_load.sql').read_text()
        load='\n'.join(x for x in load.splitlines() if not x.startswith(('WHENEVER ','SET ')))
        load=re.sub(r"\bDATE\s+'(\d{4}-\d{2}-\d{2})'",r"'\1'",load)
        self.db.executescript('BEGIN;\n'+load)
    def test_monthly_view(self):
        expected=[(r['month'],int(r['budget']),int(r['net_amount']),int(r['budget'])-int(r['net_amount']),r['status']) for r in csv.DictReader((ROOT/'data/monthly_summary.csv').read_text().splitlines())]
        self.assertEqual(self.db.execute('SELECT * FROM v_monthly_summary ORDER BY month').fetchall(),expected)
    def test_all_analysis_queries(self):
        sql='\n'.join(x for x in (ROOT/'sql/03_analysis.sql').read_text().splitlines() if not x.startswith('--'))
        monthly,categories,payments,cumulative,invalid=[self.db.execute(s).fetchall() for s in sql.split(';') if s.strip()]
        self.assertEqual(len(monthly),12)
        self.assertEqual(sum(r[1] for r in categories),173310)
        self.assertEqual(sum(r[2] for r in categories),3750)
        self.assertEqual(sum(r[1] for r in payments),507)
        self.assertEqual(sum(r[2] for r in payments),173310)
        self.assertEqual(cumulative[-1][2],173310)
        self.assertEqual(invalid,[(0,)])
    def test_constraints(self):
        for sql in ["INSERT INTO budgets VALUES ('2099-01',0)","INSERT INTO expenses VALUES ('X','2099-01-01','Other','Test',1,'Expense','Cash','2099-01')", "INSERT INTO expenses SELECT * FROM expenses LIMIT 1"]:
            with self.assertRaises(sqlite3.IntegrityError): self.db.execute(sql)
    def test_empty_equal_and_above_budget_view(self):
        self.db.execute("INSERT INTO budgets VALUES ('2099-01',100)")
        def status(): return self.db.execute("SELECT status FROM v_monthly_summary WHERE month='2099-01'").fetchone()[0]
        self.assertEqual(status(),'WITHIN')
        self.db.execute("INSERT INTO expenses VALUES ('X','2099-01-31','Other','Test',100,'Expense','Cash','2099-01')")
        self.assertEqual(status(),'WITHIN')
        self.db.execute("INSERT INTO expenses VALUES ('Y','2099-01-31','Other','Test',1,'Expense','Cash','2099-01')")
        self.assertEqual(status(),'BREACH')
