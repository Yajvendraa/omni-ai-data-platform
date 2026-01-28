import os
import sys

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.append(os.path.join(BASE_DIR, "extract"))
sys.path.append(os.path.join(BASE_DIR, "transform"))
sys.path.append(os.path.join(BASE_DIR, "load"))
sys.path.append(os.path.join(BASE_DIR, "pipeline"))

from logger import get_logger
from news_extractor import extract_news_data
from news_transformer import transform_news_data
from news_loader import load_news_data

logger = get_logger("NEWS_PIPELINE")

def run_news_pipeline():
    logger.info("News pipeline started")

    raw_file = extract_news_data()
    clean_file = transform_news_data(raw_file)
    load_news_data(clean_file)

    logger.info("News pipeline completed successfully")
    print("News ETL pipeline completed successfully")

if __name__ == "__main__":
    run_news_pipeline()
