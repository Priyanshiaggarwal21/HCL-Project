"""Generate editable PBIP source. Requires Desktop to validate/render/export PBIX."""
import base64,json,hashlib,shutil
from pathlib import Path
R=Path(__file__).resolve().parents[1]; P=R/'powerbi'; D=P/'CampusLedger.Report'; S=P/'CampusLedger.SemanticModel'; base='https://developer.microsoft.com/json-schemas/fabric/item/report/'
def put(p,x): p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,indent=2),encoding='utf-8')
def schema(s): return {'$schema':base+s+'/schema.json'}
put(P/'CampusLedger.pbip',{'version':'1.0','artifacts':[{'report':{'path':'CampusLedger.Report'}}],'settings':{'enableAutoRecovery':True}})
put(D/'definition.pbir',{**schema('definitionProperties/2.0.0'),'version':'4.0','datasetReference':{'byPath':{'path':'../CampusLedger.SemanticModel'}}})
put(S/'definition.pbism',{'version':'1.0','settings':{}})
def table(name,file,fields,measures=[]):
    encoded=base64.b64encode((R/'data'/file).read_bytes()).decode(); types={'string':'type text','int64':'Int64.Type','dateTime':'type date'}
    cols=[{'name':n,'dataType':t,'sourceColumn':n,**({'formatString':'yyyy-MM-dd'} if t=='dateTime' else {}),'summarizeBy':'none'} for n,t in fields]
    m=['let',f'    Source = Csv.Document(Binary.FromText("{encoded}", BinaryEncoding.Base64), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),','    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),','    Typed = Table.TransformColumnTypes(Headers, {'+', '.join('{"'+n+'", '+types[t]+'}' for n,t in fields)+'}, "en-US")','in','    Typed']
    return {'name':name,'columns':cols,'measures':[{'name':n,'expression':expr,'formatString':fmt} for n,expr,fmt in measures],'partitions':[{'name':name,'mode':'import','source':{'type':'m','expression':m}}]}
measures=[('Net Spend','SUM(Expenses[net_amount])','₹#,0;[Red]-₹#,0'),('Gross Expenses','CALCULATE(SUM(Expenses[amount]), Expenses[kind] = "Expense")','₹#,0'),('Refunds','CALCULATE(SUM(Expenses[amount]), Expenses[kind] = "Refund")','₹#,0'),('Transactions','COUNTROWS(Expenses)','#,0'),('Monthly Budget','SUM(Budgets[budget])','₹#,0'),('Essential Spend','CALCULATE([Gross Expenses], KEEPFILTERS(Expenses[category] IN {"Housing","Utilities","Food","Transport","Health","Education"}))','₹#,0'),('Discretionary Spend','CALCULATE([Gross Expenses], KEEPFILTERS(Expenses[category] IN {"Shopping","Entertainment"}))','₹#,0'),('Budget Breaches','SUMX(VALUES(Budgets[month]), IF(CALCULATE([Net Spend], REMOVEFILTERS(Expenses[category]), REMOVEFILTERS(Expenses[payment])) > CALCULATE([Monthly Budget]), 1, 0))','0')]
expenses=table('Expenses','cleaned_expenses.csv',[(n,'int64' if n in ('amount','net_amount') else 'dateTime' if n=='date' else 'string') for n in ['transaction_id','date','category','merchant','amount','kind','payment','month','net_amount']],measures)
budgets=table('Budgets','budgets.csv',[('month','string'),('budget','int64')]);budgets['columns'][0]['isKey']=True
put(S/'model.bim',{'name':'CampusLedger','compatibilityLevel':1600,'model':{'culture':'en-US','defaultPowerBIDataSourceVersion':'powerBI_V3','tables':[expenses,budgets],'relationships':[{'name':'ExpenseMonth','fromTable':'Expenses','fromColumn':'month','toTable':'Budgets','toColumn':'month','fromCardinality':'many','toCardinality':'one','crossFilteringBehavior':'oneDirection'}]}})
def fsch(t,v):return schema('definition/'+t+'/'+v)
root=D/'definition'; shutil.rmtree(root,ignore_errors=True); page='ReportSection'+hashlib.sha256(b'overview').hexdigest()[:24]
put(root/'version.json',{**fsch('versionMetadata','1.0.0'),'version':'2.0.0'})
put(root/'report.json',{**fsch('report','2.0.0'),'themeCollection':{'baseTheme':{'name':'CY24SU10','reportVersionAtImport':'5.59','type':'SharedResources'}},'resourcePackages':[{'name':'SharedResources','type':'SharedResources','items':[{'name':'CY24SU10','path':'BaseThemes/CY24SU10.json','type':'BaseTheme'}]}]})
put(root/'pages/pages.json',{**fsch('pagesMetadata','1.0.0'),'pageOrder':[page],'activePageName':page})
pg=root/'pages'/page
put(pg/'page.json',{**fsch('page','2.1.0'),'name':page,'displayName':'Campus spending','displayOption':'FitToPage','height':720,'width':1280})
def field(t,n,measure=False,active=True): return {'field':{'Measure' if measure else 'Column':{'Expression':{'SourceRef':{'Entity':t}},'Property':n}},'queryRef':t+'.'+n,'nativeQueryRef':n,**({} if measure else {'active':active})}
def visual(name,typ,x,y,w,h,roles):
    vid=hashlib.sha256(name.encode()).hexdigest()[:20];order=len(list((pg/'visuals').glob('*')))*1000
    put(pg/'visuals'/vid/'visual.json',{**fsch('visualContainer','2.7.0'),'name':vid,'position':{'x':x,'y':y,'width':w,'height':h,'z':order,'tabOrder':order},'visual':{'visualType':typ,'query':{'queryState':{r:{'projections':p} for r,p in roles.items()}},'drillFilterOtherVisuals':True}})
