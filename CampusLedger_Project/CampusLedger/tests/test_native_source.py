"""Offline structural checks only; not an Oracle or Power BI engine test."""
import base64,csv,json,re,unittest
from pathlib import Path
R=Path(__file__).resolve().parents[1]
class NativeSource(unittest.TestCase):
    def test_embedded_csv(self):
        m=json.loads((R/'powerbi/CampusLedger.SemanticModel/model.bim').read_text())['model']
        for t,f in zip(m['tables'],['cleaned_expenses.csv','budgets.csv']):
            expression='\n'.join(t['partitions'][0]['source']['expression'])
            encoded=re.search(r'Binary.FromText\("([A-Za-z0-9+/=]+)"',expression).group(1)
            self.assertEqual(base64.b64decode(encoded),(R/'data'/f).read_bytes())
    def test_visual_fields(self):
        m=json.loads((R/'powerbi/CampusLedger.SemanticModel/model.bim').read_text())['model']
        valid={t['name']:{'Column':{c['name'] for c in t['columns']},'Measure':{x['name'] for x in t['measures']}} for t in m['tables']}
        root=R/'powerbi/CampusLedger.Report/definition/pages'; pages=json.loads((root/'pages.json').read_text())
        self.assertEqual(len(pages['pageOrder']),2)
        drill=False
        for p in pages['pageOrder']:
            self.assertEqual(json.loads((root/p/'page.json').read_text())['name'],p)
            for f in (root/p/'visuals').glob('*/visual.json'):
                v=json.loads(f.read_text()); self.assertEqual(v['name'],f.parent.name)
                for role,state in v['visual']['query']['queryState'].items():
                    if role=='Category' and len(state['projections'])>1: drill=True
                    for proj in state['projections']:
                        k,field=next(iter(proj['field'].items())); t=field['Expression']['SourceRef']['Entity']; self.assertIn(field['Property'],valid[t][k])
        self.assertTrue(drill)
    def test_sql_bundle(self):
        full=(R/'sql/run_all.sql').read_text()
        for f in ['01_schema.sql','02_load.sql','03_analysis.sql','04_budget_check.sql','05_verify.sql']:
            self.assertIn((R/'sql'/f).read_text(),full)
        self.assertEqual(full.count('INSERT INTO expenses(transaction_id,'),507)
        self.assertIn('CAMPUSLEDGER_ORACLE_ALL_CHECKS_PASSED',full)
        for row in csv.DictReader((R/'data/monthly_summary.csv').read_text().splitlines()):
            self.assertIn(f"month_check('{row['month']}',{row['net_amount']},{row['budget']},'{row['status']}');",full)
