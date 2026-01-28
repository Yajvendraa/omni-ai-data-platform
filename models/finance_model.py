import os
import pandas as pd
import joblib
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error

FEATURE_FILE = "db/features/finance_features.csv"
MODEL_DIR = "models/saved"
os.makedirs(MODEL_DIR, exist_ok=True)

def train_finance_model():
    df = pd.read_csv(FEATURE_FILE)

    # Target: next day close price
    df["target"] = df["close"].shift(-1)
    df = df.dropna()

    features = ["open", "high", "low", "close", "volume", "return", "ma_5", "ma_10", "volatility"]
    X = df[features]
    y = df["target"]

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, shuffle=False)

    model = RandomForestRegressor(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)

    preds = model.predict(X_test)
    mae = mean_absolute_error(y_test, preds)
    print(f"Model MAE: {mae}")

    model_path = os.path.join(MODEL_DIR, "finance_model.pkl")
    joblib.dump(model, model_path)

    print(f"Finance model saved to {model_path}")
    return model_path


if __name__ == "__main__":
    train_finance_model()
