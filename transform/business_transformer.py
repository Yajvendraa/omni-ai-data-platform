import json
import os
import sys
import pandas as pd

# Add pipeline logger to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "pipeline")))
from logger import get_logger

logger = get_logger("BUSINESS_TRANSFORMER")

RAW_DATA_DIR = "db/raw"
CLEAN_DATA_DIR = "db/clean"
os.makedirs(CLEAN_DATA_DIR, exist_ok=True)

def flatten_json(records):
    df = pd.json_normalize(records)
    return df

def transform_business_data(raw_file_path):
    logger.info(f"Starting transformation for {raw_file_path}")

    with open(raw_file_path, "r") as f:
        data = json.load(f)

    # Flatten nested JSON (rating, etc.)
    df = flatten_json(data)

    # Basic cleaning
    df = df.drop_duplicates(subset=["id"])
    df = df.fillna(0)

    # Rename columns for consistency
    df.columns = [col.lower().replace(" ", "_") for col in df.columns]

    clean_file_name = os.path.basename(raw_file_path).replace("raw", "clean")
    clean_file_path = os.path.join(CLEAN_DATA_DIR, clean_file_name.replace(".json", ".csv"))

    df.to_csv(clean_file_path, index=False)

    logger.info(f"Business data transformed and saved to {clean_file_path}")
    print(f"Saved cleaned business data to {clean_file_path}")

    return clean_file_path


if __name__ == "__main__":
    files = sorted([f for f in os.listdir(RAW_DATA_DIR) if f.startswith("business_raw")])
    latest_file = os.path.join(RAW_DATA_DIR, files[-1])
    transform_business_data(latest_file)
