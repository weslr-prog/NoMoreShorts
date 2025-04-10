# trade_logger.py

import logging
import os
import csv
from datetime import datetime

logger = logging.getLogger("LiteBot")

# Create log directory if it doesn't exist
log_dir = "logs"
os.makedirs(log_dir, exist_ok=True)

# Set log file names based on date
today = datetime.now().strftime("%Y-%m-%d")
log_filename = f"trades_{today}.log"
csv_filename = f"trades_{today}.csv"

log_path = os.path.join(log_dir, log_filename)
csv_path = os.path.join(log_dir, csv_filename)

# Configure logger for .log file
logger = logging.getLogger("TradeLogger")
logger.setLevel(logging.INFO)

# Prevent duplicate handlers on reload
if not logger.handlers:
    file_handler = logging.FileHandler(log_path)
    formatter = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

def log_trade(symbol, signal, qty, price, regime, strategy=None, pnl=None):
    """
    Logs a simulated trade to a text log and a CSV file.
    """
    logger.info(
        f"{symbol} | {signal} | Qty: {qty:.6f} | Price: {price:.2f} | Regime: {regime} | Strategy: {strategy} | PnL: {pnl}"
    )

    # Log to CSV
    file_exists = os.path.isfile(csv_path)
    with open(csv_path, mode="a", newline="") as csvfile:
        writer = csv.writer(csvfile)
        if not file_exists:
            writer.writerow(["timestamp", "symbol", "signal", "qty", "price", "regime", "strategy", "pnl"])
        writer.writerow([
            datetime.now().isoformat(),
            symbol,
            signal,
            round(qty, 6),
            round(price, 2),
            regime,
            strategy or "UNKNOWN",
            round(pnl, 2) if pnl is not None else 0
        ])

