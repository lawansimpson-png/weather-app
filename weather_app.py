import os
from pathlib import Path

from flask import Flask, render_template, request
import requests
from dotenv import load_dotenv

app = Flask(
    __name__,
    template_folder=str(Path(__file__).resolve().parent / "templates"),
)

env_path = Path(__file__).resolve().parent / ".env"
if env_path.exists():
    load_dotenv(env_path)

WEATHER_API_URL = "https://api.openweathermap.org/data/2.5/weather"
API_KEY = os.getenv("OPENWEATHER_API_KEY")


def fetch_weather(city: str, units: str = "metric"):
    if not API_KEY:
        return {"error": "Missing OpenWeatherMap API key. Set OPENWEATHER_API_KEY."}

    if units not in {"metric", "imperial"}:
        units = "metric"

    params = {
        "q": city,
        "appid": API_KEY,
        "units": units,
    }

    try:
        response = requests.get(WEATHER_API_URL, params=params, timeout=10)
        response.raise_for_status()
    except requests.RequestException as exc:
        return {"error": f"Unable to fetch weather: {exc}"}

    data = response.json()
    if data.get("cod") != 200:
        message = data.get("message", "Unknown error")
        return {"error": f"Weather service returned: {message}"}

    weather = data["weather"][0]
    main = data["main"]
    wind = data.get("wind", {})

    temperature_unit = "°C" if units == "metric" else "°F"
    wind_unit = "m/s" if units == "metric" else "mph"

    return {
        "city": f"{data['name']}, {data['sys'].get('country', '')}",
        "description": weather["description"].title(),
        "temperature": round(main["temp"]),
        "feels_like": round(main.get("feels_like", 0)),
        "humidity": main.get("humidity"),
        "wind_speed": wind.get("speed"),
        "temperature_unit": temperature_unit,
        "wind_unit": wind_unit,
        "icon_url": f"https://openweathermap.org/img/wn/{weather['icon']}@4x.png",
    }


@app.route("/", methods=["GET", "POST"])
def index():
    weather = None
    error = None
    city = ""
    units = "metric"

    if request.method == "POST":
        city = request.form.get("city", "").strip()
        units = request.form.get("units", "metric")
        if units not in {"metric", "imperial"}:
            units = "metric"

        if not city:
            error = "Please enter a city name."
        else:
            result = fetch_weather(city, units=units)
            if "error" in result:
                error = result["error"]
            else:
                weather = result

    return render_template(
        "index.html",
        weather=weather,
        error=error,
        city=city,
        units=units,
    )


if __name__ == "__main__":
    app.run(debug=True)
