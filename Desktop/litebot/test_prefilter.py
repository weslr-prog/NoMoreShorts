# test_prefilter.py

import pandas as pd
import numpy as np
from core.pre_filter import apply_prefilters

# === Simulated sample data ===
symbols = ['AAPL', 'MSFT', 'TSLA', 'NVDA', 'XYZ']

# Simulate fake daily price and volume data (e.g. 10 days)
def make_fake_data(seed=0):
    np.random.seed(seed)
    prices = np.cumsum(np.random.randn(10)) + 100
    volume = np.random.randint(100_000, 2_000_000, size=10)
    return pd.DataFrame({'close': prices, 'volume': volume})

# Dictionary of data for each symbol
data_dict = {
    'AAPL': make_fake_data(1),
    'MSFT': make_fake_data(2),
    'TSLA': make_fake_data(3),
    'NVDA': make_fake_data(4),
    'XYZ': make_fake_data(5),  # Should be filtered out if sector is missing
}

# === Sector map (usually from a data file or API) ===
sector_map = {
    'AAPL': 'Technology',
    'MSFT': 'Technology',
    'TSLA': 'Automotive',
    'NVDA': 'Technology',
    # 'XYZ' intentionally left out
}

# === Active sectors (choose which sectors are in play) ===
active_sectors = ['Technology']

# === Dummy regime (you can change this later for regime-aware filtering) ===
regime = 'bull'

# === Run test ===
filtered_symbols = apply_prefilters(
    symbols=symbols,
    data_dict=data_dict,
    sector_map=sector_map,
    active_sectors=active_sectors,
    regime=regime
)

print("\n✅ Final selected symbols:", filtered_symbols)