for i,(t,n) in enumerate([('Budgets','month'),('Expenses','category'),('Expenses','payment')]):visual(n,'slicer',20+i*420,10,400,100,{'Values':[field(t,n)]})
for i,n in enumerate(['Net Spend','Gross Expenses','Refunds','Monthly Budget','Budget Breaches']):visual(n,'card',20+i*250,120,240,105,{'Values':[field('Expenses',n,True)]})
visual('Trend','lineChart',20,235,730,235,{'Category':[field('Budgets','month')],'Y':[field('Expenses','Net Spend',True),field('Expenses','Monthly Budget',True)]})
visual('Category','pieChart',760,235,500,235,{'Category':[field('Expenses','category')],'Y':[field('Expenses','Gross Expenses',True)]})
visual('Details','tableEx',20,480,1240,225,{'Values':[field('Expenses',n) for n in ['date','category','merchant','kind','payment','net_amount']]})
detail='ReportSection'+hashlib.sha256(b'category-drill').hexdigest()[:24]
put(root/'pages/pages.json',{**fsch('pagesMetadata','1.0.0'),'pageOrder':[page,detail],'activePageName':page})
pg=root/'pages'/detail
put(pg/'page.json',{**fsch('page','2.1.0'),'name':detail,'displayName':'Spending priorities','displayOption':'FitToPage','height':720,'width':1280})
visual('Drill category merchant','clusteredBarChart',20,230,1240,455,{'Category':[field('Expenses','category'),field('Expenses','merchant',active=False)],'Y':[field('Expenses','Gross Expenses',True)]})
visual('Drill month','slicer',20,10,600,100,{'Values':[field('Budgets','month')]})
visual('Drill payment','slicer',640,10,620,100,{'Values':[field('Expenses','payment')]})
visual('Essential','card',20,120,600,100,{'Values':[field('Expenses','Essential Spend',True)]})
visual('Discretionary','card',640,120,620,100,{'Values':[field('Expenses','Discretionary Spend',True)]})
(P/'DAX_measures.txt').write_text('\n\n'.join(n+' = '+expr for n,expr,fmt in measures),encoding='utf-8')
