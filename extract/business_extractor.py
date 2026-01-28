import requests
import json
import os
from datetime import datetime
import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "pipeline")))
from logger import get_logger


logger = get_logger("BUSINESS_EXTRACTOR")

RAW_DATA_DIR = "db/raw"
os.makedirs(RAW_DATA_DIR, exist_ok=True)

FAKESTORE_URL = "https://fakestoreapi.com/products"

def extract_business_data():
    logger.info("Starting business data extraction from FakeStore API")

    response = requests.get(FAKESTORE_URL)
    response.raise_for_status()

    data = response.json()

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    file_path = os.path.join(RAW_DATA_DIR, f"business_raw_{timestamp}.json")

    with open(file_path, "w") as f:
        json.dump(data, f, indent=2)

    logger.info(f"Business data extracted and saved to {file_path}")
    print(f"Saved business data to {file_path}")

    return file_path


if __name__ == "__main__":
    extract_business_data()
