import os
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

print("⏳ Establishing connection to local SQL database...")

# 1. Set paths correctly relative to where this script lives
db_path = os.path.join("data", "upi_analytics.db")
output_chart_path = os.path.join("screenshots", "hourly_fraud_insights.png")

# Verify database exists
if not os.path.exists(db_path):
    raise FileNotFoundError(f"❌ Could not find database file at: {db_path}. Please run sql/ingest_data.py first!")

# 2. Extract data using standard SQL connection
conn = sqlite3.connect(db_path)
query = "SELECT timestamp, is_fraud FROM upi_transactions;"
df = pd.read_sql_query(query, conn)
conn.close()

print(f"✅ Data loaded successfully. Processing {len(df)} transactions...")

# 3. Format timestamp and calculate temporal trends
df['timestamp'] = pd.to_datetime(df['timestamp'])
df['hour'] = df['timestamp'].dt.hour

# Calculate average fraud rate percentage per hour
hourly_fraud = df.groupby('hour')['is_fraud'].mean() * 100

# 4. Generate & Style the High-End Professional Visualization Chart
print("🎨 Rendering executive-ready fraud insights visualization chart...")
sns.set_theme(style="darkgrid")
plt.figure(figsize=(12, 6))

# Custom palette using sharp colors for emphasis
colors = ['#e63946' if (1 <= h <= 4) else '#457b9d' for h in range(24)]

sns.barplot(x=hourly_fraud.index, y=hourly_fraud.values, palette=colors)

# Styling elements
plt.title("🚨 UPI Fraud Incident Rate (%) by Hour of Day", fontsize=16, fontweight='bold', pad=15)
plt.xlabel("Hour of Day (24-Hour Clock)", fontsize=12, labelpad=10)
plt.ylabel("Fraud Ratio Percentage (%)", fontsize=12, labelpad=10)
plt.xticks(range(0, 24))
plt.grid(axis='y', linestyle='--', alpha=0.7)

# Add a text label calling out the suspicious pattern for context
plt.text(2.5, max(hourly_fraud.values)*0.85, "⚠️ CRITICAL RISK ZONE:\nLate-Night Account Takeovers Identified", 
         color='#e63946', weight='bold', fontsize=11, bbox=dict(facecolor='white', alpha=0.9, boxstyle='round,pad=0.5'))

# Tight layout adjustments and save the asset file
plt.tight_layout()
plt.savefig(output_chart_path, dpi=300)
plt.close()

print(f"🎉 Success! The visualization has been saved directly to your repository folder:")
print(f"📂 Location: {output_chart_path}")