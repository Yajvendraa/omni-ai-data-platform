import requests
import json
import os
import sys
from datetime import datetime

# Add pipeline logger to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "pipeline")))
from logger import get_logger

logger = get_logger("FINANCE_EXTRACTOR")

RAW_DATA_DIR = "db/raw"
os.makedirs(RAW_DATA_DIR, exist_ok=True)

# Alpha Vantage settings
SYMBOL = "AAPL"
FUNCTION = "TIME_SERIES_DAILY"

def load_api_key():
    import yaml
    with open("config.yaml", "r") as f:
        config = yaml.safe_load(f)
    return config["apis"]["alpha_vantage"]

def extract_finance_data():
    logger.info("Starting finance data extraction from Alpha Vantage")

    api_key = load_api_key()
    url = (
        f"https://www.alphavantage.co/query?"
        f"function={FUNCTION}&symbol={SYMBOL}&apikey={api_key}"
    )

    response = requests.get(url)
    response.raise_for_status()
    data = response.json()

    if "Time Series (Daily)" not in data:
        raise ValueError("Unexpected API response. Check API key or rate limits.")

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    file_path = os.path.join(RAW_DATA_DIR, f"finance_raw_{timestamp}.json")

    with open(file_path, "w") as f:
        json.dump(data, f, indent=2)

    logger.info(f"Finance data extracted and saved to {file_path}")
    print(f"Saved finance data to {file_path}")

    return file_path


if __name__ == "__main__":
    extract_finance_data()
