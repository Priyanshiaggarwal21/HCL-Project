-- Monthly reconciliation, category and payment analysis
SELECT * FROM v_monthly_summary ORDER BY month;
SELECT category,SUM(net_amount) net_spend,SUM(CASE WHEN kind='Refund' THEN amount ELSE 0 END) refunds
FROM v_expenses GROUP BY category ORDER BY net_spend DESC;
SELECT payment,COUNT(*) transaction_count,SUM(net_amount) net_spend FROM v_expenses GROUP BY payment ORDER BY net_spend DESC;
SELECT month,net_spend,SUM(net_spend) OVER (ORDER BY month) cumulative_spend FROM v_monthly_summary ORDER BY month;
SELECT COUNT(*) invalid_months FROM expenses WHERE month<>TO_CHAR(transaction_date,'YYYY-MM');
