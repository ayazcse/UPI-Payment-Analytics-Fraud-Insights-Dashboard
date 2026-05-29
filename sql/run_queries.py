import sqlite3
import pandas as pd

conn = sqlite3.connect("data/upi_analytics.db")

print("\n📊 --- EXECUTING QUERY 2: HIGH-RISK MERCHANTS --- 📊")
query = """
SELECT 
    merchant_category,
    COUNT(*) as tx_count,
    SUM(CASE WHEN is_fraud=1 THEN 1 ELSE 0 END) as fraud_count,
    ROUND((CAST(SUM(CASE WHEN is_fraud=1 THEN 1 ELSE 0 END) as REAL)/COUNT(*))*100, 2) as fraud_pct
FROM upi_transactions 
GROUP BY 1 
ORDER BY fraud_count DESC;
"""
df = pd.read_sql_query(query, conn)
print(df)
conn.close()