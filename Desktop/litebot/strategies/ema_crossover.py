# litebot/strategies/ema_crossover.py

import pandas as pd
import logging

logger = logging.getLogger("LiteBot")

def ema_crossover_strategy(df, config):
    short = config.get("short", 5)
    long = config.get("long", 20)

    if len(df) < long:
        df["signal"] = "hold"
        return df

    df["ema_short"] = df["close"].ewm(span=short, adjust=False).mean()
    df["ema_long"] = df["close"].ewm(span=long, adjust=False).mean()

    if df["ema_short"].iloc[-2] < df["ema_long"].iloc[-2] and df["ema_short"].iloc[-1] > df["ema_long"].iloc[-1]:
        signal = "buy"
    elif df["ema_short"].iloc[-2] > df["ema_long"].iloc[-2] and df["ema_short"].iloc[-1] < df["ema_long"].iloc[-1]:
        signal = "sell"
    else:
        signal = "hold"

    df["signal"] = signal
    return df

def generate_signal(df, short=5, long=20):
    df['ema_short'] = df['close'].ewm(span=short).mean()
    df['ema_long'] = df['close'].ewm(span=long).mean()

    if df['ema_short'].iloc[-2] < df['ema_long'].iloc[-2] and df['ema_short'].iloc[-1] > df['ema_long'].iloc[-1]:
        return "buy"
    elif df['ema_short'].iloc[-2] > df['ema_long'].iloc[-2] and df['ema_short'].iloc[-1] < df['ema_long'].iloc[-1]:
        return "sell"
    else:
        return "hold"
