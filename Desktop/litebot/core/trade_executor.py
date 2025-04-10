# core/trade_executor.py

import logging
from utils.price import get_current_price
from core.risk import calculate_position_size

logger = logging.getLogger(__name__)

def simulate_trade(symbol, price, signal, strategy, regime, timestamp, equity=10000):
    # Example risk settings
    risk_pct = 0.02
    stop_loss_pct = 0.05  # strategy-dependent in future

    qty = calculate_position_size(equity, risk_pct, stop_loss_pct) // price
    qty = max(qty, 1)

    print(f"✅ Simulating {signal.upper()} {qty} units of {symbol} at {price:.2f}")

    return {
        "status": "executed",
        "symbol": symbol,
        "side": signal,
        "qty": qty,
        "price": price,
        "strategy": strategy,
        "regime": regime,
        "timestamp": timestamp
    }

    if side == "buy":
        logger.info(f"📈 [SIMULATED TRADE] Buying {qty} {symbol} at ${price:.2f}")
        result["status"] = "executed"

    elif side == "sell":
        logger.info(f"📉 [SIMULATED TRADE] Selling {qty} {symbol} at ${price:.2f}")
        result["status"] = "executed"

    else:
        logger.info(f"🛑 [SIMULATED TRADE] No trade action for {symbol} (signal: {signal})")

    return result
