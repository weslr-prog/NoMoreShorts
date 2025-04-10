# utils/email_alerts.py

import smtplib
import logging
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)

EMAIL_USER = os.getenv("EMAIL_USER")
EMAIL_PASS = os.getenv("EMAIL_PASS")
EMAIL_TO = os.getenv("EMAIL_TO")  # Where alerts go

def send_trade_email(symbol, signal, qty, price, regime):
    print(f"📭 Email alert skipped for {symbol} ({signal}) at ${price:.2f}")
    # You can enable real email alerts later by restoring the original function.

