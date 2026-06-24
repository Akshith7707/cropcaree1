"""Retrain crop model (run locally). Requires pandas + scikit-learn."""

import sys
from pathlib import Path

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "app"))

DATA_PATH = ROOT / "Data-raw" / "cpdata.csv"
MODEL_PATH = ROOT / "models" / "crop_model.joblib"


def main():
    df = pd.read_csv(DATA_PATH)
    features = ["temperature", "humidity", "ph", "rainfall"]
    x = df[features]
    encoder = LabelEncoder()
    y = encoder.fit_transform(df["label"])

    x_train, x_test, y_train, y_test = train_test_split(
        x, y, test_size=0.2, random_state=42, stratify=y
    )

    model = RandomForestClassifier(
        n_estimators=100,
        max_depth=12,
        random_state=42,
        n_jobs=-1,
    )
    model.fit(x_train, y_train)
    accuracy = model.score(x_test, y_test)
    print(f"Validation accuracy: {accuracy:.4f}")

    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump({"model": model, "encoder": encoder, "features": features}, MODEL_PATH)
    print(f"Saved to {MODEL_PATH}")


if __name__ == "__main__":
    main()
