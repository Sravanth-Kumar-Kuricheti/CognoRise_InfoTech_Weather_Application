# Weather App

A beginner-friendly Python weather application that gets live weather data from the OpenWeather API. It includes a Streamlit web interface and a command-line interface.

**Project:** Cognorise Infotech — Python Development Internship

## Features

- Search for current weather by city name
- View temperature in Celsius
- View feels-like temperature and humidity
- Display the current weather description and country
- View 5-day forecasts and hourly temperature trends
- Switch between Celsius and Fahrenheit
- View wind, pressure, humidity, visibility, and cloud cover
- View sunrise and sunset times
- View PM2.5, PM10, NO₂, O₃, and air-quality status
- View the selected location on a map
- Search by city or latitude and longitude
- Save favorite cities and view recent searches
- Cache API responses for faster repeated searches
- Use either the Streamlit interface or the terminal interface
- Handle missing keys, invalid cities, rejected keys, timeouts, connection issues, and API errors
- Keep the API key in a local `.env` file excluded from Git

## Technologies

| Technology | Purpose |
| --- | --- |
| Python | Application logic |
| Streamlit | Web user interface |
| Requests | HTTP API calls |
| python-dotenv | Environment-variable loading |
| Pandas | Forecast chart data |
| pytest | Unit tests |
| OpenWeather | Live weather data |

## Project Structure

```text
Weather-App/
|-- app.py           # Streamlit web interface
|-- main.py          # API calls, terminal interface, and error handling
|-- .env             # Local API key; not committed to Git
|-- .env.example     # Safe environment-variable template
|-- requirements.txt # Python dependencies
|-- .gitignore       # Excludes local/secret and generated files
|-- screenshots/     # Screenshots and demo assets
`-- README.md
```

## Prerequisites

- Python 3.9 or newer
- An OpenWeather account
- An internet connection

## Installation

Open the project folder in VS Code or a terminal.

### 1. Create a virtual environment

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

If script execution is blocked, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

### 2. Install dependencies

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 3. Configure the API key

Create a `.env` file in the project root and copy the template:

```powershell
Copy-Item .env.example .env
```

Open `.env` and replace the placeholder:

```env
OPENWEATHER_API_KEY=your_openweather_api_key_here
```

The variable name must be exactly `OPENWEATHER_API_KEY`. Never commit the real `.env` file or share the key publicly.

For a newly created OpenWeather key, allow time for activation. API keys can take a short period to become active.

## Run the Streamlit App

```powershell
streamlit run app.py
```

Open the local URL shown in the terminal. Enter a city name and select **Get Weather**.

## Run the Terminal App

```powershell
python main.py
```

Enter a city name, or enter `Q`, `quit`, or `exit` to stop the program.

## API Details

The application requests current weather data from:

```text
https://api.openweathermap.org/data/2.5/weather
```

It sends the city name and API key as query parameters and requests values in metric units. Example response fields used by the app include:

- `name` — city name
- `sys.country` — country code
- `weather[0].description` — weather condition
- `main.temp` — temperature in Celsius
- `main.feels_like` — perceived temperature
- `main.humidity` — humidity percentage

## Status of the Environment

The project environment was checked locally:

- `.env` is present
- `OPENWEATHER_API_KEY` is loaded
- The key successfully returned live weather data for London
- `.env.example` now contains only a placeholder

OpenWeather keys and activation status can change. If the app later reports a rejected key, verify the key in your OpenWeather account and update `.env`.

## Troubleshooting

| Problem | Solution |
| --- | --- |
| API key missing | Create `.env` and set `OPENWEATHER_API_KEY` |
| API key rejected | Verify the key and allow time for a new key to activate |
| City not found | Check spelling or try `Hyderabad,IN` or `London,GB` |
| Request timed out | Check the internet connection and try again |
| Cannot connect | Check network access to OpenWeather |
| Module not found | Activate the virtual environment and install `requirements.txt` |

## Recommended Improvements

- Add a 5-day forecast and `forecast` API endpoint
- Add weather icons or dynamic background images
- Add unit selection for Celsius and Fahrenheit
- Add recent-search history and city autocomplete
- Cache repeated requests with `@st.cache_data`
- Add loading, empty-state, and offline UI states
- Add unit tests for success and error responses
- Add a one-click deploy configuration
- Replace direct city strings with country-code-aware search
- Add CI checks for syntax, tests, dependencies, and secrets

## Screenshots

Add application screenshots to the `screenshots/` folder and include them in this README. A short screen recording is also useful for an internship presentation.
## Live App : https://python-weather-application.streamlit.app/
## Security

- Do not commit `.env`
- Do not put a real key directly in source code or documentation
- Rotate a key if it is accidentally exposed
- `.env` and virtual environments are already excluded by `.gitignore`
