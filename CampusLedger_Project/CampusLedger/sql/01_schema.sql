-- Run once in an empty Oracle schema (SQL*Plus / SQLcl).
CREATE TABLE budgets (
  month CHAR(7) PRIMARY KEY,
  budget NUMBER(12,0) NOT NULL CHECK (budget > 0)
);
CREATE TABLE expenses (
  transaction_id VARCHAR2(20) PRIMARY KEY,
  transaction_date DATE NOT NULL,
  category VARCHAR2(40) NOT NULL,
  merchant VARCHAR2(80) NOT NULL,
  amount NUMBER(12,0) NOT NULL CHECK (amount > 0),
  kind VARCHAR2(10) NOT NULL CHECK (kind IN ('Expense','Refund')),
  payment VARCHAR2(30) NOT NULL,
  month CHAR(7) NOT NULL REFERENCES budgets(month)
);
CREATE INDEX ix_expenses_month ON expenses(month);
CREATE OR REPLACE VIEW v_expenses AS
SELECT e.*, CASE WHEN kind='Refund' THEN -amount ELSE amount END net_amount FROM expenses e;
CREATE OR REPLACE VIEW v_monthly_summary AS
SELECT b.month,b.budget,NVL(SUM(e.net_amount),0) net_spend,
       b.budget-NVL(SUM(e.net_amount),0) remaining,
       CASE WHEN NVL(SUM(e.net_amount),0)>b.budget THEN 'BREACH' ELSE 'WITHIN' END status
FROM budgets b LEFT JOIN v_expenses e ON e.month=b.month GROUP BY b.month,b.budget;
