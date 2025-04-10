import logging
import os
import csv
from datetime import datetime

# === Basic Logger Setup ===
logger = logging.getLogger("LiteBot")
logger.setLevel(logging.INFO)

formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')

# Log to console
console_handler = logging.StreamHandler()
console_handler.setLevel(logging.INFO)
console_handler.setFormatter(formatter)
logger.addHandler(console_handler)

# Optional: Log to file
log_dir = "logs"
os.makedirs(log_dir, exist_ok=True)
file_handler = logging.FileHandler(os.path.join(log_dir, "litebot.log"))
file_handler.setLevel(logging.INFO)
file_handler.setFormatter(formatter)
logger.addHandler(file_handler)

# === CSV Trade Logger ===
LOG_FILE = os.path.join(log_dir, "trade_log.csv")

def log_trade(symbol: str, signal: str, qty: float, price: float, regime: str, strategy: str = ""):
    file_exists = os.path.isfile(LOG_FILE)

    with open(LOG_FILE, mode='a', newline='') as file:
        writer = csv.writer(file)
        if not file_exists:
            writer.writerow(["timestamp", "symbol", "signal", "qty", "price", "regime", "strategy"])
        writer.writerow([
            datetime.utcnow().isoformat(),
            symbol,
            signal,
            round(qty, 6),
            round(price, 2),
            regime,
            strategy
        ])
