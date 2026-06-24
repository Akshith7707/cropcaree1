"""End-to-end smoke tests for CROPCARE (run from project root)."""

import io
import sys
from pathlib import Path

import requests
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
APP_DIR = ROOT / "app"
sys.path.insert(0, str(APP_DIR))

BASE_URL = "http://127.0.0.1:5000"


def test_homepage():
    r = requests.get(BASE_URL, timeout=10)
    assert r.status_code == 200, f"homepage failed: {r.status_code}"
    assert "CROPCARE" in r.text
    print("[PASS] Homepage loads")


def test_crop_manual():
    r = requests.post(
        BASE_URL,
        data={
            "form_type": "crop",
            "temperature": "25",
            "humidity": "80",
            "ph": "6.5",
            "rainfall": "200",
        },
        timeout=30,
    )
    assert r.status_code == 200
    assert "Recommended crop" in r.text
    print("[PASS] Crop recommendation (manual weather)")


def test_fertilizer():
    r = requests.post(
        BASE_URL,
        data={
            "form_type": "fertilizer",
            "crop": "rice",
            "nitrogen": "90",
            "phosphorus": "30",
            "potassium": "30",
        },
        timeout=30,
    )
    assert r.status_code == 200
    assert "Nitrogen" in r.text
    print("[PASS] Fertilizer advice")


def test_disease_lookup():
    r = requests.post(
        BASE_URL,
        data={
            "form_type": "disease",
            "disease": "Tomato___Early_blight",
        },
        timeout=30,
    )
    assert r.status_code == 200
    assert "Early Blight" in r.text
    print("[PASS] Disease manual lookup")


def test_disease_image():
    img = Image.new("RGB", (256, 256), color=(34, 139, 34))
    buf = io.BytesIO()
    img.save(buf, format="JPEG")
    buf.seek(0)
    r = requests.post(
        BASE_URL,
        data={"form_type": "disease_image"},
        files={"leaf_image": ("leaf.jpg", buf, "image/jpeg")},
        timeout=60,
    )
    assert r.status_code == 200
    assert "Prediction" in r.text
    print("[PASS] Disease image upload")


def test_weather_api():
    from utils.weather import fetch_weather

    data, err = fetch_weather("London")
    if err:
        print(f"[WARN] Weather API: {err}")
        return
    assert "temperature" in data
    print(f"[PASS] Weather API: {data['city']} {data['temperature']}C")


def test_chatbot_api():
    from utils.chatbot import ask_chatbot

    reply, err = ask_chatbot("What NPK is good for tomatoes?")
    if err:
        print(f"[WARN] Chatbot API: {err}")
        return
    assert reply
    print(f"[PASS] Chatbot: {reply[:80]}...")


def main():
    print("CROPCARE E2E tests\n" + "=" * 40)
    test_homepage()
    test_crop_manual()
    test_fertilizer()
    test_disease_lookup()
    test_disease_image()
    test_weather_api()
    test_chatbot_api()
    print("=" * 40)
    print("Done. WARN = check API keys in .env")


if __name__ == "__main__":
    main()
