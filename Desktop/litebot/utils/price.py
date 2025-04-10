# utils/price.py

import yfinance as yf
import random
import logging

logger = logging.getLogger("LiteBot")

def get_current_price(symbol: str = "BTC-USD") -> float:
    try:
        ticker = yf.Ticker(symbol)
        data = ticker.history(period="1d", interval="1m")
        
        if not data.empty:
            return data["Close"].iloc[-1]
        else:
            raise ValueError("Empty data returned")
    except Exception as e:
        print(f"[WARN] Failed to fetch price for {symbol}: {e}")
        return random.uniform(20000, 30000)  # Simulated fallback price

