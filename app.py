
import requests

print("================================")
print("       WEATHER APPLICATION")
print("================================")

print("Welcome to Weather Application!")

city = input("Enter city name: ").strip()

if city == "":
    print("Please enter a city name!")

else:
    print("You selected:", city)

    # STEP 1: GET CITY COORDINATES

    url = "https://geocoding-api.open-meteo.com/v1/search"

    params = {
        "name": city,
        "count": 1,
        "language": "en",
        "format": "json"
    }

    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()

    except requests.exceptions.RequestException:
        print("Unable to connect. Check your internet connection!")
        data = None

    # STEP 2: CHECK CITY

    if data is not None and "results" in data and data["results"]:

        city_data = data["results"][0]

        latitude = city_data["latitude"]
        longitude = city_data["longitude"]

        print("City:", city_data["name"])
        print("Country:", city_data["country"])

        # STEP 3: GET WEATHER DATA

        weather_url = "https://api.open-meteo.com/v1/forecast"

        weather_params = {
            "latitude": latitude,
            "longitude": longitude,
            "current": "temperature_2m,relative_humidity_2m,apparent_temperature,wind_speed_10m,weather_code",
            "daily": "temperature_2m_max,temperature_2m_min,weather_code",
            "forecast_days": 5,
            "timezone": "auto"
        }

        try:
            weather_response = requests.get(
                weather_url,
                params=weather_params,
                timeout=10
            )

            weather_response.raise_for_status()
            weather_data = weather_response.json()

            current = weather_data["current"]
            daily = weather_data["daily"]

            # STEP 4: CURRENT WEATHER CONDITION

            weather_code = current["weather_code"]

            if weather_code == 0:
                condition = "Clear Sky"
            elif weather_code == 1:
                condition = "Mainly Clear"
            elif weather_code == 2:
                condition = "Partly Cloudy"
            elif weather_code == 3:
                condition = "Overcast"
            elif weather_code in [45, 48]:
                condition = "Fog"
            elif weather_code in [51, 53, 55]:
                condition = "Drizzle"
            elif weather_code in [61, 63, 65]:
                condition = "Rain"
            elif weather_code in [71, 73, 75]:
                condition = "Snow"
            elif weather_code in [80, 81, 82]:
                condition = "Rain Showers"
            elif weather_code in [95, 96, 99]:
                condition = "Thunderstorm"
            else:
                condition = "Unknown Weather Condition"

            # STEP 5: DISPLAY CURRENT WEATHER

            max_temp = daily["temperature_2m_max"][0]
            min_temp = daily["temperature_2m_min"][0]

            print("\n========== WEATHER DETAILS ==========")

            print("Temperature:", current["temperature_2m"], "°C")
            print("Feels Like:", current["apparent_temperature"], "°C")
            print("Humidity:", current["relative_humidity_2m"], "%")
            print("Wind Speed:", current["wind_speed_10m"], "km/h")
            print("Condition:", condition)
            print("Maximum Temperature:", max_temp, "°C")
            print("Minimum Temperature:", min_temp, "°C")

            print("=====================================")

            # STEP 6: FIVE-DAY FORECAST

            dates = daily["time"]
            max_temps = daily["temperature_2m_max"]
            min_temps = daily["temperature_2m_min"]
            weather_codes = daily["weather_code"]

            print("\n========== 5 DAY FORECAST ==========")

            for i in range(5):

                code = weather_codes[i]

                if code == 0:
                    condition = "Clear Sky"
                elif code == 1:
                    condition = "Mainly Clear"
                elif code == 2:
                    condition = "Partly Cloudy"
                elif code == 3:
                    condition = "Overcast"
                elif code in [45, 48]:
                    condition = "Fog"
                elif code in [51, 53, 55]:
                    condition = "Drizzle"
                elif code in [61, 63, 65]:
                    condition = "Rain"
                elif code in [71, 73, 75]:
                    condition = "Snow"
                elif code in [80, 81, 82]:
                    condition = "Rain Showers"
                elif code in [95, 96, 99]:
                    condition = "Thunderstorm"
                else:
                    condition = "Unknown Weather Condition"

                print("\nDate:", dates[i])
                print("Maximum:", max_temps[i], "°C")
                print("Minimum:", min_temps[i], "°C")
                print("Condition:", condition)
                print("--------------------------------")

        except requests.exceptions.RequestException:
            print("Unable to fetch weather data. Please try again!")

        except (KeyError, IndexError, TypeError, ValueError):
            print("Unable to process weather data. Please try again!")

    elif data is not None:
        print("City not found!")
