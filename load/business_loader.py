import os
import sys
import pandas as pd
import yaml
import mysql.connector

# Add pipeline logger to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "pipeline")))
from logger import get_logger

logger = get_logger("BUSINESS_LOADER")

CLEAN_DATA_DIR = "db/clean"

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

def load_business_data(csv_file_path):
    logger.info(f"Loading data from {csv_file_path} into database")

    df = pd.read_csv(csv_file_path)

    config = load_config()
    db_config = config["database"]

    conn = get_db_connection(db_config)
    cursor = conn.cursor()

    # Create table if not exists
    create_table_query = """
    CREATE TABLE IF NOT EXISTS business_products (
        id INT PRIMARY KEY,
        title VARCHAR(255),
        price FLOAT,
        description TEXT,
        category VARCHAR(100),
        image VARCHAR(255),
        rating_rate FLOAT,
        rating_count INT
    )
    """
    cursor.execute(create_table_query)

    insert_query = """
    REPLACE INTO business_products
    (id, title, price, description, category, image, rating_rate, rating_count)
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    """

    for _, row in df.iterrows():
        cursor.execute(insert_query, (
            int(row["id"]),
            row["title"],
            float(row["price"]),
            row["description"],
            row["category"],
            row["image"],
            float(row["rating.rate"]),
            int(row["rating.count"])
        ))

    conn.commit()
    cursor.close()
    conn.close()

    logger.info("Business data loaded into database successfully")
    print("Business data loaded into database successfully")


if __name__ == "__main__":
    files = sorted([f for f in os.listdir(CLEAN_DATA_DIR) if f.startswith("business_clean")])
    latest_file = os.path.join(CLEAN_DATA_DIR, files[-1])
    load_business_data(latest_file)