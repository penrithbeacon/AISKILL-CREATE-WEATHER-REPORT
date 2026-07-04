#!/usr/bin/env python3
"""
fetch_weather.py — WEATHER v1.0.0

Geocodes a place name and fetches current conditions / daily forecast data
from the Open-Meteo API (https://open-meteo.com/), which is free for
non-commercial use and requires no API key.

Data (c) Open-Meteo.com, licensed CC BY 4.0 — attribution is required
wherever the data is displayed. See render_report.py / templates for the
attribution line.
"""

import sys
import argparse
import json
from datetime import datetime

import requests

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"

REQUEST_TIMEOUT_SECONDS = 15

# Number of daily entries to request from the API for each period.
# "today" and "tomorrow" both need at least 2 days of daily data so the
# correct single day can be sliced out of the array below.
FORECAST_DAYS_BY_PERIOD = {
    "today": 2,
    "tomorrow": 2,
    "week": 7,
    "fortnight": 14,
}

CURRENT_FIELDS = (
    "temperature_2m,relative_humidity_2m,apparent_temperature,"
    "precipitation,weather_code,wind_speed_10m,wind_direction_10m,is_day"
)
DAILY_FIELDS = (
    "weather_code,temperature_2m_max,temperature_2m_min,"
    "apparent_temperature_max,apparent_temperature_min,"
    "precipitation_sum,precipitation_probability_max,"
    "wind_speed_10m_max,wind_gusts_10m_max,sunrise,sunset,uv_index_max"
)

# WMO Weather interpretation codes used by Open-Meteo.
# https://open-meteo.com/en/docs -> "WMO Weather interpretation codes"
WMO_CODES = {
    0: ("Clear sky", "sunny"),
    1: ("Mainly clear", "mostly-sunny"),
    2: ("Partly cloudy", "partly-cloudy"),
    3: ("Overcast", "cloudy"),
    45: ("Fog", "fog"),
    48: ("Depositing rime fog", "fog"),
    51: ("Light drizzle", "drizzle"),
    53: ("Moderate drizzle", "drizzle"),
    55: ("Dense drizzle", "drizzle"),
    56: ("Light freezing drizzle", "sleet"),
    57: ("Dense freezing drizzle", "sleet"),
    61: ("Slight rain", "rain"),
    63: ("Moderate rain", "rain"),
    65: ("Heavy rain", "heavy-rain"),
    66: ("Light freezing rain", "sleet"),
    67: ("Heavy freezing rain", "sleet"),
    71: ("Slight snow fall", "snow"),
    73: ("Moderate snow fall", "snow"),
    75: ("Heavy snow fall", "snow"),
    77: ("Snow grains", "snow"),
    80: ("Slight rain showers", "rain"),
    81: ("Moderate rain showers", "rain"),
    82: ("Violent rain showers", "heavy-rain"),
    85: ("Slight snow showers", "snow"),
    86: ("Heavy snow showers", "snow"),
    95: ("Thunderstorm", "storm"),
    96: ("Thunderstorm with slight hail", "storm"),
    99: ("Thunderstorm with heavy hail", "storm"),
}


class WeatherLookupError(Exception):
    """Raised for any user-facing failure: bad location, API error, etc."""


def describe_weather_code(code):
    return WMO_CODES.get(int(code), (f"Unknown ({code})", "unknown"))


def geocode(location: str) -> dict:
    """Resolve a free-text place name to coordinates via Open-Meteo's
    geocoding API. Returns the single best match."""
    try:
        resp = requests.get(
            GEOCODING_URL,
            params={"name": location, "count": 1, "language": "en", "format": "json"},
            timeout=REQUEST_TIMEOUT_SECONDS,
        )
        resp.raise_for_status()
    except requests.RequestException as exc:
        raise WeatherLookupError(f"Could not reach the geocoding service: {exc}") from exc

    data = resp.json()
    results = data.get("results") or []
    if not results:
        raise WeatherLookupError(
            f"No location found matching '{location}'. Try a more specific "
            f"name, e.g. adding a country (\"Springfield, US\")."
        )

    top = results[0]
    return {
        "name": top.get("name"),
        "admin1": top.get("admin1"),
        "country": top.get("country"),
        "country_code": top.get("country_code"),
        "latitude": top.get("latitude"),
        "longitude": top.get("longitude"),
        "timezone": top.get("timezone"),
    }


