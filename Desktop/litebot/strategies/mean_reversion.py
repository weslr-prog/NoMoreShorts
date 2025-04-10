#litebot/strategies/mean_reversion.py

import pandas as pd
import logging

logger = logging.getLogger("LiteBot")

def generate_signal(df, window=20, num_std=2):
    return mean_reversion_strategy(df, window=window, num_std=num_std)

def mean_reversion_strategy(df, config):
    window = config.get("window", 20)
    num_std = config.get("num_std", 2)

    if len(df) < window:
        df["signal"] = "hold"
        return df

    df["rolling_mean"] = df["close"].rolling(window=window).mean()
    df["rolling_std"] = df["close"].rolling(window=window).std()

    upper_band = df["rolling_mean"] + num_std * df["rolling_std"]
    lower_band = df["rolling_mean"] - num_std * df["rolling_std"]

    if df["close"].iloc[-1] < lower_band.iloc[-1]:
        signal = "buy"
    elif df["close"].iloc[-1] > upper_band.iloc[-1]:
        signal = "sell"
    else:
        signal = "hold"

    df["signal"] = signal
    return df
#litebot/strategies/mean_reversion.py

import pandas as pd
import logging

logger = logging.getLogger("LiteBot")

def generate_signal(df, window=20, num_std=2):
    return mean_reversion_strategy(df, window=window, num_std=num_std)

def mean_reversion_strategy(df, config):
    window = config.get("window", 20)
    num_std = config.get("num_std", 2)

    if len(df) < window:
        df["signal"] = "hold"
        return df

    df["rolling_mean"] = df["close"].rolling(window=window).mean()
    df["rolling_std"] = df["close"].rolling(window=window).std()

    upper_band = df["rolling_mean"] + num_std * df["rolling_std"]
    lower_band = df["rolling_mean"] - num_std * df["rolling_std"]

    if df["close"].iloc[-1] < lower_band.iloc[-1]:
        signal = "buy"
    elif df["close"].iloc[-1] > upper_band.iloc[-1]:
        signal = "sell"
    else:
        signal = "hold"

    df["signal"] = signal
    return df
