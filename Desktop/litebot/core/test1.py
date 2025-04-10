from data.data_fetcher import DataFetcher

fetcher = DataFetcher()
df = fetcher.get_crypto_data("BTC-USD", "1h", 1000)

from backtest.backtester import run_backtest
results = run_backtest(df)

print(results.tail())
print("Final Balance:", results['balance'].iloc[-1])
