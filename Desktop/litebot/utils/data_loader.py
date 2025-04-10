# utils/data_loader.py

import os
import logging
from typing import List, Dict
from utils.price import get_current_price  # if you need it for live price loading
import yfinance as yf
import pandas as pd

# ✅ Fix: Setup logger
logger = logging.getLogger(__name__)

def load_sample_data(symbol: str, folder: str = "data/yahoo") -> pd.DataFrame:
    # Try both lowercase and uppercase file names
    file_name = f"{symbol.upper()}_sample_data.csv"
    alt_file_name = f"{symbol.lower()}_sample_data.csv"

    file_path = os.path.join(folder, file_name)
    if not os.path.exists(file_path):
        file_path = os.path.join(folder, alt_file_name)
    if not os.path.exists(file_path):
        raise ValueError(f"❌ No data file found for {symbol} in {folder}")

    try:
        df = pd.read_csv(file_path)
        
        # If timestamp column exists, set it as index
        if 'timestamp' in df.columns:
            df['timestamp'] = pd.to_datetime(df['timestamp'], errors='coerce')
            df.set_index('timestamp', inplace=True)
        elif df.index.dtype != 'datetime64[ns]':
            # Create artificial timestamps if missing
            df.index = pd.date_range(start="2023-01-01", periods=len(df), freq='1d')

        # Normalize column names
        df.columns = [col.lower() for col in df.columns]
        expected_cols = ['open', 'high', 'low', 'close', 'volume']
        df = df[[col for col in expected_cols if col in df.columns]]

        return df.dropna()

    except Exception as e:
        raise ValueError(f"Error loading data from {file_path}: {e}")



def load_data_for_symbols(symbols: List[str], period="6mo", interval="1d") -> Dict[str, pd.DataFrame]:
    data_dict = {}
    bad_tickers = {"NEWR", "XYZ", "RXT", "NVCR"}

    for symbol in symbols:
        if symbol in bad_tickers:
            logger.warning(f"⚠️ Skipping bad ticker: {symbol}")
            continue

        try:
            ticker = yf.Ticker(symbol)
            data = ticker.history(period=period, interval=interval, auto_adjust=True)

            if data.empty:
                logger.warning(f"⚠️ Skipping {symbol}, data is empty")
                continue

            # Normalize column names
            data.columns = [col.lower() for col in data.columns]

            if 'close' not in data.columns or 'volume' not in data.columns:
                logger.warning(f"⚠️ Skipping {symbol}, missing 'close' or 'volume' columns")
                continue

            data.dropna(subset=['close', 'volume'], inplace=True)

            if data['volume'].isnull().all() or (data['volume'] <= 0).all():
                logger.warning(f"⚠️ Skipping {symbol}, volume column is invalid or zero")
                continue

            data_dict[symbol] = data
            logger.info(f"✅ Loaded {len(data)} rows for {symbol}")

        except Exception as e:
            logger.warning(f"⚠️ Failed to load data for {symbol}: {e}")

    return data_dict


def load_crypto_data(symbol='BTC-USD', start='2022-01-01', end='2023-01-01'):
    df = yf.download(symbol, start=start, end=end, interval='1d', group_by='ticker')

    print(f"Type returned by yf.download: {type(df)}")
    print(f"Columns before cleaning: {df.columns.tolist()}")

    if not isinstance(df, pd.DataFrame) or df.empty:
        print("No valid data returned.")
        return pd.DataFrame()

    # Flatten multi-index columns if needed
    if isinstance(df.columns[0], tuple):
        df.columns = [col[1].lower() for col in df.columns]  # Get 'open', 'close', etc.
    else:
        df.columns = [col.lower() for col in df.columns]

    # Only keep expected columns
    expected_cols = ['open', 'high', 'low', 'close', 'volume']
    df = df[[col for col in expected_cols if col in df.columns]]

    df.dropna(inplace=True)
    return df
