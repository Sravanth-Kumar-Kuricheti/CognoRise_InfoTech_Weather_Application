import os
import requests
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("OPENWEATHER_API_KEY", "").strip()
BASE_URL = "https://api.openweathermap.org/data/2.5/weather"
FORECAST_URL = "https://api.openweathermap.org/data/2.5/forecast"
AIR_POLLUTION_URL = "https://api.openweathermap.org/data/2.5/air_pollution"
TIMEOUT = 10
UNITS = {"Celsius": "metric", "Fahrenheit": "imperial"}


def _validate_api_key():
    if not API_KEY:
        raise RuntimeError("API key missing. Add OPENWEATHER_API_KEY to your .env file.")


def _request_json(url, params):
    try:
        response = requests.get(url, params=params, timeout=TIMEOUT)
    except requests.exceptions.Timeout as exc:
        raise RuntimeError("Request timed out. Try again.") from exc
    except requests.exceptions.ConnectionError as exc:
        raise RuntimeError("Cannot connect. Check your internet connection.") from exc
    except requests.exceptions.RequestException as exc:
        raise RuntimeError("A network error occurred.") from exc

    if response.status_code == 401:
        raise RuntimeError("API key rejected. Check that your key is correct and active.")
    if response.status_code == 404:
        raise ValueError("Location not found. Check the city name.")

    try:
        response.raise_for_status()
        return response.json()
    except requests.exceptions.HTTPError as exc:
        raise RuntimeError(f"Weather service error: HTTP {response.status_code}.") from exc
    except requests.exceptions.JSONDecodeError as exc:
        raise RuntimeError("Weather service returned invalid JSON.") from exc


def get_weather(city, units="metric"):
    _validate_api_key()
    city = city.strip()
    if not city:
        raise ValueError("City name cannot be empty.")

    return _request_json(
        BASE_URL,
        {"q": city, "appid": API_KEY, "units": units},
    )


def get_forecast(city, units="metric"):
    _validate_api_key()
    city = city.strip()
    if not city:
        raise ValueError("City name cannot be empty.")

    return _request_json(
        FORECAST_URL,
        {"q": city, "appid": API_KEY, "units": units},
    )


def get_weather_by_coordinates(latitude, longitude, units="metric"):
    _validate_api_key()
    return _request_json(
        BASE_URL,
        {"lat": latitude, "lon": longitude, "appid": API_KEY, "units": units},
    )


def get_forecast_by_coordinates(latitude, longitude, units="metric"):
    _validate_api_key()
    return _request_json(
        FORECAST_URL,
        {"lat": latitude, "lon": longitude, "appid": API_KEY, "units": units},
    )


def get_air_pollution(latitude, longitude):
    _validate_api_key()
    return _request_json(
        AIR_POLLUTION_URL,
        {"lat": latitude, "lon": longitude, "appid": API_KEY},
    )


def display_weather(data):
    city = data.get("name", "Unknown")
    country = data.get("sys", {}).get("country", "")
    weather = data.get("weather", [{}])[0]
    details = data.get("main", {})

    print("\n" + "=" * 36)
    print(f" WEATHER REPORT: {city}, {country}")
    print("=" * 36)
    print(f"Condition  : {weather.get('description', 'N/A').title()}")
    print(f"Temperature: {details.get('temp', 'N/A')} °C")
    print(f"Feels like : {details.get('feels_like', 'N/A')} °C")
    print(f"Humidity   : {details.get('humidity', 'N/A')}%")
    print("=" * 36 + "\n")


def main():
    print("\nWelcome to the Python Weather App!")
    print("Enter a city to see current weather. Type Q to quit.\n")

    while True:
        city = input("City name: ").strip()
        if city.lower() in {"q", "quit", "exit"}:
            print("Thanks for using the Weather App!")
            break

        try:
            display_weather(get_weather(city))
        except (ValueError, RuntimeError) as error:
            print(f"\nError: {error}\n")

        if input("Check another city? (Y/N): ").strip().lower() not in {"y", "yes"}:
            print("Goodbye!")
            break


if __name__ == "__main__":
    main()
