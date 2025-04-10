import pandas as pd
import logging
from utils.clean_csv import clean_all_csvs
from core.meta_decision import choose_strategy
from strategies.ema_crossover import ema_crossover_strategy
from strategies.mean_reversion import mean_reversion_strategy
from strategies.breakout import breakout_strategy
from core.strategy import (moving_average_strategy, breakout_strategy, mean_reversion_strategy, STRATEGY_CONFIG)

logger = logging.getLogger("LiteBot")

# Load sample data
data = pd.read_csv("data/yahoo/AAPL_sample_data.csv")

# Patch in timestamp column if needed
if 'timestamp' not in data.columns:
    data['timestamp'] = pd.date_range(end=pd.Timestamp.now(), periods=len(data), freq="min")

# Active strategy set (can be updated by tuner later)
active_strategies = {
    'bull': {
        'function': ema_crossover_strategy,  # use correct function name
        'config': {'short_window': 20, 'long_window': 50},
        'name': 'ema_crossover'  # ✅ this must match the strategy name exactly
    },
    'bear': {
        'function': breakout_strategy,
        'config': None,
        'name': 'breakout'
    },
    'sideways': {
        'function': mean_reversion_strategy,
        'config': None,
        'name': 'mean_reversion'
    }
}

# Simulate one loop
regime, signal, strategy_name, _ = choose_strategy(data, active_strategies)


print(f"📈 Regime: {regime}")
print(f"🎯 Signal: {signal}")
print(f"🧠 Strategy Used: {strategy_name}")

clean_all_csvs()
