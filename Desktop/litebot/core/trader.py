# core/trader.py

import logging
import alpaca_trade_api as tradeapi  # Only used for real trading, safe to leave
from utils.universe import get_midcap_stock_universe
from utils.data_loader import load_data_for_symbols
from core.pre_filter import apply_prefilters
from core.meta_decision import choose_strategy
from core.trade_executor import execute_trade
from core.trade_logger import log_trade
from utils.email_alerts import send_trade_email
from utils.logger import logger

logger = logging.getLogger(__name__)

class Trader:
    def __init__(self, key: str, secret: str, base_url: str):
        self.api = tradeapi.REST(key, secret, base_url, api_version='v2')
        logger.info("Paper trading API initialized.")

    def place_order(self, symbol: str, side: str, qty: float = 0.01):
        try:
            logging.info(f"[SIMULATION] Would place {side.upper()} order for {qty} {symbol}")
            # Simulated only — no actual API call
        except Exception as e:
            logging.error(f"[SIMULATION ERROR] {e}")

    def run_trading_cycle(self):
        logger.info("🚀 Starting LiteBot trading cycle...")

        universe = get_midcap_stock_universe()
        data = load_data_for_symbols(universe)

        sector_map = {sym: "MidCap" for sym in universe}
        active_sectors = ["MidCap"]
        regime = None

        filtered_symbols = apply_prefilters(universe, data, sector_map, active_sectors, regime)

        for symbol in filtered_symbols:
            df = data.get(symbol)
            if df is None or df.empty or len(df) < 20:
                continue

            print(f"🧠 Evaluating trade for: {symbol}")

            # Use full DataFrame, simulate *only* the last bar (like a live signal)
            regime, signals, strategy_name = choose_strategy(df)

            if signals is None or signals.empty:
                continue

            last_signal = signals.iloc[-1]

            if last_signal["signal"] not in ["buy", "sell"]:
                continue

            logger.info(f"{symbol} | Regime: {regime} | Strategy: {strategy_name} | Signal: {last_signal['signal']}")

            # Simulated trade execution
            trade_result = execute_trade(symbol, last_signal["signal"])
            price = trade_result.get("price", 0.0)
            qty = trade_result.get("qty", 0.01)

            log_trade(symbol, last_signal["signal"], qty, price, regime)
            send_trade_email(symbol, last_signal["signal"], qty, price, regime)

            print(f"📧 Email alert sent for {symbol} ({last_signal['signal']}) at ${price:.2f}")

        logger.info("✅ Trading simulation cycle complete.")

