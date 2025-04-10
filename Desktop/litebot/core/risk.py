# core/risk.py

import logging

logger = logging.getLogger("LiteBot")

def calculate_position_size(equity: float, risk_pct: float, stop_loss_pct: float = 0.02) -> int:
    """
    Calculate position size based on account equity, risk %, and stop loss %.
    Returns number of shares/units to buy/sell.
    """
    risk_amount = equity * risk_pct
    position_size = risk_amount / stop_loss_pct
    return int(position_size)


