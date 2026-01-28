import json
import os
import sys
import pandas as pd

# Add pipeline logger to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "pipeline")))
from logger import get_logger

logger = get_logger("NEWS_TRANSFORMER")

RAW_DATA_DIR = "db/raw"
CLEAN_DATA_DIR = "db/clean"
os.makedirs(CLEAN_DATA_DIR, exist_ok=True)

def transform_news_data(raw_file_path):
    logger.info(f"Starting news transformation for {raw_file_path}")

    with open(raw_file_path, "r") as f:
        data = json.load(f)

    articles = data["articles"]

    df = pd.DataFrame(articles)

    # Select important columns
    df = df[["source", "author", "title", "description", "publishedAt", "url"]]

    # Flatten source column
    df["source"] = df["source"].apply(lambda x: x["name"] if isinstance(x, dict) else x)

    # Convert date
    df["publishedAt"] = pd.to_datetime(df["publishedAt"])

    # Clean text fields
    df["title"] = df["title"].fillna("").str.strip()
    df["description"] = df["description"].fillna("").str.strip()

    df = df.drop_duplicates(subset=["title"])

    df.columns = [col.lower() for col in df.columns]

    clean_file_name = os.path.basename(raw_file_path).replace("raw", "clean")
    clean_file_path = os.path.join(CLEAN_DATA_DIR, clean_file_name.replace(".json", ".csv"))

    df.to_csv(clean_file_path, index=False)

    logger.info(f"News data transformed and saved to {clean_file_path}")
    print(f"Saved cleaned news data to {clean_file_path}")

    return clean_file_path


if __name__ == "__main__":
    files = sorted([f for f in os.listdir(RAW_DATA_DIR) if f.startswith("news_raw")])
    latest_file = os.path.join(RAW_DATA_DIR, files[-1])
    transform_news_data(latest_file)
