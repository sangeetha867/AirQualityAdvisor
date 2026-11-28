
import requests
import json


# FUNCTION 1: Find the location of a city

def get_location(city):

    url = "https://geocoding-api.open-meteo.com/v1/search"

    params = {
        "name": city,
        "count": 1,
        "language": "en",
        "format": "json"
    }

    response = requests.get(url, params=params, timeout=20)
    response.raise_for_status()

    data = response.json()

    if not data.get("results"):
        raise ValueError("City not found!")

    location = data["results"][0]

    return {
        "city": location["name"],
        "country": location.get("country"),
        "latitude": location["latitude"],
        "longitude": location["longitude"]
    }


# FUNCTION 2: Get live air quality data

def get_air_quality(latitude, longitude):

    url = "https://air-quality-api.open-meteo.com/v1/air-quality"

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": (
            "us_aqi,pm2_5,pm10,carbon_monoxide,"
            "nitrogen_dioxide,sulphur_dioxide,ozone"
        )
    }

    response = requests.get(url, params=params, timeout=20)
    response.raise_for_status()

    data = response.json()

    return data.get("current", {})


# FUNCTION 3: Get current weather data

def get_weather(latitude, longitude):

    url = "https://api.open-meteo.com/v1/forecast"

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": (
            "temperature_2m,relative_humidity_2m,"
            "wind_speed_10m,weather_code"
        )
    }

    response = requests.get(url, params=params, timeout=20)
    response.raise_for_status()

    data = response.json()

    return data.get("current", {})


# FUNCTION 4: Convert weather code into condition

def get_weather_condition(code):

    conditions = {
        0: "Clear sky",
        1: "Mainly clear",
        2: "Partly cloudy",
        3: "Overcast",
        45: "Fog",
        48: "Depositing rime fog",
        51: "Light drizzle",
        53: "Moderate drizzle",
        55: "Dense drizzle",
        61: "Slight rain",
        63: "Moderate rain",
        65: "Heavy rain",
        71: "Slight snow",
        73: "Moderate snow",
        75: "Heavy snow",
        80: "Rain showers",
        81: "Moderate rain showers",
        82: "Violent rain showers",
        95: "Thunderstorm"
    }

    return conditions.get(code, "Unknown")


# FUNCTION 5: Collect and organize all data

def collect_data(city):

    location = get_location(city)

    latitude = location["latitude"]
    longitude = location["longitude"]

    air_quality = get_air_quality(latitude, longitude)

    weather = get_weather(latitude, longitude)

    weather["condition"] = get_weather_condition(
        weather.get("weather_code")
    )

    final_data = {
        "location": location,
        "air_quality": air_quality,
        "weather": weather
    }

    return final_data


# MAIN PROGRAM

if __name__ == "__main__":

    city = input("Enter your city name: ")

    try:

        final_data = collect_data(city)

        print("\nCOMPLETE AIR QUALITY AND WEATHER REPORT")
        print("----------------------------------------")

        print(json.dumps(final_data, indent=4))

        # Save data into JSON file

        with open("collected_data.json", "w") as file:

            json.dump(final_data, file, indent=4)

        print("\nData successfully saved to collected_data.json")

    except requests.exceptions.RequestException as error:

        print("\nAPI connection error:", error)

    except ValueError as error:

        print("\nError:", error)
