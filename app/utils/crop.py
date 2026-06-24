from pathlib import Path

import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier

BASE_DIR = Path(__file__).resolve().parent.parent.parent
MODEL_PATH = BASE_DIR / "models" / "crop_model.joblib"

_model = None
_label_encoder = None


def _load_model():
    global _model, _label_encoder
    if _model is None:
        if not MODEL_PATH.exists():
            raise FileNotFoundError(
                "Crop model not found. Run: python scripts/retrain_crop_model.py"
            )
        bundle = joblib.load(MODEL_PATH)
        _model = bundle["model"]
        _label_encoder = bundle["encoder"]
    return _model, _label_encoder


def predict_crop(temperature, humidity, ph, rainfall):
    model, encoder = _load_model()
    sample = np.array([[temperature, humidity, ph, rainfall]])
    prediction = model.predict(sample)[0]
    return encoder.inverse_transform([prediction])[0]
