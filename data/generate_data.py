import os
import random
from datetime import datetime, timedelta
import numpy as np
import pandas as pd
from faker import Faker

# Initialize Faker and set seed for reproducibility
fake = Faker("en_IN")  # Generates Indian-context names/data if needed
random.seed(42)
np.random.seed(42)

print("🚀 Starting synthetic UPI dataset generation (80,000+ rows)...")

# --- CONFIGURATION & CONSTANTS ---
NUM_ROWS = 85000
START_DATE = datetime(2026, 1, 1)
END_DATE = datetime(2026, 5, 25)

MERCHANT_CATEGORIES = {
    "P2P (Peer-to-Peer)": 0.40,
    "Groceries & Retail": 0.25,
    "Food & Dining": 0.15,
    "Electronics": 0.08,
    "Travel & Hospitality": 0.05,
    "Crypto Wallet Top-up": 0.03,
    "Online Gaming & Betting": 0.04,
}

PAYMENT_APPS = ["PhonePe", "GooglePay", "Paytm", "BHIM", "CredPay"]
BANKS = [
    "State Bank of India",
    "HDFC Bank",
    "ICICI Bank",
    "Axis Bank",
    "Punjab National Bank",
]
STATUS_CHOICES = ["Success", "Success", "Success", "Failed", "Success"]
FAILURE_REASONS = [
    "Insufficient Balance",
    "Incorrect UPI PIN",
    "Bank Server Down",
    "Network Timeout",
]

# Generate a pool of unique Users and Merchants
num_unique_users = 5000
num_unique_merchants = 800

user_pool = [
    {"user_id": f"USR{100000 + i}", "user_name": fake.name()}
    for i in range(num_unique_users)
]
merchant_pool = [
    {
        "merchant_id": f"MER{200000 + i}",
        "merchant_name": fake.company(),
        "category": np.random.choice(
            list(MERCHANT_CATEGORIES.keys()), p=list(MERCHANT_CATEGORIES.values())
        ),
    }
    for i in range(num_unique_merchants)
]

# --- DATA GENERATION LOOP ---
data = []

for i in range(NUM_ROWS):
    # Base transaction parameters
    tx_id = f"TXN{100000000000 + i}"

    # Pick random user and payment details
    user = random.choice(user_pool)
    merchant = random.choice(merchant_pool)

    # Generate a random timestamp within our range
    time_delta_seconds = random.randint(0, int((END_DATE - START_DATE).total_seconds()))
    timestamp = START_DATE + timedelta(seconds=time_delta_seconds)

    # Standard transactional amounts (Log-normal distribution to look realistic)
    # Most transactions are small (₹50 - ₹500), few are large.
    amount = round(float(np.random.lognormal(mean=5.5, sigma=1.2)) + 10, 2)
    amount = min(amount, 100000)  # UPI cap limit per transaction typically

    status = np.random.choice(STATUS_CHOICES)
    failure_reason = np.random.choice(FAILURE_REASONS) if status == "Failed" else "None"

    app = random.choice(PAYMENT_APPS)
    sender_bank = random.choice(BANKS)
    receiver_bank = random.choice(BANKS)

    device_id = f"DEV{random.randint(10000, 99999)}"
    location = fake.city()

    # Default labels
    is_fraud = 0
    fraud_type = "None"

    # --- INJECTING FRAUD PATTERNS (The Fun Part) ---

    # Pattern 1: Late-Night High Value Spikes (1 AM to 4 AM, Amount > ₹45,000)
    if timestamp.hour in [1, 2, 3, 4] and random.random() < 0.05:
        amount = round(random.uniform(45000, 95000), 2)
        status = "Success"  # Fraudster managed to push it through
        is_fraud = 1
        fraud_type = "Late-Night High Spike"

    # Pattern 2: Suspicious Merchant Categories (Crypto/Gaming high-value velocity)
    elif (
        merchant["category"] in ["Crypto Wallet Top-up", "Online Gaming & Betting"]
        and random.random() < 0.08
    ):
        amount = round(random.uniform(15000, 50000), 2)
        if random.random() < 0.3:  # 30% of these injections will be flagged fraud
            is_fraud = 1
            fraud_type = "High-Risk Merchant Velocity"

    # Pattern 3: Rapid Velocity / Multiple Failures followed by High Success
    # We simulate this by modifying every 100th record dynamically
    if i % 120 == 0:
        status = "Failed"
        failure_reason = "Incorrect UPI PIN"
        # Force the next row to be a massive success from the same user to simulate takeover
        if len(data) > 0:
            data[-1]["status"] = "Success"
            data[-1]["amount"] = round(random.uniform(70000, 99000), 2)
            data[-1]["is_fraud"] = 1
            data[-1]["fraud_type"] = "Account Takeover / Pin Guessing"

    # Structure data entry
    record = {
        "transaction_id": tx_id,
        "timestamp": timestamp.strftime("%Y-%m-%d %H:%M:%S"),
        "user_id": user["user_id"],
        "user_name": user["user_name"],
        "merchant_id": merchant["merchant_id"],
        "merchant_name": merchant["merchant_name"],
        "merchant_category": merchant["category"],
        "amount": amount,
        "status": status,
        "failure_reason": failure_reason,
        "payment_app": app,
        "sender_bank": sender_bank,
        "receiver_bank": receiver_bank,
        "device_id": device_id,
        "location": location,
        "is_fraud": is_fraud,
        "fraud_type": fraud_type,
    }
    data.append(record)

# Convert to Pandas DataFrame
df = pd.DataFrame(data)

# Sort by timestamp to make the dataset chronologically realistic
df["timestamp"] = pd.to_datetime(df["timestamp"])
df = df.sort_values(by="timestamp").reset_index(drop=True)

# Save to CSV
output_path = os.path.join("data", "upi_transactions.csv")
df.to_csv(output_path, index=False)

print(f"✅ Success! Generated {len(df)} transactions.")
print(f"📂 Saved dataset directly to: {output_path}")
print(f"🛡️ Total Fraud Cases Injected: {df['is_fraud'].sum()}")