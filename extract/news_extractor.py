import requests
import json
import os
import sys
from datetime import datetime

# Add pipeline logger to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "pipeline")))
from logger import get_logger

logger = get_logger("NEWS_EXTRACTOR")

RAW_DATA_DIR = "db/raw"
os.makedirs(RAW_DATA_DIR, exist_ok=True)

QUERY = "technology"
LANGUAGE = "en"

def load_api_key():
    import yaml
    with open("config.yaml", "r") as f:
        config = yaml.safe_load(f)
    return config["apis"]["news_api"]

def extract_news_data():
    logger.info("Starting news data extraction from NewsAPI")

    api_key = load_api_key()
    url = (
        f"https://newsapi.org/v2/everything?"
        f"q={QUERY}&language={LANGUAGE}&apiKey={api_key}"
    )

    response = requests.get(url)
    response.raise_for_status()
    data = response.json()

    if "articles" not in data:
        raise ValueError("Unexpected API response from NewsAPI")

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    file_path = os.path.join(RAW_DATA_DIR, f"news_raw_{timestamp}.json")

    with open(file_path, "w") as f:
        json.dump(data, f, indent=2)

    logger.info(f"News data extracted and saved to {file_path}")
    print(f"Saved news data to {file_path}")

    return file_path


if __name__ == "__main__":
    extract_news_data()
