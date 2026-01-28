import os
import sys

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.append(os.path.join(BASE_DIR, "extract"))
sys.path.append(os.path.join(BASE_DIR, "transform"))
sys.path.append(os.path.join(BASE_DIR, "load"))
sys.path.append(os.path.join(BASE_DIR, "pipeline"))

from logger import get_logger
from finance_extractor import extract_finance_data
from finance_transformer import transform_finance_data
from finance_loader import load_finance_data

logger = get_logger("FINANCE_PIPELINE")

def run_finance_pipeline():
    logger.info("Finance pipeline started")

    raw_file = extract_finance_data()
    clean_file = transform_finance_data(raw_file)
    load_finance_data(clean_file)

    logger.info("Finance pipeline completed successfully")
    print("Finance ETL pipeline completed successfully")

if __name__ == "__main__":
    run_finance_pipeline()
