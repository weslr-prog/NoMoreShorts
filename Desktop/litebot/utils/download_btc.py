import yfinance as yf
import pandas as pd
import os

def download_and_prepare_btc_data(filename="data/yahoo/BTC_sample_data.csv", interval="1m", period="1d"):
    print("📥 Downloading BTC-USD data...")
    data = yf.download(tickers="BTC-USD", interval=interval, period=period)

    if data.empty:
        print("❌ No data was downloaded.")
        return

    data.reset_index(inplace=True)

    # Rename timestamp column for consistency
    if "Datetime" in data.columns:
        data.rename(columns={"Datetime": "timestamp"}, inplace=True)
    elif "Date" in data.columns:
        data.rename(columns={"Date": "timestamp"}, inplace=True)

    # Drop any NaNs
    data.dropna(inplace=True)

    # Save to CSV
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    data.to_csv(filename, index=False)
    print(f"✅ BTC-USD data saved to {filename}")

if __name__ == "__main__":
    download_and_prepare_btc_data()
