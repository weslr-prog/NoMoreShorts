import pandas as pd

file_path = "logs/BTC-USD_20250408.csv"

try:
    df = pd.read_csv(file_path)
    print("✅ File loaded successfully!")
    print("📄 Columns:", df.columns.tolist())
    print(df.head())
except FileNotFoundError:
    print(f"❌ File not found at: {file_path}")
except Exception as e:
    print("⚠️ Error reading file:", e)
