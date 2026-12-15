"""Generate fictional student living-cost records. No real student data."""
import csv, random, calendar
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def write(name, rows):
    with (ROOT/'data'/name).open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
def generate():
    rng=random.Random(184); rows=[]; budgets=[]
    for m in range(1,13):
        month=f'2024-{m:02d}'; budgets.append(dict(month=month,budget=14500 if m<7 else 16000))
        def add(day,category,merchant,amount,kind='Expense',payment='UPI'):
            rows.append(dict(transaction_id=f'CL{len(rows)+1:04}',date=f'{month}-{day:02}',category=category,merchant=merchant,amount=amount,kind=kind,payment=payment))
        add(1,'Housing','Hostel accommodation',6000,payment='Bank transfer')
        add(5,'Utilities','Mobile recharge',rng.randint(250,500))
        for i in range(39):
            category,merchant,low,high=rng.choice([('Food','Campus canteen',60,250),('Food','Grocery shop',100,350),('Transport','Metro',35,130),('Transport','Bus',15,70),('Shopping','Stationery shop',90,500),('Health','Pharmacy',75,400),('Entertainment','Cinema',120,450),('Education','Bookstore',150,700),('Education','Printing centre',20,100)])
            add(rng.randint(1,calendar.monthrange(2024,m)[1]),category,merchant,rng.randint(low,high),payment=rng.choice(['UPI','Card','Cash']))
        add(calendar.monthrange(2024,m)[1],'Shopping','Stationery shop',150+m*25,'Refund','Card')
        if m in (2,7,10): add(21,'Education','Course materials',2700,payment='Card')
    rows[7]['category']=''; rows.append(rows[0].copy()); rows.append(dict(transaction_id='BAD1',date='2024-02-30',category='Food',merchant='Invalid date',amount=100,kind='Expense',payment='Cash')); rows.append(dict(transaction_id='BAD2',date='2024-04-12',category='Food',merchant='Invalid amount',amount=-100,kind='Expense',payment='Cash'))
    write('raw_expenses.csv',rows); write('budgets.csv',budgets)
if __name__=='__main__': generate()
