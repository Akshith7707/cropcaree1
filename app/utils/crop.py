from pathlib import Path

import joblib
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from xgboost import XGBClassifier

BASE_DIR = Path(__file__).resolve().parent.parent.parent
DATA_PATH = BASE_DIR / "Data-raw" / "cpdata.csv"
MODEL_PATH = BASE_DIR / "models" / "crop_model.joblib"

_model = None
_label_encoder = None


def _train_model():
    df = pd.read_csv(DATA_PATH)
    features = ["temperature", "humidity", "ph", "rainfall"]
    x = df[features]
    encoder = LabelEncoder()
    y = encoder.fit_transform(df["label"])

    x_train, x_test, y_train, y_test = train_test_split(
        x, y, test_size=0.2, random_state=42, stratify=y
    )

    model = XGBClassifier(
        n_estimators=100,
        max_depth=6,
        learning_rate=0.1,
        eval_metric="mlogloss",
        random_state=42,
    )
    model.fit(x_train, y_train)

    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump({"model": model, "encoder": encoder, "features": features}, MODEL_PATH)
    return model, encoder, features


def _load_model():
    global _model, _label_encoder
    if _model is None:
        if not MODEL_PATH.exists():
            _train_model()
        bundle = joblib.load(MODEL_PATH)
        _model = bundle["model"]
        _label_encoder = bundle["encoder"]
    return _model, _label_encoder


def predict_crop(temperature, humidity, ph, rainfall):
    model, encoder = _load_model()
    sample = pd.DataFrame(
        [[temperature, humidity, ph, rainfall]],
        columns=["temperature", "humidity", "ph", "rainfall"],
    )
    prediction = model.predict(sample)[0]
    return encoder.inverse_transform([prediction])[0]
