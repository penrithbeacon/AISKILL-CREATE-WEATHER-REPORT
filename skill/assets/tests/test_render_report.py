import html
import re
from datetime import datetime

import pytest

import render_report as rr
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


# ---- slugify ----

@pytest.mark.parametrize("text,expected", [
    ("Paris", "paris"),
    ("New York City", "new-york-city"),
    ("São Paulo", "s-o-paulo"),
    ("  Springfield, IL  ", "springfield-il"),
])
def test_slugify(text, expected):
    assert rr.slugify(text) == expected


def test_slugify_empty_falls_back():
    assert rr.slugify("!!!") == "location"


# ---- make_filename ----

def test_make_filename_format():
    when = datetime(2026, 7, 4, 15, 30, 0)
    name = rr.make_filename("Paris", "today", "pdf", when=when)
    assert name == "20260704-153000_paris_today.pdf"


def test_make_filename_sorts_chronologically():
    earlier = rr.make_filename("Paris", "today", "html", when=datetime(2026, 7, 4, 9, 0, 0))
    later = rr.make_filename("Paris", "today", "html", when=datetime(2026, 7, 4, 10, 0, 0))
    assert sorted([later, earlier]) == [earlier, later]


# ---- format_lat_lon ----

@pytest.mark.parametrize("lat,lon,expected", [
    (48.85, 2.35, "48.85°N, 2.35°E"),
    (-33.87, 151.21, "33.87°S, 151.21°E"),
    (40.71, -74.01, "40.71°N, 74.01°W"),
])
def test_format_lat_lon(lat, lon, expected):
    assert rr.format_lat_lon(lat, lon) == expected


# ---- render_html_string ----

@pytest.mark.parametrize("period", ["today", "tomorrow", "week", "fortnight"])
def test_render_html_string_all_periods(report_data, period):
    rendered = rr.render_html_string(report_data[period])
    assert "<html" in rendered
    assert "Paris" in rendered
    # Compare against the HTML-unescaped text since labels like
    # "Today's Weather" are correctly entity-escaped (') in the markup.
    assert rr.PERIOD_LABELS[period] in html.unescape(rendered)
    assert "Open-Meteo.com" in rendered
    # No unresolved Jinja placeholders should leak into the output.
    assert "{{" not in rendered
    assert "{%" not in rendered


def test_render_html_string_today_shows_current_temp(report_data):
    rendered = rr.render_html_string(report_data["today"])
    assert "17°C" in rendered


def test_render_html_string_week_shows_all_days(report_data):
    rendered = rr.render_html_string(report_data["week"])
    for day in report_data["week"]["days"]:
        assert day["weekday"] in rendered


# ---- write_html_file ----

def test_write_html_file(tmp_path, report_data):
    path = rr.write_html_file(report_data["today"], output_dir=tmp_path)
    assert path.exists()
    assert re.match(r"\d{8}-\d{6}_paris_today\.html", path.name)
    assert "Paris" in path.read_text(encoding="utf-8")


# ---- write_pdf_file ----

def test_write_pdf_file(tmp_path, report_data):
    pytest.importorskip("weasyprint")
    path = rr.write_pdf_file(report_data["fortnight"], output_dir=tmp_path)
    assert path.exists()
    assert path.suffix == ".pdf"
    assert path.stat().st_size > 0
