import pytest
import requests

import fetch_weather as fw
from conftest import make_sample_geocode_response, make_sample_forecast_response


class FakeResponse:
    def __init__(self, json_data, status_code=200):
        self._json = json_data
        self.status_code = status_code

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError(f"HTTP {self.status_code}")

    def json(self):
        return self._json


# ---- describe_weather_code ----

def test_describe_weather_code_known():
    desc, icon = fw.describe_weather_code(0)
    assert desc == "Clear sky"
    assert icon == "sunny"


def test_describe_weather_code_unknown():
    desc, icon = fw.describe_weather_code(999)
    assert "Unknown" in desc
    assert icon == "unknown"


# ---- geocode ----

def test_geocode_success(monkeypatch):
    monkeypatch.setattr(
        fw.requests, "get",
        lambda *a, **k: FakeResponse(make_sample_geocode_response(found=True)),
    )
    result = fw.geocode("Paris")
    assert result["name"] == "Paris"
    assert result["country"] == "France"
    assert result["latitude"] == pytest.approx(48.85341)


def test_geocode_not_found(monkeypatch):
    monkeypatch.setattr(
        fw.requests, "get",
        lambda *a, **k: FakeResponse(make_sample_geocode_response(found=False)),
    )
    with pytest.raises(fw.WeatherLookupError, match="No location found"):
        fw.geocode("Nonexistentville")


def test_geocode_network_error(monkeypatch):
    def raise_conn_error(*a, **k):
        raise requests.ConnectionError("boom")

    monkeypatch.setattr(fw.requests, "get", raise_conn_error)
    with pytest.raises(fw.WeatherLookupError, match="Could not reach"):
        fw.geocode("Paris")


# ---- fetch_forecast ----

def test_fetch_forecast_invalid_period():
    with pytest.raises(ValueError):
        fw.fetch_forecast(48.8, 2.3, "decade")


def test_fetch_forecast_success(monkeypatch):
    monkeypatch.setattr(
        fw.requests, "get",
        lambda *a, **k: FakeResponse(make_sample_forecast_response()),
    )
    result = fw.fetch_forecast(48.8, 2.3, "today")
    assert "daily" in result
    assert "current" in result


# ---- build_report_data ----

@pytest.fixture
def geo():
    return make_sample_geocode_response()["results"][0]


@pytest.fixture
def forecast():
    return make_sample_forecast_response()


def test_build_report_data_today(geo, forecast):
    data = fw.build_report_data(geo, forecast, "today")
    assert data["period"] == "today"
    assert data["location_label"] == "Paris, Île-de-France Region, France"
    assert data["current"]["temperature"] == 17
    assert data["today"]["date"] == "2026-07-04"
    assert len(data["days"]) == 1


def test_build_report_data_tomorrow(geo, forecast):
    data = fw.build_report_data(geo, forecast, "tomorrow")
    assert len(data["days"]) == 1
    assert data["days"][0]["date"] == "2026-07-05"
    assert "current" not in data


def test_build_report_data_week(geo, forecast):
    data = fw.build_report_data(geo, forecast, "week")
    assert len(data["days"]) == 7
    assert data["days"][0]["date"] == "2026-07-04"
    assert data["days"][-1]["date"] == "2026-07-10"


def test_build_report_data_fortnight(geo, forecast):
    data = fw.build_report_data(geo, forecast, "fortnight")
    assert len(data["days"]) == 14
    assert data["days"][-1]["date"] == "2026-07-17"


def test_build_report_data_day_fields_rounded(geo, forecast):
    data = fw.build_report_data(geo, forecast, "week")
    day = data["days"][0]
    assert isinstance(day["temp_max"], int)
    assert isinstance(day["temp_min"], int)
    assert day["weekday"] == "Saturday"


def test_build_report_data_attribution_present(geo, forecast):
    data = fw.build_report_data(geo, forecast, "today")
    assert "Open-Meteo.com" in data["attribution"]


# ---- get_weather_report_data (integration of geocode + fetch_forecast) ----

def test_get_weather_report_data_end_to_end(monkeypatch):
    responses = [
        FakeResponse(make_sample_geocode_response()),
        FakeResponse(make_sample_forecast_response()),
    ]

    def fake_get(url, *a, **k):
        return responses.pop(0)

    monkeypatch.setattr(fw.requests, "get", fake_get)
    data = fw.get_weather_report_data("Paris", "week")
    assert data["location_name"] == "Paris"
    assert len(data["days"]) == 7
