# data/data_fetcher.py

import logging
import pandas as pd
import yfinance as yf 
from datetime import datetime, timedelta
from alpaca.data.historical import CryptoHistoricalDataClient
from alpaca.data.requests import CryptoBarsRequest
from alpaca.data.timeframe import TimeFrame
from alpaca.common.exceptions import APIError

Logger = logging.getLogger(__name__)

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class DataFetcher:
    def __init__(self, alpaca_key, alpaca_secret):
        self.alpaca_crypto_client = CryptoHistoricalDataClient(alpaca_key, alpaca_secret)
        logging.info("Alpaca API initialized.")

    def get_crypto_data(self, symbol, timeframe="1h", limit=200):
        try:
            logging.info(f"Fetching Alpaca crypto data for {symbol}")
            end = datetime.utcnow()
            start = end - timedelta(hours=limit)

            tf = TimeFrame.Hour if timeframe == "1h" else TimeFrame.Day  # you can add more mappings if needed

            request = CryptoBarsRequest(
                symbol_or_symbols=symbol,
                timeframe=tf,
                start=start,
                end=end
            )
            bars = self.alpaca_crypto_client.get_crypto_bars(request).df
            if bars.empty:
                raise ValueError("No data returned from Alpaca.")
            df = bars.xs(symbol, level=0)
            df = self._normalize_data(df)
            return df
        except Exception as e:
            logging.warning(f"Alpaca crypto failed, falling back to Yahoo Finance: {e}")
            return self._fetch_crypto_yf(symbol, timeframe, limit)

    def _fetch_crypto_yf(self, symbol, timeframe="1h", limit=200):
        try:
            logging.info(f"Fetching Yahoo Finance crypto data for {symbol}")
            yf_symbol = symbol.replace("/", "-")
            end = datetime.utcnow()
            start = end - timedelta(hours=limit)

            df = yf.download(
                yf_symbol,
                start=start,
                end=end,
                interval=timeframe,
                auto_adjust=False,
                progress=False
            )

            if df.empty:
                raise ValueError("Yahoo Finance returned no data.")
            df = self._normalize_data(df)
            return df
        except Exception as e:
            logging.error(f"Yahoo Finance crypto data fetch failed: {e}")
            return pd.DataFrame()

    def _normalize_data(self, df):
        try:
            # Clean column names (handle tuple column names from Yahoo Finance)
            df.columns = [
                col.lower() if isinstance(col, str) else str(col[0]).lower()
                for col in df.columns
            ]
            df.index.name = 'timestamp'

            required_cols = ['open', 'high', 'low', 'close', 'volume']
            if not all(col in df.columns for col in required_cols):
                raise ValueError(f"Missing required columns. Found: {df.columns}")

            df = df[required_cols].dropna()
            df = df.sort_index()
            return df
        except Exception as e:
            logging.warning(f"Data normalization failed: {e}")
            return pd.DataFrame()

