# test_meta_decision.py

from core.meta_decision import choose_strategy
from utils.data_loader import load_sample_data  # uses saved Yahoo/Alpaca data

symbol = "AAPL"
df = load_sample_data(symbol)

regime, signal, strategy_used = choose_strategy(df)

print(f"\n📈 Symbol: {symbol}")
print(f"📊 Regime: {regime}")
print(f"📦 Strategy: {strategy_used}")
print(f"📍 Signal: {signal}")
