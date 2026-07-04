import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))


def make_sample_geocode_response(found=True):
    if not found:
        return {"results": []}
    return {
        "results": [
            {
                "name": "Paris",
                "admin1": "Île-de-France Region",
                "country": "France",
                "country_code": "FR",
                "latitude": 48.85341,
                "longitude": 2.3488,
                "timezone": "Europe/Paris",
            }
        ]
    }


def make_sample_forecast_response(num_days=16):
    dates = [f"2026-07-{4 + i:02d}" for i in range(num_days)]
    codes = [0, 3, 3, 2, 1, 2, 3, 3, 2, 61, 61, 2, 3, 2, 2, 2][:num_days]
    return {
        "timezone": "Europe/Paris",
        "current": {
            "temperature_2m": 17.2,
            "relative_humidity_2m": 61,
            "apparent_temperature": 16.1,
            "precipitation": 0.0,
            "weather_code": 0,
            "wind_speed_10m": 6.3,
            "wind_direction_10m": 250,
            "is_day": 1,
        },
        "daily_units": {
            "temperature_2m_max": "°C",
            "wind_speed_10m_max": "km/h",
            "precipitation_sum": "mm",
        },
        "daily": {
            "time": dates,
            "weather_code": codes,
            "temperature_2m_max": [30.0 + i for i in range(num_days)],
            "temperature_2m_min": [16.0 + i for i in range(num_days)],
            "apparent_temperature_max": [28.0 + i for i in range(num_days)],
            "apparent_temperature_min": [15.0 + i for i in range(num_days)],
            "precipitation_sum": [0.0] * num_days,
            "precipitation_probability_max": [0] * num_days,
            "wind_speed_10m_max": [15.0] * num_days,
            "wind_gusts_10m_max": [33.0] * num_days,
            "sunrise": [f"{d}T05:53" for d in dates],
            "sunset": [f"{d}T21:56" for d in dates],
            "uv_index_max": [7.25] * num_days,
        },
    }
