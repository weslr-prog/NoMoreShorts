# litebot/config.py

import os
import logging
from dotenv import load_dotenv

Logger = logging.getLogger("LiteBot")

# Load .env file
load_dotenv()

# Environment Variables
ALPACA_API_KEY = os.getenv("ALPACA_API_KEY")
ALPACA_SECRET_KEY = os.getenv("ALPACA_SECRET_KEY")
ALPACA_BASE_URL = os.getenv("ALPACA_BASE_URL")
