# main.py

import time
import schedule
import logging
from dotenv import load_dotenv
from datetime import datetime

from data.data_fetcher import DataFetcher
from config import ALPACA_API_KEY, ALPACA_SECRET_KEY, ALPACA_BASE_URL
from core.meta_decision import choose_strategy
from utils.logger import log_trade
from utils.cleaner import clean_all_csvs  # ✅ NEW

# Load environment variables
load_dotenv()
print(ALPACA_API_KEY, ALPACA_SECRET_KEY)

# Setup logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

# ✅ Clean historical Yahoo CSVs before anything runs
clean_all_csvs()

# Initialize fetcher
fetcher = DataFetcher(alpaca_key="dummy", alpaca_secret="dummy")

def run_litebot():
    logging.info("Running LiteBot scheduled task...")

    df = fetcher.get_crypto_data("BTC/USD", "1h", 50)
    regime, signal, strategy = choose_strategy(df)
    print(f"Detected regime: {regime}")
    print(f"Generated signal: {signal}")
    print(f"Strategy used: {strategy}")

    if signal == "buy":
        action = "long"
    elif signal == "sell":
        action = "short"
    else:
        action = "hold"

    # Simulate trade execution
    print(f"Strategy decision: {action}")

    # Log trade
    log_trade({
        "timestamp": datetime.now().isoformat(),
        "symbol": "BTC/USD",
        "action": action,
        "strategy": strategy,
        "regime": regime
    })

    print("LiteBot cycle complete. Waiting for next run ⏳")

# Run every 1 minute
schedule.every(1).minutes.do(run_litebot)

# Initial run
run_litebot()

# Scheduler loop
while True:
    schedule.run_pending()
    time.sleep(1)
