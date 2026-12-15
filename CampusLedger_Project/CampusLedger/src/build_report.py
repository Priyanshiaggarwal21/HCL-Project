"""Build report from current artifacts; no fabricated runtime verification."""
from pathlib import Path
import csv,json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader
from reportlab.platypus import Paragraph,Table,TableStyle
from reportlab.lib.styles import ParagraphStyle
R=Path(__file__).resolve().parents[1]; D=R/'docs'; A=D/'analytics'; q=json.loads((R/'data/quality_report.json').read_text()); W,H=A4
purple=colors.HexColor('#35254F'); accent=colors.HexColor('#6943A5'); muted=colors.HexColor('#635973'); pale=colors.HexColor('#F1EBF7'); ink=colors.HexColor('#272238')
# Regenerable ER diagram
fig,ax=plt.subplots(figsize=(9,2.5));ax.set_xlim(0,10);ax.set_ylim(0,3);ax.axis('off')
for x,title,lines in [(0.3,'BUDGETS',['PK month','budget (INR)']),(5.7,'EXPENSES',['PK transaction_id','FK month','date, category, merchant','amount, kind, payment'])]:
 ax.add_patch(FancyBboxPatch((x,.25),3.9,2.5,boxstyle='round,pad=.05',facecolor='#F1EBF7',edgecolor='#6943A5'));ax.text(x+.2,2.39,title,weight='bold',color='#35254F',fontsize=13)
 for i,line in enumerate(lines):ax.text(x+.2,1.94-i*.37,line,fontsize=10,color='#272238')
ax.annotate('',xy=(5.67,1.5),xytext=(4.25,1.5),arrowprops={'arrowstyle':'->','lw':1.8,'color':'#6943A5'});ax.text(4.4,1.7,'1 : many',fontsize=10,color='#35254F');fig.tight_layout();fig.savefig(D/'er-diagram.png',dpi=160);plt.close(fig)
# chart used in report
rows=list(csv.DictReader((R/'data/category_summary.csv').open())); rows.sort(key=lambda x:int(x['gross_expense']))
fig,ax=plt.subplots(figsize=(8.2,3.0));ax.barh([r['category'] for r in rows],[int(r['gross_expense'])/1000 for r in rows],color='#6943A5');ax.set_xlabel('Gross expenses (INR thousands)');ax.spines[['top','right']].set_visible(False);ax.grid(axis='x',alpha=.2);fig.tight_layout();fig.savefig(A/'categories.png',dpi=160);plt.close(fig)
C=canvas.Canvas(str(D/'HCL_CampusLedger_Technical_Report.pdf'),pagesize=A4); C.setTitle('CampusLedger - HCL Technical Report'); C.setAuthor('CampusLedger project documentation')
body=ParagraphStyle('body',fontName='Helvetica',fontSize=10.5,leading=15,textColor=ink,spaceAfter=8)
small=ParagraphStyle('small',fontName='Helvetica',fontSize=9,leading=12,textColor=muted)
head=ParagraphStyle('head',fontName='Helvetica-Bold',fontSize=10,leading=13,textColor=colors.white)
y=0; page=0

def p(s,style=body):
 global y
 para=Paragraph(s,style);_,h=para.wrap(W-88,1000);para.drawOn(C,44,y-h);y-=h+10

def h(s):
 global y
 C.setFillColor(accent);C.setFont('Helvetica-Bold',14);C.drawString(44,y-16,s);y-=26

def table(rows,widths):
 global y
 data=[[Paragraph(str(v),head if i==0 else small) for v in r] for i,r in enumerate(rows)];t=Table(data,colWidths=widths,hAlign='LEFT');t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),purple),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,pale]),('VALIGN',(0,0),(-1,-1),'TOP'),('BOTTOMPADDING',(0,0),(-1,-1),7),('TOPPADDING',(0,0),(-1,-1),7),('LINEBELOW',(0,0),(-1,0),.5,accent)]));_,hh=t.wrap(W-88,900);t.drawOn(C,44,y-hh);y-=hh+12

def img(path,maxh):
 global y
 im=ImageReader(str(path));iw,ih=im.getSize();scale=min((W-88)/iw,maxh/ih);ww,hh=iw*scale,ih*scale;C.drawImage(im,(W-ww)/2,y-hh,width=ww,height=hh,mask='auto');y-=hh+10

