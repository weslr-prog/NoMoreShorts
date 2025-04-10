# utils/cleaner.py
import pandas as pd
import os
import shutil
import logging
import glob

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

def clean_csv(file_path: str, backup: bool = True):
    try:
        logging.info(f"🧼 Cleaning {file_path}...")

        if backup:
            backup_path = file_path + ".bak"
            shutil.copy(file_path, backup_path)
            logging.info(f"🗃️  Backup created: {backup_path}")

        df = pd.read_csv(file_path)
        df.columns = [col.lower().strip().replace("adj close", "close") for col in df.columns]

        required_cols = ['open', 'high', 'low', 'close', 'volume']
        df = df[[col for col in required_cols if col in df.columns]]

        df = df.apply(pd.to_numeric, errors='coerce')
        df = df.dropna(subset=["close", "volume"])

        df.to_csv(file_path, index=False)
        logging.info(f"✅ Cleaned and saved: {file_path}")

    except Exception as e:
        logging.error(f"❌ Error cleaning {file_path}: {e}")

def clean_all_csvs(directory="data/yahoo"):
    csv_files = glob.glob(os.path.join(directory, "*.csv"))
    logging.info(f"📁 Found {len(csv_files)} CSV files to clean in {directory}")
    for file_path in csv_files:
        clean_csv(file_path)
