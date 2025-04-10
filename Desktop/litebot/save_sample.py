# save_sample.py
import yfinance as yf
import os

symbol = "AAPL"
data = yf.download(symbol, period="3mo", interval="1d")

save_path = "data/yahoo"
os.makedirs(save_path, exist_ok=True)

data.to_csv(f"{save_path}/{symbol}.csv")
print(f"✅ Saved sample data to {save_path}/{symbol}.csv")