def start(title,sub):
 global y,page
 if page:C.showPage()
 page+=1;C.setFillColor(purple);C.rect(0,H-96,W,96,fill=1,stroke=0);C.setFillColor(colors.white);C.setFont('Helvetica-Bold',21);C.drawString(44,H-52,title);C.setFont('Helvetica',10);C.drawString(44,H-72,sub);C.setStrokeColor(accent);C.line(44,43,W-44,43);C.setFillColor(muted);C.setFont('Helvetica',8);C.drawString(44,29,'HCL project 09 | Synthetic 2024 student scenario | CampusLedger');C.drawRightString(W-44,29,str(page));y=H-120

start('CampusLedger','Technical report | Personal Expense Tracker and Budget Dashboard')
p('ABES / HCL Data Analyst Project 09. A student living-cost analytics scenario that turns a fictional expense ledger into validated data, monthly budget comparisons and interactive reporting.')
table([['Metric','Result'],['Valid transactions','507 (510 raw; 3 rejected)'],['Gross expenses','INR 177,060'],['Refunds / net spend','INR 3,750 / INR 173,310'],['Annual budget / unused amount','INR 183,000 / INR 9,690'],['Budget breach months','4 of 12'],['Data period','January–December 2024; synthetic, seed 184']],[210,297])
h('Executive summary');p('The pipeline validates identifiers, dates, amounts, types and payment modes, maps unknown categories to Uncategorised, and reconciles monthly spending with budgets. New student-specific analysis separates essential, discretionary and review costs. The offline dashboard is usable without a server.')
h('Scope and provenance');p('This is an adaptation of the shared Spendwise scaffold; the new dataset, spending-priority analysis, visuals and evidence are specific to CampusLedger. See PROVENANCE.md. It is not a claim of independent authorship. Confirm course permission for shared code.')
p('Native Power BI PBIX export and Oracle execution are pending; the report records the actual offline tests. GitHub repository: not yet published.',small)
start('01 | Problem & objectives','Decision support for a fictional student budget')
h('Problem statement');p('Small recurring payments and occasional course-related purchases can make student expenses hard to monitor. Mixed categories, duplicate rows, refunds and inconsistent dates undermine monthly totals. A reproducible pipeline helps identify overspending and trace the source transactions.')
h('Objectives');p('Validate and categorise expenses, preserve rejected rows, distinguish gross from net spend, reconcile each month against its budget, detect budget breaches in SQL/PLSQL, and display trends and category drill-down in Power BI. Extend analysis to essential/discretionary costs and budget pressure.')
h('Technology stack');table([['Layer','Implementation'],['Python','Pandas, standard library, Matplotlib, Jupyter'],['Relational data','Oracle SQL DDL, constraints, load statements, views and PL/SQL procedure'],['BI','Power BI PBIP / BIM / PBIR, DAX, Power Query M; theme supplied'],['Web','HTML, CSS, JavaScript; embedded validated data'],['Verification','unittest, SQLite dialect-adapted SQL, Chromium, GitHub Actions']],[135,372])
h('Workflow');p('Generate synthetic CSV → clean and quarantine → reconcile / EDA → generate Oracle SQL and semantic model → visual dashboards and evidence.')
start('02 | Dataset & quality','Reproducible inputs and validation results')
table([['File / field','Meaning'],['raw_expenses.csv','510 fictional expense/refund records'],['cleaned_expenses.csv','507 accepted records; month and signed net_amount derived'],['rejected_rows.csv','3 quarantined records with reason'],['budgets.csv','12 unique months, INR 14,500 (Jan–Jun) or 16,000 (Jul–Dec)'],['transaction_id, date','Unique identifier; strict ISO date'],['category, merchant','Spending classification and vendor label'],['amount, kind, payment','Positive integer INR; Expense/Refund; allowed payment method'],['month, net_amount','Derived date month; expense positive, refund negative']],[205,302])
p('Raw row reconciliation: 510 = 507 accepted + 3 rejected. One blank category is retained as Uncategorised. The dataset includes a leap-day refund on 29 February 2024. Duplicate ID, invalid date and invalid amount checks are exercised.')
img(A/'quality.png',175);p('Figure: observed quality issues before cleaning and remaining invalid values after normalisation.',small)
start('03 | KPI definitions & monthly results','All values in INR unless otherwise noted')
table([['KPI','Definition / calculation'],['Gross expenses','Sum of positive expense amounts'],['Refunds','Sum of positive refund amounts'],['Net spend','Gross expenses minus refunds'],['Budget','Sum of selected monthly limits'],['Budget breach','Month with net spend strictly above budget'],['Essential spend','Gross spend in Housing, Utilities, Food, Transport, Health, Education'],['Discretionary spend','Gross spend in Shopping and Entertainment; unknown categories reviewed separately']],[155,352])
monthly=list(csv.DictReader((R/'data/monthly_summary.csv').open()));table([['Month','Budget','Net spend','Remaining','Status']]+[[r['month'],f"{int(r['budget']):,}",f"{int(r['net_amount']):,}",f"{int(r['remaining']):,}",r['status']] for r in monthly],[93,99,105,105,105])
start('04 | Exploratory analytics','Spending distribution and budget utilisation')
img(A/'categories.png',210);p('Housing is the largest gross expense category (INR 72,000). Education adds INR 29,343, including occasional course-material purchases.',small)
img(A/'utilisation.png',183);p('Four breach months: January, February, July and October. February is the largest overrun (INR 2,107); annual underspend does not eliminate monthly cash-flow pressure.',small)
img(A/'priority.png',165);p('Essential gross costs are INR 142,890; discretionary costs INR 33,910; review INR 260. Classification is illustrative, not a universal rule.',small)
start('05 | SQL & semantic model','Relationship, calculations and verification boundary')
img(D/'er-diagram.png',175)
p('The month key links Budgets (one) to Expenses (many). The Oracle schema enforces positive amounts, unique IDs, valid transaction types and a monthly foreign key. v_expenses derives signed amounts; v_monthly_summary computes budget status.')
table([['File','Purpose'],['01_schema.sql','Tables, primary/foreign keys, index and analytical views'],['02_load.sql','Generated inserts for all accepted records and budgets'],['03_analysis.sql','Monthly, category, payment and cumulative spending queries'],['04_budget_check.sql','CHECK_BUDGET procedure; missing, within and breach status'],['05_verify.sql / run_all.sql','Expected annual / monthly results and boundary cases']],[170,337])
p('SQLite executed dialect-adapted SQL with monthly reconciliation and constraint checks. The Oracle PL/SQL code is prepared but has not been executed in a native Oracle engine. A GitHub Actions workflow is included for real Oracle verification.')
h('Power BI semantic model');p('Two imported tables embed the regenerated CSVs. Eight DAX measures and two report pages provide KPI cards, month/category/payment slicers, trend line, category pie, transaction detail and category-to-merchant drill-down. The new source passed JSON and field-binding checks; native refresh and PBIX export are pending.')
start('06 | Dashboard demonstration','Actual Chromium screenshot of the separate web dashboard')
img(D/'dashboard-overview.png',520);p('The offline dashboard shows the new dataset, violet visual identity, trend, category analysis, budget pressure, spending priorities and transaction details. Filters and CSV export were exercised in Chromium.',small)
p('This is a web dashboard screenshot, not a Power BI screenshot. The editable Power BI report and theme are supplied separately; native screenshots must be captured after opening and refreshing the new PBIP.',small)
start('07 | Results & submission','Evidence, limitations and recommendations')
table([['Verification','Result'],['Python / SQL compatibility / PBIP structure','25/25 automated checks passed'],['Monthly totals and boundary cases','Passed in Python and SQLite-adapted SQL'],['Executed notebook','Completed with no execution error'],['Chromium dashboard','Passed filters, reset, export and transaction count'],['Power BI native DAX / drill-down / PBIX','Pending for CampusLedger; old PBIX intentionally excluded'],['Native Oracle SQL / PL/SQL','Pending; workflow supplied'],['GitHub publication','Pending; user to supply actual repository URL']],[225,282])
h('Recommendations');p('Reserve funds for course materials in high-spend months; examine accommodation and recurring costs before smaller discretionary purchases; track refunds separately; review uncategorised transactions before applying priority rules.')
h('Conclusion');p('The new fictional ledger, Python processing, reconciliation, analytical exports and offline dashboard are reproducible. Before submission, complete native Power BI export and the required runtime checks, verify course acceptance of the shared scaffold, and add the actual GitHub URL. No unsupported native verification is claimed.')
p('Project artifacts: README.md, PROVENANCE.md, SUBMISSION_CHECKLIST.md, docs/native-verification.md, docs/test-results.txt and docs/browser-test-results.txt.',small)
C.save()
