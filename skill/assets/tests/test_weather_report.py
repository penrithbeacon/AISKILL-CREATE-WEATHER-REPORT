import sys

import pytest

import weather_report as wr
import fetch_weather as fw
from conftest import make_sample_geocode_response, make_sample_forecast_response


@pytest.fixture
def report_data():
    geo = make_sample_geocode_response()["results"][0]
    forecast = make_sample_forecast_response()
    return {
        period: fw.build_report_data(geo, forecast, period)
        for period in ["today", "tomorrow", "week", "fortnight"]
    }


# ---- format_text_report ----

def test_format_text_report_today(report_data):
    text = wr.format_text_report(report_data["today"])
    assert "Weather for Paris" in text
    assert "Now: 17" in text
    assert "Sunrise 05:53" in text
    assert "Open-Meteo.com" in text


def test_format_text_report_tomorrow(report_data):
    text = wr.format_text_report(report_data["tomorrow"])
    assert "Sunday" in text
    assert "Open-Meteo.com" in text


def test_format_text_report_week_lists_all_days(report_data):
    text = wr.format_text_report(report_data["week"])
    for day in report_data["week"]["days"]:
        assert day["weekday"] in text


def test_format_text_report_fortnight_lists_all_days(report_data):
    text = wr.format_text_report(report_data["fortnight"])
    for day in report_data["fortnight"]["days"]:
        assert day["weekday"] in text


# ---- main() CLI error path ----

def test_main_exits_nonzero_on_location_not_found(monkeypatch, capsys):
    def fake_get_data(location, period):
        raise fw.WeatherLookupError(f"No location found matching '{location}'.")

    monkeypatch.setattr(wr, "get_weather_report_data", fake_get_data)
    monkeypatch.setattr(sys, "argv", ["weather_report.py", "--location", "Nowhereville", "--period", "today"])

    with pytest.raises(SystemExit) as exc_info:
        wr.main()

    assert exc_info.value.code == 1
    captured = capsys.readouterr()
    assert "No location found" in captured.err


def test_main_defaults_period_and_format(monkeypatch, capsys, report_data):
    monkeypatch.setattr(wr, "get_weather_report_data", lambda location, period: report_data["today"])
    monkeypatch.setattr(sys, "argv", ["weather_report.py", "--location", "Paris"])

    wr.main()

    captured = capsys.readouterr()
    assert "Weather for Paris" in captured.out
