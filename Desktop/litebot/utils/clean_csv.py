import pandas as pd
import os
import shutil
import logging
import glob
import logging

logger = logging.getLogger("LiteBot")

# Setup logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

def clean_csv(file_path: str, backup: bool = True):
    try:
        logging.info(f"🧼 Cleaning {file_path}...")

        if backup:
            backup_path = file_path + ".bak"
            shutil.copy(file_path, backup_path)
            logging.info(f"🗃️  Backup created: {backup_path}")

        df = pd.read_csv(file_path)

        # Add timestamp column if missing
        if 'timestamp' not in df.columns:
            df.insert(0, 'timestamp', pd.date_range(end=pd.Timestamp.now(), periods=len(df), freq='1D'))

        # Normalize column names
        df.columns = [col.lower().strip().replace("adj close", "close") for col in df.columns]

        # Keep only required columns
        required_cols = ['timestamp', 'open', 'high', 'low', 'close', 'volume']
        df = df[[col for col in required_cols if col in df.columns]]

        # Convert to numeric where needed
        for col in ['open', 'high', 'low', 'close', 'volume']:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors='coerce')

        df = df.dropna(subset=["close", "volume"])

        if df.empty:
            raise ValueError("DataFrame is empty after cleaning")

        df.to_csv(file_path, index=False)
        logging.info(f"✅ Cleaned and saved: {file_path}")

    except Exception as e:
        logging.error(f"❌ Error cleaning {file_path}: {e}")

def clean_all_csvs():
    csv_files = glob.glob("data/yahoo/*.csv")
    logging.info(f"📁 Found {len(csv_files)} CSV files to clean.")
    for file_path in csv_files:
        clean_csv(file_path)

if __name__ == "__main__":
    clean_all_csvs()
