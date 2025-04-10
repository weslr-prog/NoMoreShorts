import pandas as pd
import os

# Input trade log (from your strategy)
input_path = "logs/trades_2025-04-08.csv"

# Output backtest-compatible file
output_name = "BTC-USD_20250408.csv"
output_path = os.path.join("logs", output_name)

# Load original trade log
df = pd.read_csv(input_path, parse_dates=["timestamp"])

# Add missing columns
df["price"] = 100.0  # Fake constant price (you can later update with real prices)
df["signal"] = df["pnl"].apply(lambda x: 1 if x > 0 else (-1 if x < 0 else 0))

# Reorder columns for backtester
df = df[["timestamp", "price", "signal", "pnl"]]

# Save new backtest file
df.to_csv(output_path, index=False)
print(f"✅ Converted and saved to {output_path}")
