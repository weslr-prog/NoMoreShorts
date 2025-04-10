# test.py
from core.trader import Trader

KEY = "PK2WVO4ND4LBOLQ24CG9"
SECRET = "tW7INDFevZcorrXFhjq3u46nFx7NbPRxsW5B1D9O"
BASE_URL = "https://paper-api.alpaca.markets"

bot = Trader(KEY, SECRET, BASE_URL)
bot.run_trading_cycle()
