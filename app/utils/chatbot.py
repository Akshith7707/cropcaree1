import requests

import config

SYSTEM_PROMPT = """You are CROPCARE, a helpful agriculture assistant for farmers and students.
Give practical advice about crops, soil, fertilizers, irrigation, pests, and plant diseases.
Keep answers clear, short, and actionable. Use bullet points when listing steps.
If unsure, say so and suggest consulting a local agronomist."""


def chat_status():
    if config.groq_api_key:
        return "ready"
    if not config.gemini_api_key:
        return "missing"
    if not config.gemini_api_key.startswith("AIza"):
        return "bad_key"
    return "ready"


def chat_available():
    return chat_status() == "ready"


def setup_message():
    status = chat_status()
    if status == "bad_key":
        return (
            "Your chat key is the wrong type. Use either:\n"
            "• Groq key (starts with gsk_) from https://console.groq.com/keys\n"
            "• Google AI key (starts with AIzaSy) from https://aistudio.google.com/apikey"
        )
    return (
        "Chat needs an API key in .env. Easiest free option:\n"
        "1. Go to https://console.groq.com/keys\n"
        "2. Create key → add GROQ_API_KEY=gsk_... to .env\n"
        "3. Restart the app"
    )


def _friendly_error(raw):
    text = str(raw).lower()
    if "api key" in text or "invalid" in text and "key" in text:
        return "Chat service unavailable. Check your API key in .env and restart the app."
    if "quota" in text or "rate" in text:
        return "Too many requests. Wait a moment and try again."
    return "Could not get a reply. Please try again."


def ask_chatbot(user_message, history=None):
    if not user_message or not user_message.strip():
        return None, "Please enter a message."

    if not chat_available():
        return None, setup_message()

    if config.groq_api_key:
        reply, err = _ask_groq(user_message, history)
        if err:
            return None, _friendly_error(err)
        return reply, None

    reply, err = _ask_gemini(user_message, history)
    if err:
        return None, _friendly_error(err)
    return reply, None


def _build_messages(history, user_message):
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    for item in history or []:
        role = "user" if item["role"] == "user" else "assistant"
        messages.append({"role": role, "content": item["content"]})
    messages.append({"role": "user", "content": user_message.strip()})
    return messages


def _ask_groq(user_message, history=None):
    try:
        response = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {config.groq_api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": config.groq_model,
                "messages": _build_messages(history, user_message),
                "temperature": 0.7,
                "max_tokens": 1024,
            },
            timeout=60,
        )
        data = response.json()
        if response.status_code != 200:
            message = data.get("error", {}).get("message", "Chat service error")
            return None, message
        reply = data["choices"][0]["message"]["content"].strip()
        return reply, None
    except Exception as exc:
        return None, str(exc)


def _ask_gemini(user_message, history=None):
    try:
        from google import genai
        from google.genai import types
    except ImportError:
        return _ask_gemini_legacy(user_message, history)

    client = genai.Client(api_key=config.gemini_api_key)
    contents = []
    for item in history or []:
        role = "user" if item["role"] == "user" else "model"
        contents.append(types.Content(role=role, parts=[types.Part(text=item["content"])]))
    contents.append(types.Content(role="user", parts=[types.Part(text=user_message.strip())]))

    models = [config.gemini_model, "gemini-1.5-flash", "gemini-2.0-flash"]
    last_error = None
    for model_name in dict.fromkeys(models):
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=contents,
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_PROMPT,
                    temperature=0.7,
                ),
            )
            reply = (response.text or "").strip()
            if reply:
                return reply, None
        except Exception as exc:
            last_error = exc

    return None, str(last_error or "unknown")


def _ask_gemini_legacy(user_message, history=None):
    import google.generativeai as genai

    genai.configure(api_key=config.gemini_api_key)
    chat_history = []
    for item in history or []:
        role = "user" if item["role"] == "user" else "model"
        chat_history.append({"role": role, "parts": [item["content"]]})

    models = [config.gemini_model, "gemini-1.5-flash", "gemini-2.0-flash"]
    last_error = None
    for model_name in dict.fromkeys(models):
        try:
            model = genai.GenerativeModel(
                model_name=model_name,
                system_instruction=SYSTEM_PROMPT,
            )
            chat = model.start_chat(history=chat_history)
            response = chat.send_message(user_message.strip())
            reply = (response.text or "").strip()
            if reply:
                return reply, None
        except Exception as exc:
            last_error = exc

    return None, str(last_error or "unknown")
