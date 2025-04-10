import pandas as pd
import logging
import numpy as np
import os
import json
import random
from datetime import datetime

logger = logging.getLogger(__name__)

TRADE_LOG_DIR = "logs"
TUNING_OUTPUT_PATH = os.path.join(TRADE_LOG_DIR, "strategy_status.json")


def evaluate_strategy_performance(file_path):
    df = pd.read_csv(file_path)

    if df.empty or 'strategy' not in df.columns:
        logger.warning("⚠️ Trade log missing 'strategy' column or is empty.")
        return None

    df['pnl'] = df.get('pnl', 0).fillna(0)
    df['strategy'] = df['strategy'].fillna("unknown")

    grouped = df.groupby('strategy')
    results = {}

    for strategy, group in grouped:
        total_trades = len(group)
        wins = group[group['pnl'] > 0].shape[0]
        losses = group[group['pnl'] <= 0].shape[0]
        win_rate = wins / total_trades * 100 if total_trades else 0
        total_return = group['pnl'].sum()
        returns = group['pnl'].pct_change().dropna()
        sharpe_ratio = (returns.mean() / returns.std() * np.sqrt(252)) if not returns.empty else 0

        results[strategy] = {
            "total_trades": total_trades,
            "win_rate": round(win_rate, 2),
            "total_return": round(total_return, 4),
            "sharpe_ratio": round(sharpe_ratio, 4),
            "active": total_return > 0 and win_rate > 40
        }

    return results


def tune_filter_thresholds(data_dict, regime):
    """
    Tune threshold parameters based on recent market data and market regime.

    Parameters:
      data_dict: Dictionary of DataFrames, each containing historical data for a symbol.
      regime: String indicating the current market regime (e.g., "bull", "bear", "sideways", "volatile").

    Returns:
      A dictionary containing tuned thresholds for liquidity, volatility, momentum window, and maximum price spread.
    """
    
    # Baseline parameters (defaults)
    thresholds = {
        "min_volume": 10000,       # Minimum average volume required
        "min_volatility": 0.005,   # Minimum volatility (standard deviation of daily returns)
        "momentum_window": 7,      # Lookback period (in days) for momentum calculation
        "max_spread": 0.5          # Maximum allowable price spread percentage
    }
    
    # Optionally adjust parameters based on aggregate data from all symbols
    try:
        volumes = [df['volume'].mean() for df in data_dict.values() if 'volume' in df.columns]
        if volumes:
            global_avg_volume = np.mean(volumes)
            # Use half the global average volume if it's higher than our default
            thresholds["min_volume"] = max(thresholds["min_volume"], global_avg_volume * 0.5)
    except Exception as e:
        logger.warning(f"[Tuner] Could not compute global average volume: {e}")
    
    # Modify thresholds based on the current market regime
    regime = regime.lower()
    if regime == "bull":
        thresholds["min_volume"] *= 1.2     # In a bullish market, require higher volume
        thresholds["max_spread"] *= 0.8     # Tighten spread requirements in bullish conditions
    elif regime == "bear":
        thresholds["min_volatility"] *= 1.5 # Bear markets may allow higher volatility
        thresholds["max_spread"] *= 1.2     # Allow for slightly higher spreads
    elif regime == "sideways":
        thresholds["momentum_window"] = 10  # Longer lookback window for momentum in sideways markets
    elif regime == "volatile":
        thresholds["min_volatility"] *= 2.0 # Expect substantially higher volatility
        thresholds["min_volume"] *= 0.9     # Slightly reduce volume requirement in highly volatile conditions
    
    logger.info(f"[Tuner] Thresholds tuned for regime '{regime}': {thresholds}")
    return thresholds


def get_weighted_strategies(strategy_pool):
    if not strategy_pool:
        return {}

    num_strategies = len(strategy_pool)
    weight = 1 / num_strategies
    return {name: weight for name in strategy_pool.keys()}


def tune_strategies(arg1, arg2):
    """
    Unified tuning function that behaves differently based on input types.

    - If called with (performance_stats: dict, regime: str):
         Uses past performance data to assign weights.
    - If called with (data: pd.DataFrame, strategy_pool: dict):
         Uses live data and strategy configs to assign random (simulated) weights.
    """
    # Check if we are in performance-statistics mode
    if isinstance(arg2, str):
        performance_stats = arg1
        regime = arg2
        logger.info(f"🧠 Tuning strategies for regime: {regime} (performance stats mode)")
        try:
            if not isinstance(regime, str):
                raise TypeError(f"Expected regime to be a string, got: {type(regime).__name__}")

            regime_perf = performance_stats.get(regime, {})
            if not regime_perf:
                raise ValueError("No regime-specific performance stats found")

            strategy_names = ['ema_crossover', 'mean_reversion', 'breakout']
            scores = np.array([max(0.001, regime_perf.get(name, 0)) for name in strategy_names])
            total = np.sum(scores)
            weights = {name: score / total for name, score in zip(strategy_names, scores)}

            logger.info(f"✅ Tuned weights (performance stats): {weights}")
            return weights

        except Exception as e:
            logger.warning(f"⚠️ Tuning (performance stats) failed: {e}. Falling back to equal weights.")
            fallback = {name: 1/3 for name in ['ema_crossover', 'mean_reversion', 'breakout']}
            logger.info(f"⬇️ Fallback weights: {fallback}")
            return fallback

    # Otherwise, assume live tuning mode with data and strategy pool
    elif isinstance(arg2, dict):
        data = arg1
        strategy_pool = arg2
        try:
            if data is None or (hasattr(data, "empty") and data.empty):
                raise ValueError("Data is empty")

            # Flatten strategy names for safety
            flat_names = []
            for config in strategy_pool.values():
                if isinstance(config, dict) and "name" in config:
                    flat_names.append(config["name"])

            if not flat_names:
                raise ValueError("No valid strategies found to tune")

            # Placeholder logic for tuning - assign random weights to simulate evaluation
            raw_weights = {name: random.uniform(0.1, 1.0) for name in flat_names}
            total = sum(raw_weights.values())
            normalized = {k: v / total for k, v in raw_weights.items()}

            logger.info(f"✅ Tuned weights (live mode): {normalized}")
            return normalized

        except Exception as e:
            logger.warning(f"⚠️ Strategy tuning error (live mode): {e}")
            return get_weighted_strategies({cfg['name']: cfg for cfg in strategy_pool.values() if 'name' in cfg})
    else:
        raise ValueError("Invalid arguments for tune_strategies. Expected (dict, str) or (pd.DataFrame, dict).")


# Alias tuned_strategies for backward compatibility.
tuned_strategies = tune_strategies


if __name__ == "__main__":
    trade_log_path = os.path.join("backtest", "trade_log.csv")
    stats = evaluate_strategy_performance(trade_log_path)
    if stats:
        # Example usage in performance stats mode:
        weights = tune_strategies(stats, "neutral")
        print("Tuned Weights (performance):", weights)
