from datetime import datetime
from collections import defaultdict

import pandas as pd
import streamlit as st

from main import (
    get_air_pollution,
    get_forecast,
    get_forecast_by_coordinates,
    get_weather,
    get_weather_by_coordinates,
)

st.set_page_config(
    page_title="Weather App",
    page_icon="🌤️",
    layout="wide",
)

st.title("🌤️ Weather App")
st.caption("Check current weather conditions for any city.")

@st.cache_data(ttl=600, show_spinner=False)
def cached_weather(city, units):
    return get_weather(city, units)


@st.cache_data(ttl=600, show_spinner=False)
def cached_forecast(city, units):
    return get_forecast(city, units)


@st.cache_data(ttl=600, show_spinner=False)
def cached_coordinates_weather(latitude, longitude, units):
    return get_weather_by_coordinates(latitude, longitude, units)


@st.cache_data(ttl=600, show_spinner=False)
def cached_coordinates_forecast(latitude, longitude, units):
    return get_forecast_by_coordinates(latitude, longitude, units)


@st.cache_data(ttl=600, show_spinner=False)
def cached_air_pollution(latitude, longitude):
    return get_air_pollution(latitude, longitude)


if "history" not in st.session_state:
    st.session_state.history = []
if "favorites" not in st.session_state:
    st.session_state.favorites = []

with st.sidebar:
    st.header("Search options")
    unit_name = st.selectbox("Temperature unit", ["Celsius", "Fahrenheit"])
    units = "metric" if unit_name == "Celsius" else "imperial"
    unit_symbol = "°C" if units == "metric" else "°F"
    wind_unit = "m/s" if units == "metric" else "mph"

    st.subheader("Favorite cities")
    if st.session_state.favorites:
        favorite = st.selectbox(
            "Saved locations",
            st.session_state.favorites,
            key="favorite_location",
        )
    else:
        favorite = None
        st.caption("No favorite cities saved.")

    st.subheader("Coordinates")
    latitude = st.number_input("Latitude", -90.0, 90.0, value=17.3850, format="%.4f")
    longitude = st.number_input("Longitude", -180.0, 180.0, value=78.4867, format="%.4f")
    coordinate_search = st.button("Use coordinates", use_container_width=True)

left, right = st.columns([3, 1])
with left:
    city = st.text_input(
        "Enter city name",
        value=favorite or "",
        placeholder="e.g. Hyderabad,IN",
        help="For country disambiguation, use City,CountryCode.",
    )
with right:
    submitted = st.button("Get Weather", type="primary", use_container_width=True)
    save_favorite = st.button("Save favorite", use_container_width=True)

if save_favorite and city.strip():
    location = city.strip()
    if location not in st.session_state.favorites:
        st.session_state.favorites.append(location)
        st.toast(f"{location} added to favorites")

search_requested = submitted or coordinate_search or favorite

