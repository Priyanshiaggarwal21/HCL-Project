import base64, csv, io, json, re, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
P=ROOT/'powerbi'
class PowerBISourceTests(unittest.TestCase):
    def test_model_data_matches_csv(self):
        model=json.loads((P/'CampusLedger.SemanticModel/model.bim').read_text())['model']
        for t,file in [('Expenses','cleaned_expenses.csv'),('Budgets','budgets.csv')]:
            table=next(x for x in model['tables'] if x['name']==t)
            m='\n'.join(table['partitions'][0]['source']['expression'])
            encoded=re.search(r'Binary.FromText\("([A-Za-z0-9+/=]+)"',m).group(1)
            self.assertEqual(base64.b64decode(encoded),(ROOT/'data'/file).read_bytes())
            self.assertEqual({x['sourceColumn'] for x in table['columns']},set(next(csv.reader(io.StringIO(base64.b64decode(encoded).decode())))))
    def test_visual_field_references(self):
        model=json.loads((P/'CampusLedger.SemanticModel/model.bim').read_text())['model']
        fields={t['name']:{'Column':{x['name'] for x in t['columns']},'Measure':{x['name'] for x in t.get('measures',[])}} for t in model['tables']}
        report=P/'CampusLedger.Report/definition'
        pages=json.loads((report/'pages/pages.json').read_text())['pageOrder']
        self.assertEqual(len(pages),2)
        visuals=[]
        for p in pages:
            folder=report/'pages'/p
            self.assertEqual(json.loads((folder/'page.json').read_text())['name'],p)
            for f in folder.glob('visuals/*/visual.json'):
                v=json.loads(f.read_text())['visual']; visuals.append(v['visualType'])
                for role in v['query']['queryState'].values():
                    for proj in role['projections']:
                        for kind,field in proj['field'].items():
                            self.assertIn(field['Property'],fields[field['Expression']['SourceRef']['Entity']][kind])
        self.assertEqual(visuals.count('slicer'),5)
        self.assertIn('pieChart',visuals); self.assertIn('lineChart',visuals); self.assertIn('clusteredBarChart',visuals)
    def test_all_json_parse(self):
        for f in P.rglob('*'):
            if f.suffix in {'.json','.bim','.pbip','.pbir','.pbism'}: json.loads(f.read_text())
