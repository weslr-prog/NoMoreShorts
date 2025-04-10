# tests/test_backtester.py

import os
import pandas as pd
from backtest.backtester import run_backtest, plot_backtest_results

def load_sample_data():
    sample_path = "data/yahoo/AAPL_sample_data.csv"
    if not os.path.exists(sample_path):
        raise FileNotFoundError(f"Sample data not found at: {sample_path}")
    
    df = pd.read_csv(sample_path)
    if 'timestamp' in df.columns:
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df.set_index('timestamp', inplace=True)
    else:
        df.index = pd.to_datetime(df.index)

    return df

def main():
    print("✅ Running LiteBot backtest test...")

    df = load_sample_data()
    print("📊 Loaded sample data successfully.")

    df, trades = run_backtest(df)
    print("✅ Backtest completed.")

    if trades:
        print(f"📈 Trades executed: {len(trades)}")
    else:
        print("⚠️ No trades were made. Check strategy or data!")

    # Plot and print metrics
    plot_backtest_results(df, trades)

    # Confirm output files
    log_file = "backtest/trade_log.csv"
    equity_file = "backtest_equity_report.csv"

    if os.path.exists(log_file):
        print(f"✅ Trade log saved: {log_file}")
    else:
        print("❌ Trade log not found!")

    if os.path.exists(equity_file):
        print(f"✅ Equity report saved: {equity_file}")
    else:
        print("❌ Equity report not found!")

if __name__ == "__main__":
    main()
