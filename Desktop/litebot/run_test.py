import unittest
from unittest.mock import patch
from utils.universe import get_live_midcap_stock_universe, get_live_crypto_universe

class TestLiveUniverse(unittest.TestCase):

    @patch('utils.universe.yf.Ticker')
    def test_live_midcap_stock_universe(self, mock_ticker):
        # Simulate ticker.info for a midcap stock
        mock_instance = mock_ticker.return_value
        mock_instance.info = {"marketCap": 5e9}
        result = get_live_midcap_stock_universe()
        self.assertIn("TSCO", result)  # assuming TSCO is in the static list

    @patch('utils.universe.ccxt.binance')
    def test_live_crypto_universe(self, mock_binance):
        # Create a fake market with sufficient quote volume
        fake_market = {
            'active': True,
            'quoteVolume': 20000000,
            'symbol': 'BTC/USDT'
        }
        mock_exchange = mock_binance.return_value
        mock_exchange.fetch_markets.return_value = [fake_market]
        result = get_live_crypto_universe(min_quote_volume=10000000)
        self.assertIn("BTC-USDT", result)

if __name__ == '__main__':
    unittest.main()