def fetch_forecast(latitude: float, longitude: float, period: str) -> dict:
    """Fetch current conditions + daily forecast for the given coordinates.
    `period` controls how many days of daily data are requested."""
    if period not in FORECAST_DAYS_BY_PERIOD:
        raise ValueError(f"Unknown period: {period!r}")

    try:
        resp = requests.get(
            FORECAST_URL,
            params={
                "latitude": latitude,
                "longitude": longitude,
                "current": CURRENT_FIELDS,
                "daily": DAILY_FIELDS,
                "timezone": "auto",
                "forecast_days": FORECAST_DAYS_BY_PERIOD[period],
            },
            timeout=REQUEST_TIMEOUT_SECONDS,
        )
        resp.raise_for_status()
    except requests.RequestException as exc:
        raise WeatherLookupError(f"Could not reach the forecast service: {exc}") from exc

    return resp.json()


def build_report_data(geo: dict, forecast: dict, period: str) -> dict:
    """Shape the raw Open-Meteo response into the flat structure the report
    templates expect, for the given period."""
    daily = forecast.get("daily", {})
    daily_units = forecast.get("daily_units", {})
    dates = daily.get("time", [])

    def day_entry(i):
        code = daily["weather_code"][i]
        desc, icon = describe_weather_code(code)
        date_obj = datetime.strptime(dates[i], "%Y-%m-%d")
        return {
            "date": dates[i],
            "weekday": date_obj.strftime("%A"),
            "day_short": date_obj.strftime("%d %b"),
            "description": desc,
            "icon": icon,
            "temp_max": round(daily["temperature_2m_max"][i]),
            "temp_min": round(daily["temperature_2m_min"][i]),
            "feels_like_max": round(daily["apparent_temperature_max"][i]),
            "feels_like_min": round(daily["apparent_temperature_min"][i]),
            "precipitation_sum": daily["precipitation_sum"][i],
            "precipitation_probability": daily["precipitation_probability_max"][i],
            "wind_speed_max": round(daily["wind_speed_10m_max"][i]),
            "wind_gusts_max": round(daily["wind_gusts_10m_max"][i]),
            "sunrise": daily["sunrise"][i].split("T")[-1],
            "sunset": daily["sunset"][i].split("T")[-1],
            "uv_index_max": daily["uv_index_max"][i],
        }

    all_days = [day_entry(i) for i in range(len(dates))]

    location_label = geo["name"]
    if geo.get("admin1") and geo["admin1"] != geo["name"]:
        location_label += f", {geo['admin1']}"
    if geo.get("country"):
        location_label += f", {geo['country']}"

    data = {
        "period": period,
        "location_label": location_label,
        "location_name": geo["name"],
        "latitude": geo["latitude"],
        "longitude": geo["longitude"],
        "timezone": forecast.get("timezone", geo.get("timezone")),
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "units": {
            "temperature": daily_units.get("temperature_2m_max", "°C"),
            "wind_speed": daily_units.get("wind_speed_10m_max", "km/h"),
            "precipitation": daily_units.get("precipitation_sum", "mm"),
        },
        "attribution": "Weather data by Open-Meteo.com (CC BY 4.0)",
    }

    if period == "today":
        current = forecast.get("current", {})
        code = current.get("weather_code")
        desc, icon = describe_weather_code(code) if code is not None else ("Unknown", "unknown")
        data["current"] = {
            "temperature": round(current.get("temperature_2m", 0)),
            "feels_like": round(current.get("apparent_temperature", 0)),
            "humidity": current.get("relative_humidity_2m"),
            "precipitation": current.get("precipitation"),
            "wind_speed": round(current.get("wind_speed_10m", 0)),
            "wind_direction": current.get("wind_direction_10m"),
            "is_day": bool(current.get("is_day", 1)),
            "description": desc,
            "icon": icon,
        }
        data["today"] = all_days[0]
        data["days"] = [all_days[0]]
    elif period == "tomorrow":
        data["days"] = [all_days[1]]
    elif period == "week":
        data["days"] = all_days[:7]
    elif period == "fortnight":
        data["days"] = all_days[:14]

    return data


def get_weather_report_data(location: str, period: str) -> dict:
    """Top-level convenience function: geocode + fetch + shape in one call."""
    geo = geocode(location)
    forecast = fetch_forecast(geo["latitude"], geo["longitude"], period)
    return build_report_data(geo, forecast, period)


def main():
    parser = argparse.ArgumentParser(description="Fetch weather report data as JSON.")
    parser.add_argument("--location", required=True, help="Free-text place name")
    parser.add_argument(
        "--period", required=True, choices=list(FORECAST_DAYS_BY_PERIOD),
        help="today | tomorrow | week | fortnight",
    )
    args = parser.parse_args()

    try:
        data = get_weather_report_data(args.location, args.period)
    except WeatherLookupError as exc:
        print(json.dumps({"error": str(exc)}), file=sys.stderr)
        sys.exit(1)

    print(json.dumps(data, indent=2))


if __name__ == "__main__":
    main()
