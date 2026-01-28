import os
import sys

# Add project folders to path
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.append(os.path.join(BASE_DIR, "extract"))
sys.path.append(os.path.join(BASE_DIR, "transform"))
sys.path.append(os.path.join(BASE_DIR, "load"))
sys.path.append(os.path.join(BASE_DIR, "pipeline"))

from logger import get_logger
from business_extractor import extract_business_data
from business_transformer import transform_business_data
from business_loader import load_business_data

logger = get_logger("BUSINESS_PIPELINE")

def run_business_pipeline():
    logger.info("Business pipeline started")

    raw_file = extract_business_data()
    clean_file = transform_business_data(raw_file)
    load_business_data(clean_file)

    logger.info("Business pipeline completed successfully")
    print("Business ETL pipeline completed successfully")

if __name__ == "__main__":
    run_business_pipeline()
