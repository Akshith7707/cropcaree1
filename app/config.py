import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env", override=True)


def _env(name, default=""):
    value = os.environ.get(name, default)
    return value.strip().strip('"').strip("'") if value else default


weather_api_key = _env("WEATHER_API_KEY")
groq_api_key = _env("GROQ_API_KEY")
groq_model = _env("GROQ_MODEL", "llama-3.3-70b-versatile")
# Ignore Gemini when Groq is configured (stale OS env vars won't hijack chat)
gemini_api_key = "" if groq_api_key else _env("GEMINI_API_KEY")
gemini_model = _env("GEMINI_MODEL", "gemini-1.5-flash")
flask_secret_key = _env("FLASK_SECRET_KEY", "dev-change-me")
flask_debug = _env("FLASK_DEBUG", "true").lower() in ("1", "true", "yes")
flask_host = _env("FLASK_HOST", "127.0.0.1")
flask_port = int(_env("FLASK_PORT", "5000"))

plant_disease_model_path = _env(
    "PLANT_DISEASE_MODEL_PATH",
    str(BASE_DIR / "models" / "plant_disease_model.pth"),
)
crop_model_path = _env(
    "CROP_MODEL_PATH",
    str(BASE_DIR / "models" / "crop_model.joblib"),
)
