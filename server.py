
from flask import Flask, render_template, request, jsonify
import requests

app = Flask(__name__)


# Convert weather codes into descriptions
def get_weather_condition(code):

    weather_conditions = {
        0: "Clear Sky",
        1: "Mainly Clear",
        2: "Partly Cloudy",
        3: "Overcast",
        45: "Fog",
        48: "Depositing Rime Fog",
        51: "Light Drizzle",
        53: "Moderate Drizzle",
        55: "Heavy Drizzle",
        61: "Light Rain",
        63: "Moderate Rain",
        65: "Heavy Rain",
        71: "Light Snow",
        73: "Moderate Snow",
        75: "Heavy Snow",
        80: "Rain Showers",
        81: "Moderate Rain Showers",
        82: "Heavy Rain Showers",
        95: "Thunderstorm",
        96: "Thunderstorm with Hail",
        99: "Heavy Thunderstorm with Hail"
    }

    return weather_conditions.get(code, "Unknown Weather")


# Home page
@app.route("/")
def home():
    return render_template("index.html")


# Weather route
@app.route("/weather")
def get_weather():

    city = request.args.get("city", "").strip()

    if not city:
        return jsonify({"error": "Please enter a city name"}), 400

    try:

        # Step 1: Geocoding API
        geo_url = "https://geocoding-api.open-meteo.com/v1/search"

        geo_params = {
            "name": city,
            "count": 1,
            "language": "en",
            "format": "json"
        }

        geo_response = requests.get(
            geo_url,
            params=geo_params,
            timeout=10
        )

        geo_response.raise_for_status()

        geo_data = geo_response.json()

        results = geo_data.get("results")

        if not results:
            return jsonify({"error": "City not found"}), 404

        # Step 2: Extract location details
        location = results[0]

        city_name = location["name"]
        country = location.get("country", "")
        latitude = location["latitude"]
        longitude = location["longitude"]

        # Step 3: Forecast API
        forecast_url = "https://api.open-meteo.com/v1/forecast"

        forecast_params = {
            "latitude": latitude,
            "longitude": longitude,
            "current": "temperature_2m,relative_humidity_2m,apparent_temperature,wind_speed_10m,weather_code",
            "daily": "temperature_2m_max,temperature_2m_min,weather_code",
            "timezone": "auto",
            "forecast_days": 5
        }

        forecast_response = requests.get(
            forecast_url,
            params=forecast_params,
            timeout=10
        )

        forecast_response.raise_for_status()

        forecast_data = forecast_response.json()

        # Step 4: Extract current weather
        current = forecast_data["current"]

        temperature = current["temperature_2m"]
        humidity = current["relative_humidity_2m"]
        feels_like = current["apparent_temperature"]
        wind_speed = current["wind_speed_10m"]
        weather_code = current["weather_code"]

        # Step 5: Extract five-day forecast
        daily = forecast_data["daily"]

        dates = daily["time"]
        max_temperatures = daily["temperature_2m_max"]
        min_temperatures = daily["temperature_2m_min"]
        daily_weather_codes = daily["weather_code"]

        # Step 6: Prepare daily forecast
        forecast_list = []

        for i in range(len(dates)):

            forecast_list.append({
                "date": dates[i],
                "max_temperature": max_temperatures[i],
                "min_temperature": min_temperatures[i],
                "condition": get_weather_condition(
                    daily_weather_codes[i]
                )
            })

        # Step 7: Send weather data to JavaScript
        return jsonify({

            "city": city_name,
            "country": country,

            "temperature": temperature,
            "humidity": humidity,
            "feels_like": feels_like,
            "wind_speed": wind_speed,

            "weather_condition": get_weather_condition(
                weather_code
            ),

            "forecast": forecast_list

        })

    except requests.exceptions.Timeout:
        return jsonify({"error": "Weather service timed out. Try again."}), 504

    except requests.exceptions.RequestException:
        return jsonify({"error": "Unable to connect to weather service."}), 502

    except (KeyError, ValueError, TypeError):
        return jsonify({"error": "Unable to process weather information."}), 500


# Run Flask application
if __name__ == "__main__":
    app.run(debug=True)