if search_requested:
    if submitted and not city.strip():
        st.warning("Please enter a city name.")
    else:
        with st.spinner("Getting live weather data..."):
            try:
                if coordinate_search:
                    data = cached_coordinates_weather(latitude, longitude, units)
                    forecast = cached_coordinates_forecast(latitude, longitude, units)
                    location_label = data.get("name") or f"{latitude:.4f}, {longitude:.4f}"
                else:
                    location_label = city.strip()
                    data = cached_weather(location_label, units)
                    forecast = cached_forecast(location_label, units)

                coordinates = data.get("coord", {})
                latitude_value = coordinates.get("lat")
                longitude_value = coordinates.get("lon")

                if latitude_value is not None and longitude_value is not None:
                    air = cached_air_pollution(latitude_value, longitude_value)
                else:
                    air = None

                if submitted or coordinate_search:
                    history_label = data.get("name", location_label)
                    if history_label not in st.session_state.history:
                        st.session_state.history.insert(0, history_label)
                        st.session_state.history = st.session_state.history[:8]

                location = data.get("name", location_label)
                country = data.get("sys", {}).get("country", "")
                weather = data.get("weather", [{}])[0]
                details = data.get("main", {})
                wind = data.get("wind", {})
                clouds = data.get("clouds", {})
                description = weather.get("description", "N/A").title()
                icon = weather.get("icon")

                temperature = details.get("temp", "N/A")
                feels_like = details.get("feels_like", "N/A")
                humidity = details.get("humidity", "N/A")
                pressure = details.get("pressure", "N/A")
                visibility = data.get("visibility")

                st.success(f"Current weather in {location}, {country}")

                hero_left, hero_right = st.columns([1, 4])
                with hero_left:
                    if icon:
                        st.image(
                            f"https://openweathermap.org/img/wn/{icon}@4x.png",
                            width=180,
                        )
                with hero_right:
                    st.subheader(description)
                    st.markdown(f"### {temperature} {unit_symbol}")
                    st.caption(f"Feels like {feels_like} {unit_symbol}")

                cards = st.columns(5)
                cards[0].metric("Humidity", f"{humidity}%")
                cards[1].metric("Pressure", f"{pressure} hPa")
                cards[2].metric(
                    "Wind",
                    f"{wind.get('speed', 'N/A')} {wind_unit}",
                )
                cards[3].metric(
                    "Visibility",
                    f"{round(visibility / 1000, 1)} km" if visibility is not None else "N/A",
                )
                cards[4].metric(
                    "Cloud cover",
                    f"{clouds.get('all', 'N/A')}%",
                )

                sunrise = data.get("sys", {}).get("sunrise")
                sunset = data.get("sys", {}).get("sunset")
                timezone = data.get("timezone", 0)
                if sunrise and sunset:
                    sunrise_text = datetime.utcfromtimestamp(sunrise + timezone).strftime("%I:%M %p")
                    sunset_text = datetime.utcfromtimestamp(sunset + timezone).strftime("%I:%M %p")
                    st.caption(f"Sunrise: {sunrise_text}  •  Sunset: {sunset_text}")

                st.divider()
                forecast_tab, map_tab, air_tab = st.tabs(
                    ["5-Day Forecast", "Location Map", "Air Quality"]
                )

                with forecast_tab:
                    entries = forecast.get("list", [])
                    daily = defaultdict(list)
                    for entry in entries:
                        day = datetime.utcfromtimestamp(
                            entry["dt"] + forecast.get("city", {}).get("timezone", 0)
                        ).strftime("%a, %d %b")
                        daily[day].append(entry)

                    for day, day_entries in list(daily.items())[:5]:
                        temperatures = [
                            item["main"]["temp"] for item in day_entries
                        ]
                        representative = day_entries[0]
                        condition = representative["weather"][0]
                        icon = condition["icon"]
                        col1, col2, col3 = st.columns([2, 1, 3])
                        col1.markdown(f"**{day}**")
                        col2.image(
                            f"https://openweathermap.org/img/wn/{icon}.png",
                            width=50,
                        )
                        col3.markdown(
                            f"{condition['description'].title()} — "
                            f"{min(temperatures):.1f} to {max(temperatures):.1f} {unit_symbol}"
                        )

                    chart_data = pd.DataFrame(
                        [
                            {
                                "Time": datetime.utcfromtimestamp(
                                    entry["dt"] + forecast.get("city", {}).get("timezone", 0)
                                ).strftime("%a %I:%p"),
                                "Temperature": entry["main"]["temp"],
                            }
                            for entry in entries[:8]
                        ]
                    )
                    if not chart_data.empty:
                        st.line_chart(chart_data.set_index("Time"))

                with map_tab:
                    if latitude_value is not None and longitude_value is not None:
                        st.map(
                            pd.DataFrame(
                                [{"lat": latitude_value, "lon": longitude_value}]
                            ),
                            zoom=10,
                        )
                    else:
                        st.info("Map coordinates are unavailable.")

                with air_tab:
                    if air:
                        pollution = air["list"][0]
                        aqi = pollution["main"]["aqi"]
                        components = pollution["components"]
                        aqi_labels = {
                            1: ("Good", "green"),
                            2: ("Fair", "lightgreen"),
                            3: ("Moderate", "orange"),
                            4: ("Poor", "red"),
                            5: ("Very Poor", "darkred"),
                        }
                        label, color = aqi_labels.get(aqi, ("Unknown", "gray"))
                        st.markdown(f"### Air quality: :{color}[{label}]")
                        aqi_cols = st.columns(4)
                        aqi_cols[0].metric("PM2.5", f"{components.get('pm2_5', 0):.1f} µg/m³")
                        aqi_cols[1].metric("PM10", f"{components.get('pm10', 0):.1f} µg/m³")
                        aqi_cols[2].metric("NO₂", f"{components.get('no2', 0):.1f} µg/m³")
                        aqi_cols[3].metric("O₃", f"{components.get('o3', 0):.1f} µg/m³")
                    else:
                        st.info("Air-quality data is unavailable.")

                if st.session_state.history:
                    st.caption(
                        "Recent searches: " + ", ".join(st.session_state.history)
                    )

                st.caption("Weather data provided by OpenWeather.")

            except ValueError as error:
                st.error(str(error))
            except RuntimeError as error:
                st.error(str(error))

st.divider()
st.caption("Tip: Add your OpenWeather API key to the .env file before starting the app.")
