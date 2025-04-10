# core/strategy.py

import pandas as pd
import logging
from core.indicators import (
    calculate_rsi, 
    calculate_macd, 
    calculate_bollinger_bands, 
    calculate_moving_averages
)
from core.regime_detector import detect_regime

logger = logging.getLogger("LiteBot")

# Strategy configuration
STRATEGY_CONFIG = {
    'rsi': {
        'window': 14,
        'buy_threshold': 30,
        'sell_threshold': 70
    },
    'bollinger': {
        'window': 20,
        'num_std_dev': 2
    },
    'moving_average': {
        'short_window': 20,
        'long_window': 50
    }
}

def rsi_strategy(df, config):
    df = calculate_rsi(df, config.get("window", 14))
    df['signal'] = ""
    df.loc[df['rsi'] < config.get("buy_threshold", 30), 'signal'] = "buy"
    df.loc[df['rsi'] > config.get("sell_threshold", 70), 'signal'] = "sell"
    return df

def macd_strategy(df, config=None):
    df = calculate_macd(df)
    df['signal'] = ""
    df.loc[df['macd'] > df['macd_signal'], 'signal'] = "buy"
    df.loc[df['macd'] < df['macd_signal'], 'signal'] = "sell"
    return df

def bollinger_strategy(df, config):
    df = calculate_bollinger_bands(df, config.get("window", 20), config.get("num_std_dev", 2))
    df['signal'] = ""
    df.loc[df['close'] < df['bb_lower'], 'signal'] = "buy"
    df.loc[df['close'] > df['bb_upper'], 'signal'] = "sell"
    return df

def moving_average_strategy(df, config=None):
    config = config or STRATEGY_CONFIG["moving_average"]
    df = calculate_moving_averages(df, config["short_window"], config["long_window"])
    df['signal'] = ""
    df.loc[df['short_ma'] > df['long_ma'], 'signal'] = "buy"
    df.loc[df['short_ma'] < df['long_ma'], 'signal'] = "sell"
    return df

def breakout_strategy(df, config=None):
    df['rolling_max'] = df['close'].rolling(window=20).max()
    df['rolling_min'] = df['close'].rolling(window=20).min()
    df['signal'] = ""
    df.loc[df['close'] > df['rolling_max'], 'signal'] = "buy"
    df.loc[df['close'] < df['rolling_min'], 'signal'] = "sell"
    return df

def mean_reversion_strategy(df, config=None):
    df['rolling_mean'] = df['close'].rolling(window=20).mean()
    df['rolling_std'] = df['close'].rolling(window=20).std()
    df['signal'] = ""
    df.loc[df['close'] < df['rolling_mean'] - df['rolling_std'], 'signal'] = "buy"
    df.loc[df['close'] > df['rolling_mean'] + df['rolling_std'], 'signal'] = "sell"
    return df

def choose_strategy(df):
    regime = detect_regime(df)

    if regime == "bull":
        df = moving_average_strategy(df)
        strategy_name = "moving_average"
    elif regime == "bear":
        df = breakout_strategy(df)
        strategy_name = "breakout"
    elif regime == "sideways":
        df = mean_reversion_strategy(df)
        strategy_name = "mean_reversion"
    else:
        df = bollinger_strategy(df, STRATEGY_CONFIG["bollinger"])
        strategy_name = "bollinger_band"

    df['strategy'] = strategy_name
    signal = df['signal'].iloc[-1] if 'signal' in df.columns else "hold"
    return regime, signal, strategy_name





def decide_action(market_data, strategy_name):
    # Placeholder logic
    return "hold"

def execute_trade(action, client):
    # Placeholder logic
    print(f"Executing {action}")


    selected = strategies.get(regime, strategies["sideways"])
    signal = selected["function"](df.copy(), selected["config"])
    return selected["name"], signal