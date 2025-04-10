# litebot/strategies/breakout.py

import pandas as pd
import logging

logger = logging.getLogger(__name__)

def breakout_strategy(df, config):
    window = config.get("window", 20)
    multiplier = config.get("multiplier", 1.5)

    if len(df) < window:
        df["signal"] = "hold"
        return df

    df["rolling_max"] = df["close"].rolling(window=window).max()
    df["rolling_min"] = df["close"].rolling(window=window).min()

    latest_close = df["close"].iloc[-1]
    upper_bound = df["rolling_max"].iloc[-2] * multiplier
    lower_bound = df["rolling_min"].iloc[-2] / multiplier

    if latest_close > upper_bound:
        signal = "buy"
    elif latest_close < lower_bound:
        signal = "sell"
    else:
        signal = "hold"

    df["signal"] = signal
    return df


# Required for the meta_decision engine:
def generate_signal(df, window=20, multiplier=1.5):
    return breakout_strategy(df, window=window, multiplier=multiplier)
