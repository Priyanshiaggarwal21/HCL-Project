SET SERVEROUTPUT ON
CREATE OR REPLACE PROCEDURE check_budget(p_month IN VARCHAR2,p_status OUT VARCHAR2) AS
  v_spend NUMBER; v_budget NUMBER;
BEGIN
  SELECT net_spend,budget INTO v_spend,v_budget FROM v_monthly_summary WHERE month=p_month;
  IF v_spend>v_budget THEN p_status:='BREACH'; ELSE p_status:='WITHIN'; END IF;
EXCEPTION WHEN NO_DATA_FOUND THEN p_status:='NO BUDGET';
END;
/
DECLARE s VARCHAR2(20);
BEGIN
  FOR r IN (SELECT * FROM v_monthly_summary ORDER BY month) LOOP
    check_budget(r.month,s);
    IF s<>r.status THEN RAISE_APPLICATION_ERROR(-20001,'Budget check mismatch: '||r.month); END IF;
    DBMS_OUTPUT.PUT_LINE(r.month||' | '||s||' | net '||r.net_spend||' | budget '||r.budget);
  END LOOP;
  check_budget('2099-01',s);
  IF s<>'NO BUDGET' THEN RAISE_APPLICATION_ERROR(-20002,'Missing budget check failed'); END IF;
END;
/
