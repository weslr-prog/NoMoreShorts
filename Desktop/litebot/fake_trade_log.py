import pandas as pd
from datetime import datetime, timedelta
import random
import os

# Simulate trade log
strategies = ["ema_crossover", "mean_reversion", "breakout"]
rows = []
now = datetime.now()

for i in range(30):
    strategy = random.choice(strategies)
    pnl = round(random.uniform(-5, 10), 2)  # Simulated PnL
    timestamp = now - timedelta(minutes=i * 5)
    rows.append({"timestamp": timestamp, "strategy": strategy, "pnl": pnl})

df = pd.DataFrame(rows)

# Save it
date_str = now.strftime("%Y-%m-%d")
os.makedirs("logs", exist_ok=True)
path = f"logs/trades_{date_str}.csv"
df.to_csv(path, index=False)
print(f"✅ Fake trade log saved to: {path}")
