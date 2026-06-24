# CROPCARE

Crop disease detection and management — mini web app for course projects.

## Features

1. **Crop recommendation** — XGBoost model trained on `Data-raw/cpdata.csv` (temperature, humidity, pH, rainfall).
2. **Fertilizer advice** — compares soil NPK to ideal values from `Data-raw/FertilizerData.csv`.
3. **Disease detection** — upload leaf image, ResNet9 predicts disease + shows advice.
4. **Disease information** — manual lookup for 38 plant diseases.
5. **Weather lookup** — live city weather via OpenWeather API.
6. **AI chatbot** — Gemini 2.0 Flash for farming Q&A.

## Setup

```bash
cd app
pip install -r ../requirements-local.txt
python ../scripts/download_model.py   # downloads plant_disease_model.pth (~26 MB)
python app.py
```

Open http://127.0.0.1:5000

## How to get `plant_disease_model.pth`

**Option A — download pretrained (fastest)**

```bash
python scripts/download_model.py
```

This pulls ResNet9 weights trained on PlantVillage (38 classes), compatible with this project.

**Option B — train your own**

1. Download [PlantVillage dataset](https://www.kaggle.com/datasets/abdallahalidev/plantvillage-dataset) from Kaggle.
2. Extract so folders look like `PlantVillage/color/Apple___Apple_scab/...`
3. Run:

```bash
python scripts/train_disease_model.py --data-dir path/to/PlantVillage/color --epochs 5
```

Saves `models/plant_disease_model.pth`.

Copy `.env.example` to `.env` for local config (see below).

## Environment variables

| Variable | Required? | Purpose |
|----------|-----------|---------|
| `WEATHER_API_KEY` | For weather + city-based crop recommend | [OpenWeather](https://openweathermap.org/api) |
| `GEMINI_API_KEY` | Agriculture chatbot | [Google AI Studio](https://aistudio.google.com/apikey) (free) |
| `GEMINI_MODEL` | No | Default `gemini-2.0-flash` |
| `FLASK_SECRET_KEY` | No | Flask session secret (default dev value used if empty) |
| `FLASK_DEBUG` | No | `true` / `false` — dev server debug mode |
| `FLASK_HOST` | No | Bind host (default `127.0.0.1`) |
| `FLASK_PORT` | No | Port (default `5000`) |

```bash
cp .env.example .env   # Windows: copy .env.example .env
```

**No OpenAI key needed.** Chatbot uses free **Google Gemini** (`gemini-2.0-flash`). Models run locally for crop/disease ML.

## Deploy on Vercel

1. Import repo [cropcaree1](https://github.com/Akshith7707/cropcaree1) on Vercel
2. Add environment variables in Vercel dashboard:
   - `GROQ_API_KEY`
   - `WEATHER_API_KEY`
   - `FLASK_SECRET_KEY`
3. Redeploy

Leaf scanner needs PyTorch (large) — disabled on Vercel by default. Run locally with `app/requirements.txt` for full features including leaf scan.

## Project structure

- `app/app.py` — Flask web app
- `app/utils/crop.py` — crop prediction model
- `app/utils/fertilizer.py` — fertilizer advice logic
- `app/utils/disease.py` — disease knowledge base
- `app/utils/disease_predict.py` — image inference
- `app/utils/model.py` — ResNet9 architecture
- `models/plant_disease_model.pth` — download via `scripts/download_model.py`
- `models/crop_model.joblib` — auto-generated on first run
- `Data-raw/` — training and reference CSV files
- `scripts/download_model.py` — fetch pretrained weights
- `scripts/train_disease_model.py` — train your own `.pth` from PlantVillage
