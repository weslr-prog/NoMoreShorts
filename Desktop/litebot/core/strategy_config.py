# core/strategy_config.py

def get_strategy_params(strategy_name, regime):
    defaults = {
        "ema_crossover": {
            "bull": {"short": 5, "long": 20},
            "bear": {"short": 15, "long": 50},
            "sideways": {"short": 10, "long": 30},
            "volatile": {"short": 8, "long": 21}
        },
        "mean_reversion": {
            "sideways": {"window": 20, "num_std": 2},
            "bull": {"window": 15, "num_std": 1.5},
            "bear": {"window": 25, "num_std": 2.5},
            "volatile": {"window": 10, "num_std": 3}
        },
        "breakout": {
            "default": {"window": 20, "multiplier": 1.5},
            "volatile": {"window": 20, "multiplier": 2.0}
        },
    }

    return defaults.get(strategy_name, {}).get(regime, {})
