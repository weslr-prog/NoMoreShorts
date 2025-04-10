import pandas as pd

def momentum_breakout_strategy(df):
    """
    Enters a long position when price breaks above recent high.
    Enters a short position when price breaks below recent low.
    """
    window = 20  # Number of periods to look back

    df['rolling_max'] = df['high'].rolling(window=window).max()
    df['rolling_min'] = df['low'].rolling(window=window).min()

    signal = "hold"
    if df['close'].iloc[-1] > df['rolling_max'].iloc[-2]:
        signal = "buy"
    elif df['close'].iloc[-1] < df['rolling_min'].iloc[-2]:
        signal = "sell"

    return signal, "momentum_breakout"
