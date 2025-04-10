# core/meta_decision.py

import json
import os
import random
import logging
from datetime import datetime
from core.strategy_config import get_strategy_params
from core.regime_detector import detect_regime
from strategies.ema_crossover import ema_crossover_strategy
from strategies.mean_reversion import mean_reversion_strategy
from strategies.breakout import breakout_strategy
from core.tuner import get_weighted_strategies, tuned_strategies

logger = logging.getLogger(__name__)

LAST_TUNE_FILE = "logs/last_tune.txt"

def should_re_tune():
    now = datetime.now()
    current_key = now.strftime("%Y-%m-%d-%p")  # "AM"/"PM"
    
    if os.path.exists(LAST_TUNE_FILE):
        with open(LAST_TUNE_FILE, "r") as f:
            last_key = f.read().strip()
        if last_key == current_key:
            return False

    with open(LAST_TUNE_FILE, "w") as f:
        f.write(current_key)
    return True

if should_re_tune():
    # Assuming you already have `regime` as a string like "bull", "volatile", etc.
    weights = tune_strategies(performance_stats, regime)


STRATEGY_FUNCTIONS = {
    "ema_crossover": ema_crossover_strategy,
    "mean_reversion": mean_reversion_strategy,
    "breakout": breakout_strategy
}

REGIME_TO_STRATEGY = {
    "bull": "ema_crossover",
    "bear": "breakout",
    "sideways": "mean_reversion",
    "volatile": "breakout"
}

def load_active_strategies():
    path = "logs/strategy_status.json"
    if not os.path.exists(path):
        print("⚠️ No strategy status file found. Using default strategy list.")
        return list(STRATEGY_FUNCTIONS.keys())

    with open(path, "r") as f:
        strategy_weights = json.load(f)

    active = [s for s, w in strategy_weights.items() if w > 0]
    if not active:
        print("⚠️ No active strategies, using equal weights.")
        return list(STRATEGY_FUNCTIONS.keys())
    return active

def weighted_choice(strategies):
    path = "logs/strategy_status.json"

    # Fallback list from all known strategy functions
    fallback_strategies = list(STRATEGY_FUNCTIONS.keys())

    # Step 1: Validate input strategies list
    if not strategies:
        print("⚠️ No strategies provided. Using fallback strategies.")
        strategies = fallback_strategies

    # Step 2: Load weights
    weights = {}
    if os.path.exists(path):
        with open(path, "r") as f:
            weights = json.load(f)

    # Step 3: Filter for only active strategies with positive weight
    filtered_weights = {k: weights.get(k, 0) for k in strategies if weights.get(k, 0) > 0}

    if filtered_weights:
        print(f"🎯 Weighted choice from: {filtered_weights}")
        names, probs = zip(*filtered_weights.items())
        return random.choices(names, weights=probs, k=1)[0]
    else:
        print("⚠️ All strategy weights are zero or missing. Falling back to equal-weighted random choice.")
        strategies = [s for s in strategies if s in STRATEGY_FUNCTIONS]
        if not strategies:
            strategies = fallback_strategies

        if not strategies:
            raise ValueError("❌ No strategies available to choose from.")

        print(f"🎯 Random choice from: {strategies}")
        return random.choice(strategies)




def choose_strategy(data, strategy_pool):
    regime = detect_regime(data)
    logger.info(f"📈 Regime: {regime}")

    # Flatten all strategy configs into name → config map
    flat_strategies = {}
    for config in strategy_pool.values():
        if config and "name" in config:
            flat_strategies[config["name"]] = config

    try:
        tuned_weights = tune_strategies(data, strategy_pool)
    except Exception as e:
        logger.warning(f"⚠️ Tuning failed: {e}. Falling back to equal weights.")
        tuned_weights = get_weighted_strategies(flat_strategies)

    logger.info(f"⬇️ Fallback weights: {tuned_weights}")

    strategy_names = list(tuned_weights.keys())
    weights = list(tuned_weights.values())
    strategy_name = random.choices(strategy_names, weights=weights, k=1)[0]

    logger.info(f"🎯 Weighted strategy selection: {strategy_name} (weights: {tuned_weights})")

    # Get strategy function + config
    strategy_info = flat_strategies.get(strategy_name)
    if strategy_info is None:
        raise ValueError(f"Strategy '{strategy_name}' not found in strategy_pool")

    strategy_fn = strategy_info["function"]
    strategy_config = strategy_info.get("config", {})

    # Run the selected strategy and get the signal
    signal = strategy_fn(data, config=strategy_config)

    # === Track performance (placeholder) ===
    # e.g., you can log or write to a CSV: (regime, strategy_name, signal)
    logger.info(f"🧪 Strategy '{strategy_name}' returned signal: {signal} under regime: {regime}")

    return regime, signal, strategy_name, tuned_weights


