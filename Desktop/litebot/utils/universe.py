# utils/universe.py

import logging
import yfinance as yf
import ccxt

logger = logging.getLogger("LiteBot")

def get_midcap_stock_universe():
    """
    Returns a static list of US mid-cap stocks (~$2B to $10B market cap).
    Replace with API/screener in the future.
    """
    return [
        'TSCO',  # Tractor Supply
        'MPWR',  # Monolithic Power
        'AXON',  # Axon Enterprise
        'ENPH',  # Enphase Energy
        'BLDR',  # Builders FirstSource
        'CROX',  # Crocs
        'FND',   # Floor & Decor
        'RBLX',  # Roblox
        'WING',  # Wingstop
        'BILL',  # Bill.com
        'ALGN',  # Align Technology
        'NVCR',  # Novocure
        'NEWR',  # New Relic
        'APPF',  # AppFolio
        'RXT',   # Rackspace Technology
    ]

def get_live_midcap_stock_universe():
    """
    Uses live market data to verify midcap conditions.
    Only stocks within $2B to $10B in market cap will be returned.
    """
    static_universe = get_midcap_stock_universe()
    live_stocks = []
    for symbol in static_universe:
        try:
            ticker = yf.Ticker(symbol)
            info = ticker.info
            market_cap = info.get("marketCap", 0)
            if 2e9 <= market_cap <= 10e9:
                live_stocks.append(symbol)
            else:
                logger.debug(f"[Live Universe] {symbol} rejected: market_cap={market_cap}")
        except Exception as e:
            logger.error(f"[Live Universe] Error fetching data for {symbol}: {e}")
    logger.info(f"[Live Universe] Selected {len(live_stocks)} midcap stocks based on live data.")
    return live_stocks


def get_crypto_universe():
    """
    Returns a static universe of top crypto symbols.
    """
    return [
        'BTC/USDT', 'ETH/USDT', 'SOL/USDT', 'ADA/USDT', 'AVAX/USDT',
        'LTC/USDT', 'XRP/USDT', 'DOGE/USDT', 'MATIC/USDT', 'LINK/USDT'
    ]

def get_live_crypto_universe(min_quote_volume=10000000):
    """
    Uses live market data via ccxt to filter for cryptos with high trading volume.
    Only symbols with quote volume above the specified threshold are returned.
    """
    exchange = ccxt.binance({
        'enableRateLimit': True,
    })

    try:
        markets = exchange.fetch_markets()
    except Exception as e:
        logger.error(f"[Live Universe] Error fetching crypto markets: {e}")
        return []

    live_symbols = []
    # Standardize symbols to match our internal format (e.g., BTC-USDT)
    for market in markets:
        try:
            if market['active'] and market.get('quoteVolume', 0) >= min_quote_volume:
                symbol = market['symbol'].replace('/', '-')
                live_symbols.append(symbol)
        except Exception as e:
            logger.warning(f"[Live Universe] Skipping market {market.get('symbol', 'unknown')} due to error: {e}")
    logger.info(f"[Live Universe] Selected {len(live_symbols)} crypto symbols based on live data.")
    return live_symbols