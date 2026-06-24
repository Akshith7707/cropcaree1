from pathlib import Path

from flask import Flask, render_template, request, session

import config
from utils.chatbot import ask_chatbot, chat_available, chat_status, setup_message
from utils.crop import predict_crop
from utils.disease import disease_dic
from utils.disease_predict import model_available, predict_disease_from_image
from utils.fertilizer import get_crop_list, get_fertilizer_advice
from utils.weather import fetch_weather

APP_DIR = Path(__file__).resolve().parent
app = Flask(
    __name__,
    template_folder=str(APP_DIR / "templates"),
    static_folder=str(APP_DIR / "static"),
)
app.secret_key = config.flask_secret_key
ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/webp"}


@app.context_processor
def inject_globals():
    return {
        "chat_available": chat_available(),
        "chat_status": chat_status(),
        "model_available": model_available(),
        "weather_available": bool(config.weather_api_key),
        "crop_options": get_crop_list(),
        "disease_options": sorted(disease_dic.keys()),
    }


def _get_chat_history():
    return session.get("chat_history", [])


def _save_chat_history(history):
    session["chat_history"] = history[-20:]


@app.route("/")
def home():
    return render_template("home.html")


@app.route("/crop", methods=["GET", "POST"])
def crop_page():
    crop_result = None
    weather_result = None
    error = None

    if request.method == "POST":
        try:
            city = request.form.get("city", "").strip()
            ph = float(request.form["ph"])
            rainfall = float(request.form["rainfall"])

            if city:
                weather_data, weather_error = fetch_weather(city)
                if weather_error:
                    error = weather_error
                else:
                    weather_result = weather_data
                    temperature = weather_data["temperature"]
                    humidity = weather_data["humidity"]
            else:
                temperature = float(request.form.get("temperature") or 25)
                humidity = float(request.form.get("humidity") or 80)

            if not error:
                crop_result = predict_crop(temperature, humidity, ph, rainfall)
        except (KeyError, ValueError):
            error = "Please enter valid numbers for all fields."

    return render_template(
        "crop.html",
        crop_result=crop_result,
        weather_result=weather_result,
        error=error,
    )


@app.route("/weather", methods=["GET", "POST"])
def weather_page():
    weather_result = None
    error = None

    if request.method == "POST":
        weather_data, weather_error = fetch_weather(request.form.get("city", ""))
        if weather_error:
            error = weather_error
        else:
            weather_result = weather_data

    return render_template("weather.html", weather_result=weather_result, error=error)


@app.route("/fertilizer", methods=["GET", "POST"])
def fertilizer_page():
    fertilizer_result = None
    error = None

    if request.method == "POST":
        try:
            advice, fert_error = get_fertilizer_advice(
                request.form["crop"],
                float(request.form["nitrogen"]),
                float(request.form["phosphorus"]),
                float(request.form["potassium"]),
            )
            if fert_error:
                error = fert_error
            else:
                fertilizer_result = advice
        except (KeyError, ValueError):
            error = "Please enter valid NPK values."

    return render_template("fertilizer.html", fertilizer_result=fertilizer_result, error=error)


@app.route("/detect", methods=["GET", "POST"])
def detect_page():
    image_result = None
    image_label = None
    image_confidence = None
    error = None

    if request.method == "POST":
        if not model_available():
            error = "Disease scanner is not ready yet. Contact the administrator."
        else:
            file = request.files.get("leaf_image")
            if not file or not file.filename:
                error = "Please upload a leaf image."
            elif file.mimetype not in ALLOWED_IMAGE_TYPES:
                error = "Please upload a JPG, PNG, or WEBP image."
            else:
                label, confidence, info = predict_disease_from_image(file.read())
                image_label = label.replace("___", " - ").replace("_", " ")
                image_confidence = confidence
                image_result = info

    return render_template(
        "detect.html",
        image_result=image_result,
        image_label=image_label,
        image_confidence=image_confidence,
        error=error,
    )


@app.route("/diseases", methods=["GET", "POST"])
def diseases_page():
    disease_result = None
    error = None

    if request.method == "POST":
        disease_key = request.form.get("disease")
        disease_result = disease_dic.get(disease_key, "Disease information not found.")
        if not disease_result:
            error = "Please select a disease."

    return render_template("diseases.html", disease_result=disease_result, error=error)


@app.route("/chat", methods=["GET", "POST"])
def chat_page():
    error = None

    if request.method == "POST":
        form_type = request.form.get("form_type")
        if form_type == "chat_clear":
            session.pop("chat_history", None)
        elif form_type == "chat":
            if not chat_available():
                error = setup_message()
            else:
                user_message = request.form.get("chat_message", "")
                history = _get_chat_history()
                reply, chat_error = ask_chatbot(user_message, history)
                if chat_error:
                    error = chat_error
                else:
                    history.append({"role": "user", "content": user_message.strip()})
                    history.append({"role": "assistant", "content": reply})
                    _save_chat_history(history)

    return render_template(
        "chat.html",
        chat_history=_get_chat_history(),
        setup_message=setup_message(),
        error=error,
    )


if __name__ == "__main__":
    app.run(debug=config.flask_debug, host=config.flask_host, port=config.flask_port)
