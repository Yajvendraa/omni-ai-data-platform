import os
import sys
import pandas as pd
import yaml
import mysql.connector

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "pipeline")))
from logger import get_logger

logger = get_logger("FINANCE_FEATURES")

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

def create_finance_features():
    logger.info("Starting finance feature engineering")

    config = load_config()
    db_config = config["database"]

    conn = get_db_connection(db_config)

    query = "SELECT * FROM finance_prices ORDER BY date"
    df = pd.read_sql(query, conn)
    conn.close()

    # Feature engineering
    df["return"] = df["close"].pct_change()
    df["ma_5"] = df["close"].rolling(window=5).mean()
    df["ma_10"] = df["close"].rolling(window=10).mean()
    df["volatility"] = df["return"].rolling(window=5).std()

    df = df.dropna()

    FEATURE_DIR = "db/features"
    os.makedirs(FEATURE_DIR, exist_ok=True)

    feature_file = os.path.join(FEATURE_DIR, "finance_features.csv")
    df.to_csv(feature_file, index=False)

    logger.info(f"Finance features saved to {feature_file}")
    print(f"Finance features saved to {feature_file}")

    return feature_file


if __name__ == "__main__":
    create_finance_features()
