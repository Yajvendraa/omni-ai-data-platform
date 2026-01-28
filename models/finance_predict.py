import os
import pandas as pd
import joblib
import yaml
import mysql.connector

FEATURE_FILE = "db/features/finance_features.csv"
MODEL_PATH = "models/saved/finance_model.pkl"

TABLE_NAME = "finance_predictions"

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

def run_prediction():
    df = pd.read_csv(FEATURE_FILE)

    features = ["open", "high", "low", "close", "volume", "return", "ma_5", "ma_10", "volatility"]
    X = df[features]

    model = joblib.load(MODEL_PATH)
    preds = model.predict(X)

    df["predicted_next_close"] = preds

    config = load_config()
    db_config = config["database"]

    conn = get_db_connection(db_config)
    cursor = conn.cursor()

    create_table_query = f"""
    CREATE TABLE IF NOT EXISTS {TABLE_NAME} (
        id INT AUTO_INCREMENT PRIMARY KEY,
        date DATE,
        predicted_next_close FLOAT
    )
    """
    cursor.execute(create_table_query)

    insert_query = f"""
    INSERT INTO {TABLE_NAME} (date, predicted_next_close)
    VALUES (%s, %s)
    """

    for _, row in df.iterrows():
        cursor.execute(insert_query, (
            row["date"],
            float(row["predicted_next_close"])
        ))

    conn.commit()
    cursor.close()
    conn.close()

    print("Finance predictions stored in database successfully")

if __name__ == "__main__":
    run_prediction()
