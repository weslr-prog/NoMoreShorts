import  sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import pandas as pd
from backtest.backtester import run_backtest, plot_backtest_results




# Load your properly structured price data
df = pd.read_csv("data/yahoo/BTC-USD_20250408.csv", parse_dates=["timestamp"], index_col="timestamp")

# Run the backtest
backtest_df, trades = run_backtest(df)

# Plot the results
plot_backtest_results(backtest_df, trades)
