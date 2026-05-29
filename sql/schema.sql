-- ====================================================================
-- PROJECT: UPI Payment Analytics & Fraud Insights Dashboard
-- OBJECTIVE: Database Schema Setup
-- ====================================================================

-- 1. Clean up the database environment if the table already exists
DROP TABLE IF EXISTS upi_transactions;

-- 2. Create the core transactions table with optimized data types
CREATE TABLE upi_transactions (
    transaction_id VARCHAR(50) PRIMARY KEY,
    timestamp DATETIME NOT NULL,
    user_id VARCHAR(50) NOT NULL,
    user_name VARCHAR(100),
    merchant_id VARCHAR(50) NOT NULL,
    merchant_name VARCHAR(150),
    merchant_category VARCHAR(100),
    amount DECIMAL(10, 2) NOT NULL,
    status VARCHAR(20) NOT NULL,
    failure_reason VARCHAR(100),
    payment_app VARCHAR(50),
    sender_bank VARCHAR(100),
    receiver_bank VARCHAR(100),
    device_id VARCHAR(50),
    location VARCHAR(100),
    is_fraud INT DEFAULT 0,
    fraud_type VARCHAR(100)
);

-- 3. Create basic indexes to make our future analytical queries lightning fast
CREATE INDEX idx_timestamp ON upi_transactions(timestamp);
CREATE INDEX idx_is_fraud ON upi_transactions(is_fraud);