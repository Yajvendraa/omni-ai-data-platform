from openai import OpenAI
import pandas as pd
import yaml
import mysql.connector

PREDICTION_TABLE = "finance_predictions"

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

def fetch_latest_predictions():
    config = load_config()
    db_config = config["database"]

    conn = get_db_connection(db_config)
    query = f"SELECT * FROM {PREDICTION_TABLE} ORDER BY id DESC LIMIT 10"
    df = pd.read_sql(query, conn)
    conn.close()
    return df

def explain_predictions(df):
    config = load_config()
    api_key = config["apis"]["openai"]

    client = OpenAI(api_key=api_key)

    summary_text = df.to_string(index=False)

    prompt = f"""
You are a financial analyst AI.

Here are recent stock price predictions:

{summary_text}

Explain the trend and what it suggests in simple terms for a beginner.
"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "user", "content": prompt}
        ],
        temperature=0.4
    )

    explanation = response.choices[0].message.content
    return explanation

def main():
    df = fetch_latest_predictions()
    explanation = explain_predictions(df)

    print("AI Explanation:")
    print(explanation)

if __name__ == "__main__":
    main()
