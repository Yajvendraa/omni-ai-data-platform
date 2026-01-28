import os
import sys
import pandas as pd
import yaml
import mysql.connector
import numpy as np

# Add pipeline logger to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "pipeline")))
from logger import get_logger

logger = get_logger("NEWS_LOADER")

CLEAN_DATA_DIR = "db/clean"
TABLE_NAME = "news_articles"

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

def clean_value(val):
    if pd.isna(val):
        return None
    return val

def load_news_data(csv_file_path):
    logger.info(f"Loading news data from {csv_file_path} into database")

    df = pd.read_csv(csv_file_path)

    # Replace NaN with None
    df = df.replace({np.nan: None})

    config = load_config()
    db_config = config["database"]

    conn = get_db_connection(db_config)
    cursor = conn.cursor()

    create_table_query = f"""
    CREATE TABLE IF NOT EXISTS {TABLE_NAME} (
        id INT AUTO_INCREMENT PRIMARY KEY,
        source VARCHAR(150),
        author VARCHAR(150),
        title TEXT,
        description TEXT,
        publishedat DATETIME,
        url TEXT
    )
    """
    cursor.execute(create_table_query)

    insert_query = f"""
    INSERT INTO {TABLE_NAME}
    (source, author, title, description, publishedat, url)
    VALUES (%s, %s, %s, %s, %s, %s)
    """

    for _, row in df.iterrows():
        cursor.execute(insert_query, (
            clean_value(row["source"]),
            clean_value(row["author"]),
            clean_value(row["title"]),
            clean_value(row["description"]),
            clean_value(row["publishedat"]),
            clean_value(row["url"])
        ))

    conn.commit()
    cursor.close()
    conn.close()

    logger.info("News data loaded into database successfully")
    print("News data loaded into database successfully")


if __name__ == "__main__":
    files = sorted([f for f in os.listdir(CLEAN_DATA_DIR) if f.startswith("news_clean")])
    latest_file = os.path.join(CLEAN_DATA_DIR, files[-1])
    load_news_data(latest_file)
