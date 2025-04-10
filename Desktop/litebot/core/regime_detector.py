# core/regime_detector.py

import numpy as np
import pandas as pd
import logging

logger = logging.getLogger(__name__)

def calculate_sma_slope(series: pd.Series, window: int = 20) -> float:
    logger.info(f"Calculating SMA slope with window={window}")
    sma = series.rolling(window=window).mean()
    y = sma.dropna().values
    x = np.arange(len(y))

    if len(x) == 0 or len(y) == 0:
        logger.warning("Not enough data to calculate slope.")
        return np.nan

    slope = np.polyfit(x, y, 1)[0]
    logger.info(f"SMA slope calculated: {float(slope)}")
    return float(slope)

def calculate_volatility(series: pd.Series, window: int = 20) -> float:
    logger.info(f"Calculating volatility with window={window}")
    
    # Ensure it's a flat Series
    series = series.squeeze()

    log_returns = np.log(series / series.shift(1))
    volatility = log_returns.rolling(window=window).std()

    if volatility.empty or volatility.isna().all():
        logger.warning("Volatility series is empty or all NaN.")
        return np.nan

    # Extract the last non-NaN value safely as a float
    last_vol = volatility.dropna().iloc[-1]
    logger.info(f"Volatility calculated: {float(last_vol)}")

    return float(last_vol)


def detect_regime(df: pd.DataFrame) -> str:
    logger.info("Detecting market regime")

    if df is None or df.empty:
        logger.error("DataFrame is empty or None.")
        return "unknown"

    if "Close" in df.columns:
        close = df["Close"]
    elif "close" in df.columns:
        close = df["close"]
    else:
        logger.error("Close column not found in DataFrame.")
        return "unknown"

    slope = calculate_sma_slope(close)
    volatility = calculate_volatility(close)

    if np.isnan(slope) or np.isnan(volatility):
        logger.warning("Slope or volatility is NaN, returning 'unknown'.")
        return "unknown"

    logger.info(f"Slope: {slope}, Volatility: {volatility}")

    if slope > 0.1 and volatility < 0.02:
        regime = "bull"
    elif slope < -0.1 and volatility < 0.02:
        regime = "bear"
    elif volatility >= 0.02:
        regime = "volatile"
    else:
        regime = "sideways"

    logger.info(f"Detected regime: {regime}")
    return regime
