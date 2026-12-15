SET SERVEROUTPUT ON
DECLARE
  n NUMBER; v_status VARCHAR2(20);
  PROCEDURE eq(actual NUMBER, expected NUMBER, label VARCHAR2) IS
  BEGIN
    IF actual IS NULL OR actual<>expected THEN
      RAISE_APPLICATION_ERROR(-20010,label||' mismatch: '||actual||' expected '||expected);
    END IF;
    DBMS_OUTPUT.PUT_LINE('PASS: '||label||' = '||actual);
  END;
  PROCEDURE month_check(m VARCHAR2, spend NUMBER, lim NUMBER, expected VARCHAR2) IS
    a NUMBER; b NUMBER; s VARCHAR2(20);
  BEGIN
    SELECT net_spend,budget INTO a,b FROM v_monthly_summary WHERE month=m;
    eq(a,spend,m||' net'); eq(b,lim,m||' budget');
    check_budget(m,s);
    IF s IS NULL OR s<>expected THEN RAISE_APPLICATION_ERROR(-20011,m||' status mismatch'); END IF;
    DBMS_OUTPUT.PUT_LINE('PASS: '||m||' PL/SQL '||s);
  END;
BEGIN
  SELECT COUNT(*) INTO n FROM user_errors WHERE name='CHECK_BUDGET'; eq(n,0,'Procedure compilation errors');
  SELECT COUNT(*) INTO n FROM expenses; eq(n,507,'Transactions');
  SELECT COUNT(*) INTO n FROM budgets; eq(n,12,'Budget months');
  SELECT COUNT(*) INTO n FROM expenses WHERE month<>TO_CHAR(transaction_date,'YYYY-MM'); eq(n,0,'Invalid derived months');
  SELECT COUNT(*) INTO n FROM expenses WHERE category='Uncategorised'; eq(n,1,'Uncategorised');
  SELECT SUM(amount) INTO n FROM expenses WHERE kind='Refund'; eq(n,3750,'Refund amount');
  SELECT COUNT(*) INTO n FROM expenses WHERE kind='Refund'; eq(n,12,'Refund count');
  SELECT SUM(amount) INTO n FROM expenses WHERE kind='Expense'; eq(n,177060,'Gross');
  SELECT SUM(net_amount) INTO n FROM v_expenses; eq(n,173310,'Net');
  SELECT SUM(budget) INTO n FROM budgets; eq(n,183000,'Annual budget');
  SELECT COUNT(*) INTO n FROM v_monthly_summary WHERE status='BREACH'; eq(n,4,'Breaches');
  month_check('2024-01',14519,14500,'BREACH');
  month_check('2024-02',16607,14500,'BREACH');
  month_check('2024-03',12299,14500,'WITHIN');
  month_check('2024-04',13523,14500,'WITHIN');
  month_check('2024-05',12555,14500,'WITHIN');
  month_check('2024-06',14433,14500,'WITHIN');
  month_check('2024-07',17339,16000,'BREACH');
  month_check('2024-08',13889,16000,'WITHIN');
  month_check('2024-09',14014,16000,'WITHIN');
  month_check('2024-10',16359,16000,'BREACH');
  month_check('2024-11',13670,16000,'WITHIN');
  month_check('2024-12',14103,16000,'WITHIN');
  check_budget('2099-01',v_status);
  IF v_status IS NULL OR v_status<>'NO BUDGET' THEN RAISE_APPLICATION_ERROR(-20012,'Missing month failed'); END IF;
  SAVEPOINT edge_cases;
  INSERT INTO budgets VALUES ('2099-01',100);
  check_budget('2099-01',v_status);
  IF v_status IS NULL OR v_status<>'WITHIN' THEN RAISE_APPLICATION_ERROR(-20013,'Empty month failed'); END IF;
  INSERT INTO expenses VALUES ('EDGE1',DATE '2099-01-31','Uncategorised','Test',100,'Expense','Cash','2099-01');
  check_budget('2099-01',v_status);
  IF v_status IS NULL OR v_status<>'WITHIN' THEN RAISE_APPLICATION_ERROR(-20014,'Equality failed'); END IF;
  INSERT INTO expenses VALUES ('EDGE2',DATE '2099-01-31','Uncategorised','Test',1,'Expense','Cash','2099-01');
  check_budget('2099-01',v_status);
  IF v_status IS NULL OR v_status<>'BREACH' THEN RAISE_APPLICATION_ERROR(-20015,'Above limit failed'); END IF;
  ROLLBACK TO edge_cases;
  DBMS_OUTPUT.PUT_LINE('PASS: Missing, empty, equal and above-budget edge cases');
  DBMS_OUTPUT.PUT_LINE('CAMPUSLEDGER_ORACLE_ALL_CHECKS_PASSED');
END;
/
