import requests

import config


def fetch_weather(city_name):
  """Return temperature (C), humidity (%), and description for a city."""
  if not config.weather_api_key:
    return None, "WEATHER_API_KEY not set in .env"

  if not city_name or not city_name.strip():
    return None, "Enter a city name."

  url = (
    "https://api.openweathermap.org/data/2.5/weather"
    f"?q={city_name.strip()}&appid={config.weather_api_key}&units=metric"
  )
  response = requests.get(url, timeout=10)
  data = response.json()

  if response.status_code == 401 or data.get("cod") == 401:
    return None, "Invalid WEATHER_API_KEY. Get or activate your key at openweathermap.org/api"

  if response.status_code != 200:
    message = data.get("message", "Weather service unavailable")
    return None, f"Weather API error: {message}"

  if str(data.get("cod")) == "404":
    return None, f"City not found: {city_name}"

  main = data["main"]
  weather = data["weather"][0]["description"]
  temperature = round(float(main["temp"]), 2)
  humidity = round(float(main["humidity"]), 2)
  return {
    "city": data.get("name", city_name),
    "country": data.get("sys", {}).get("country", ""),
    "temperature": temperature,
    "humidity": humidity,
    "description": weather,
  }, None
