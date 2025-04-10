# core/cooldown.py

import os
import json
from datetime import datetime, timedelta
import logging

COOLDOWN_FILE = "cooldown_state.json"
COOLDOWN_DURATION_MINUTES = 30  # ⏳ Cooldown duration after a trade

logger = logging.getLogger("LiteBot")

def update_cooldown():
    """Save the current time as the last trade time."""
    now = datetime.now().isoformat()
    with open(COOLDOWN_FILE, "w") as f:
        json.dump({"last_trade": now}, f)
    logger.info(f"⏱️ Cooldown started at {now}")

def is_on_cooldown() -> bool:
    """Check if the cooldown period is still active."""
    if not os.path.exists(COOLDOWN_FILE):
        return False

    with open(COOLDOWN_FILE, "r") as f:
        data = json.load(f)
        last_trade_time = datetime.fromisoformat(data["last_trade"])

    now = datetime.now()
    cooldown_period = timedelta(minutes=COOLDOWN_DURATION_MINUTES)

    if now - last_trade_time < cooldown_period:
        remaining = cooldown_period - (now - last_trade_time)
        logger.info(f"🕒 In cooldown for another {remaining.seconds // 60} min.")
        return True

    return False

def is_in_cooldown() -> bool:  # ✅ updated name
    """Check if the cooldown period is still active."""
    if not os.path.exists(COOLDOWN_FILE):
        return False

    with open(COOLDOWN_FILE, "r") as f:
        data = json.load(f)
        last_trade_time = datetime.fromisoformat(data["last_trade"])

    now = datetime.now()
    cooldown_period = timedelta(minutes=COOLDOWN_DURATION_MINUTES)

    if now - last_trade_time < cooldown_period:
        remaining = cooldown_period - (now - last_trade_time)
        logger.info(f"🕒 In cooldown for another {remaining.seconds // 60} min.")
        return True

    return False


