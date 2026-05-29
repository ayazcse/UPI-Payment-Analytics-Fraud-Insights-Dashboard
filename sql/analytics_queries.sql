-- QUERY 1: Detecting Velocity Spikes (Transactions by same user within 3 minutes)
WITH TimeDifferences AS (
    SELECT 
        transaction_id,
        user_id,
        user_name,
        timestamp,
        amount,
        merchant_name,
        LAG(timestamp) OVER (PARTITION BY user_id ORDER BY timestamp) AS previous_transaction_time,
        LAG(amount) OVER (PARTITION BY user_id ORDER BY timestamp) AS previous_transaction_amount
    FROM upi_transactions
    WHERE status = 'Success'
)
SELECT 
    transaction_id,
    user_id,
    user_name,
    timestamp,
    previous_transaction_time,
    amount,
    -- Calculate difference in seconds (SQLite specific syntax; use EXTRACT for Postgres/MySQL)
    (strftime('%s', timestamp) - strftime('%s', previous_transaction_time)) AS seconds_since_last_txn
FROM TimeDifferences
WHERE seconds_since_last_txn <= 180 AND amount > 40000
ORDER BY seconds_since_last_txn ASC;

-- QUERY 2: High-Risk Merchant Category Profiling
WITH CategoryMetrics AS (
    SELECT 
        merchant_category,
        COUNT(transaction_id) AS total_transactions,
        SUM(amount) AS total_volume_inr,
        SUM(CASE WHEN is_fraud = 1 THEN 1 ELSE 0 END) AS fraud_count,
        SUM(CASE WHEN is_fraud = 1 THEN amount ELSE 0 END) AS fraud_loss_inr
    FROM upi_transactions
    GROUP BY merchant_category
)
SELECT 
    merchant_category,
    total_transactions,
    total_volume_inr,
    fraud_count,
    fraud_loss_inr,
    ROUND((CAST(fraud_count AS REAL) / total_transactions) * 100, 2) AS fraud_incident_rate_pct,
    DENSE_RANK() OVER (ORDER BY fraud_loss_inr DESC) AS financial_loss_rank
FROM CategoryMetrics
ORDER BY financial_loss_rank;

-- QUERY 3: Temporal Analysis (Fraud Breakdown by Hour of Day)
SELECT 
    -- Extract hour from timestamp
    strftime('%H', timestamp) AS hour_of_day,
    COUNT(transaction_id) AS total_transactions,
    SUM(CASE WHEN is_fraud = 1 THEN 1 ELSE 0 END) AS fraud_transactions,
    ROUND((CAST(SUM(CASE WHEN is_fraud = 1 THEN 1 ELSE 0 END) AS REAL) / COUNT(transaction_id)) * 100, 2) AS fraud_rate_pct
FROM upi_transactions
GROUP BY hour_of_day
ORDER BY hour_of_day ASC;