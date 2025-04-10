# test_strategy_run.py

import logging
import pandas as pd
from core.meta_decision import choose_strategy
from utils.data_loader import load_sample_data

# Optional: for cleaner logs during test runs
logging.basicConfig(level=logging.INFO, format="%(message)s")

symbol = "AAPL"
data = load_sample_data(symbol)

# Run meta-decision engine
regime, signal, strategy_used = choose_strategy(data)

print(f"📊 Regime: {regime}")
print(f"📈 Strategy Signal: {signal}")
print(f"🧠 Strategy Used: {strategy_used}")
