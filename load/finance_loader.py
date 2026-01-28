import os
import sys
import pandas as pd
import yaml
import mysql.connector

# Add pipeline logger to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "pipeline")))
from logger import get_logger

logger = get_logger("FINANCE_LOADER")

CLEAN_DATA_DIR = "db/clean"
TABLE_NAME = "finance_prices"

def load_config():
    with open("config.yaml", "r") as f:
        return yaml.safe_load(f)

def get_db_connection(db_config):
    return mysql.connector.connect(
        host=db_config["host"],
        user=db_config["user"],
        password=db_config["password"],
        database=db_config["name"],
        port=db_config["port"]
    )

def load_finance_data(csv_file_path):
    logger.info(f"Loading finance data from {csv_file_path} into database")

    df = pd.read_csv(csv_file_path)

    config = load_config()
    db_config = config["database"]

    conn = get_db_connection(db_config)
    cursor = conn.cursor()

    create_table_query = f"""
    CREATE TABLE IF NOT EXISTS {TABLE_NAME} (
        date DATE PRIMARY KEY,
        open FLOAT,
        high FLOAT,
        low FLOAT,
        close FLOAT,
        volume BIGINT
    )
    """
    cursor.execute(create_table_query)

    insert_query = f"""
    REPLACE INTO {TABLE_NAME}
    (date, open, high, low, close, volume)
    VALUES (%s, %s, %s, %s, %s, %s)
    """

    for _, row in df.iterrows():
        cursor.execute(insert_query, (
            row["date"],
            float(row["open"]),
            float(row["high"]),
            float(row["low"]),
            float(row["close"]),
            int(row["volume"])
        ))

    conn.commit()
    cursor.close()
    conn.close()

    logger.info("Finance data loaded into database successfully")
    print("Finance data loaded into database successfully")


if __name__ == "__main__":
    files = sorted([f for f in os.listdir(CLEAN_DATA_DIR) if f.startswith("finance_clean")])
    latest_file = os.path.join(CLEAN_DATA_DIR, files[-1])
    load_finance_data(latest_file)
