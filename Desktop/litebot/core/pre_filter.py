#litebot/core/pre_filter.py

import numpy as np
import pandas as pd
import logging
from core.tuner import tune_filter_thresholds

logger = logging.getLogger(__name__)

def sector_filter(symbols, sector_map, active_sectors):
    filtered = [sym for sym in symbols if sector_map.get(sym) in active_sectors]
    logger.info(f"[Sector Filter] Retained {len(filtered)} of {len(symbols)} symbols.")
    return filtered

def liquidity_volatility_filter(data_dict, min_volume=10000, min_volatility=0.005):
    passed = []
    for symbol, df in data_dict.items():
        try:
            df.columns = df.columns.str.lower()
            if 'volume' not in df.columns or 'close' not in df.columns:
                raise ValueError("Missing volume or close columns")

            avg_volume = df['volume'].mean()
            avg_price = df['close'].mean()
            returns = df['close'].pct_change().dropna()
            volatility = returns.std()

            if avg_volume >= min_volume and volatility >= min_volatility:
                passed.append(symbol)
            else:
                logger.debug(f"[Liquidity Filter] Rejected {symbol}: volume={avg_volume:.0f}, vol={volatility:.4f}, price={avg_price:.2f}")

        except Exception as e:
            logger.warning(f"[Liquidity Filter] Error on {symbol}: {e}")
            continue

    logger.info(f"[Liquidity Filter] Passed {len(passed)} of {len(data_dict)} symbols.")
    return passed

def momentum_filter(data_dict, window=7, invert=False):
    perf = []
    for symbol, df in data_dict.items():
        try:
            df.columns = df.columns.str.lower()
            if 'close' not in df.columns or len(df['close']) < window:
                continue
            recent = df['close'].iloc[-window:]
            change = ((recent.iloc[-1] - recent.iloc[0]) / recent.iloc[0]) * 100
            perf.append((symbol, change))
        except Exception as e:
            logger.warning(f"[Momentum Filter] Error on {symbol}: {e}")
            continue

    perf.sort(key=lambda x: x[1], reverse=not invert)
    top_cut = int(len(perf) * 0.3) or 1
    selected = [s for s, _ in perf[:top_cut]]

    logger.info(f"[Momentum Filter] Selected top {len(selected)} symbols based on {window}D {'reversal' if invert else 'momentum'}.")
    return selected

def price_spread_filter(market_data, max_spread_percentage=0.5):
    """
    Filters assets based on price spread. The provided market_data should include 'bid' and 'ask' prices.
    Only symbols with a spread within the allowable percentage are kept.
    """
    passed = []
    for symbol, data in market_data.items():
        try:
            bid = data.get("bid")
            ask = data.get("ask")
            if bid and ask:
                spread_percentage = ((ask - bid) / ((ask + bid) / 2)) * 100
                if spread_percentage <= max_spread_percentage:
                    passed.append(symbol)
                else:
                    logger.debug(f"[Spread Filter] {symbol} rejected: spread={spread_percentage:.2f}%")
        except Exception as e:
            logger.warning(f"[Spread Filter] Error for {symbol}: {e}")
    logger.info(f"[Spread Filter] Passed {len(passed)} symbols based on spread criteria.")
    return passed

def apply_prefilters(symbols, data_dict, sector_map, active_sectors, regime, market_extra_data=None):
    """
    Apply a series of filters to the given symbols based on multiple criteria:
    - Sector
    - Liquidity and Volatility
    - Momentum
    - (Optionally) Price Spread
    
    Parameters:
      symbols: List of asset symbols.
      data_dict: Dictionary of DataFrames with historical data for each symbol.
      sector_map: Dictionary mapping symbols to their sectors.
      active_sectors: List of sectors that are considered active.
      regime: Current market regime used to tune filter thresholds.
      market_extra_data (optional): Dictionary with additional market data (e.g., bid/ask data for spread filtering).
      
    Returns:
      A list of symbols that pass all applied filters.
    """
    logger.info("🚦 Starting enhanced prefilter pipeline...")

    thresholds = tune_filter_thresholds(data_dict, regime)
    logger.info(f"[Prefilter] Using thresholds: {thresholds}")

    s1 = sector_filter(symbols, sector_map, active_sectors)
    logger.info(f"[Prefilter Stage 1] After sector filter: {len(s1)} symbols")
    
    s2 = liquidity_volatility_filter(
        {s: data_dict[s] for s in s1 if s in data_dict},
        min_volume=thresholds["min_volume"],
        min_volatility=thresholds["min_volatility"]
    )
    logger.info(f"[Prefilter Stage 2] After liquidity/volatility filter: {len(s2)} symbols")
    
    s3 = momentum_filter(
        {s: data_dict[s] for s in s2},
        window=thresholds["momentum_window"]
    )
    logger.info(f"[Prefilter Stage 3] After momentum filter: {len(s3)} symbols")
    
    if market_extra_data:
        s4 = price_spread_filter(
            {s: market_extra_data[s] for s in s3 if s in market_extra_data},
            max_spread_percentage=thresholds["max_spread"]
        )
        logger.info(f"[Prefilter Stage 4] After price spread filter: {len(s4)} symbols")
    else:
        s4 = s3
    
    logger.info(f"[Enhanced Prefilter] Final filtered symbols: {s4}")
    return s4