# core/position.py

import json
import os
from datetime import datetime
import logging

logger = logging.getLogger("LiteBot")

POSITION_FILE = "position_state.json"
COOLDOWN_FILE = "cooldown_state.json"


def save_position(position: dict):
    with open(POSITION_FILE, "w") as f:
        json.dump(position, f)

def load_position() -> dict:
    if not os.path.exists(POSITION_FILE):
        return {"symbol": None, "side": None, "qty": 0}
    with open(POSITION_FILE, "r") as f:
        return json.load(f)

def clear_position():
    save_position({"symbol": None, "side": None, "qty": 0})

def save_last_trade_time():
    with open(COOLDOWN_FILE, "w") as f:
        json.dump({"last_trade": datetime.now().isoformat()}, f)

def load_last_trade_time():
    if not os.path.exists(COOLDOWN_FILE):
        return None
    with open(COOLDOWN_FILE, "r") as f:
        data = json.load(f)
        return datetime.fromisoformat(data["last_trade"])
