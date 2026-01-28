import os
import sys

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.append(os.path.join(BASE_DIR, "pipeline"))

from logger import get_logger
from business_pipeline import run_business_pipeline
from finance_pipeline import run_finance_pipeline
from news_pipeline import run_news_pipeline

logger = get_logger("MASTER_PIPELINE")

def run_master_pipeline():
    logger.info("Master pipeline started")

    run_business_pipeline()
    run_finance_pipeline()
    run_news_pipeline()

    logger.info("Master pipeline completed successfully")
    print("Master ETL pipeline completed successfully")

if __name__ == "__main__":
    run_master_pipeline()
