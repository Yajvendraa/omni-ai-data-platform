import json
import os
import sys
import pandas as pd

# Add pipeline logger to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "pipeline")))
from logger import get_logger

logger = get_logger("FINANCE_TRANSFORMER")

RAW_DATA_DIR = "db/raw"
CLEAN_DATA_DIR = "db/clean"
os.makedirs(CLEAN_DATA_DIR, exist_ok=True)

def transform_finance_data(raw_file_path):
    logger.info(f"Starting finance transformation for {raw_file_path}")

    with open(raw_file_path, "r") as f:
        data = json.load(f)

    time_series = data["Time Series (Daily)"]

    df = pd.DataFrame.from_dict(time_series, orient="index")
    df.reset_index(inplace=True)
    df.rename(columns={"index": "date"}, inplace=True)

    # Convert columns to proper types
    df["date"] = pd.to_datetime(df["date"])
    df["1. open"] = df["1. open"].astype(float)
    df["2. high"] = df["2. high"].astype(float)
    df["3. low"] = df["3. low"].astype(float)
    df["4. close"] = df["4. close"].astype(float)
    df["5. volume"] = df["5. volume"].astype(int)

    # Rename columns
    df.columns = ["date", "open", "high", "low", "close", "volume"]

    df = df.sort_values("date")

    clean_file_name = os.path.basename(raw_file_path).replace("raw", "clean")
    clean_file_path = os.path.join(CLEAN_DATA_DIR, clean_file_name.replace(".json", ".csv"))

    df.to_csv(clean_file_path, index=False)

    logger.info(f"Finance data transformed and saved to {clean_file_path}")
    print(f"Saved cleaned finance data to {clean_file_path}")

    return clean_file_path


if __name__ == "__main__":
    files = sorted([f for f in os.listdir(RAW_DATA_DIR) if f.startswith("finance_raw")])
    latest_file = os.path.join(RAW_DATA_DIR, files[-1])
    transform_finance_data(latest_file)
