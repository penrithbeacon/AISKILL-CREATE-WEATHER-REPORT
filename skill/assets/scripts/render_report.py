#!/usr/bin/env python3
"""
render_report.py — WEATHER v1.0.0

Renders weather report data (as produced by fetch_weather.get_weather_report_data)
into the fixed HTML templates in assets/templates/, and optionally converts
that HTML to PDF with WeasyPrint. Both outputs are generated from the exact
same template + CSS, so the .html and .pdf for a given report are always
laid out identically (page size, margins, fonts, colors).

Filenames use an ISO date-time prefix (YYYYMMDD-HHMMSS) so that a plain
alphabetical directory listing is also a chronological listing.
"""

import argparse
import json
import re
import sys
from datetime import datetime
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape

sys.path.insert(0, str(Path(__file__).parent))
from weather_icons import icon_svg  # noqa: E402

TEMPLATES_DIR = Path(__file__).parent.parent / "templates"
DEFAULT_OUTPUT_DIR = Path(__file__).parent.parent / "output"

PERIOD_LABELS = {
    "today": "Today's Weather",
    "tomorrow": "Tomorrow's Forecast",
    "week": "7-Day Forecast",
    "fortnight": "14-Day Forecast",
}

_env = Environment(
    loader=FileSystemLoader(str(TEMPLATES_DIR)),
    autoescape=select_autoescape(["html", "j2"]),
)
_env.filters["icon_svg"] = icon_svg


def slugify(text: str) -> str:
    slug = re.sub(r"[^A-Za-z0-9]+", "-", text.strip().lower())
    return slug.strip("-") or "location"


def make_filename(location_name: str, period: str, ext: str, when: datetime = None) -> str:
    when = when or datetime.now()
    timestamp = when.strftime("%Y%m%d-%H%M%S")
    return f"{timestamp}_{slugify(location_name)}_{period}.{ext}"


def format_lat_lon(latitude: float, longitude: float) -> str:
    ns = "N" if latitude >= 0 else "S"
    ew = "E" if longitude >= 0 else "W"
    return f"{abs(latitude):.2f}°{ns}, {abs(longitude):.2f}°{ew}"


def prepare_context(data: dict) -> dict:
    """Add display-only fields the templates need, without mutating the
    original report data dict."""
    context = dict(data)
    generated = datetime.fromisoformat(data["generated_at"])
    context["generated_at_display"] = generated.strftime("%-d %B %Y at %H:%M")
    context["period_label"] = PERIOD_LABELS[data["period"]]
    context["lat_lon_display"] = format_lat_lon(data["latitude"], data["longitude"])
    return context


def render_html_string(data: dict) -> str:
    period = data["period"]
    template = _env.get_template(f"{period}.html.j2")
    return template.render(**prepare_context(data))


def write_html_file(data: dict, output_dir: Path = DEFAULT_OUTPUT_DIR) -> Path:
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    filename = make_filename(data["location_name"], data["period"], "html")
    path = output_dir / filename
    path.write_text(render_html_string(data), encoding="utf-8")
    return path


def write_pdf_file(data: dict, output_dir: Path = DEFAULT_OUTPUT_DIR) -> Path:
    # Imported lazily: WeasyPrint pulls in Cairo/Pango bindings that are only
    # needed for the pdf format, not for html/text.
    from weasyprint import HTML

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    filename = make_filename(data["location_name"], data["period"], "pdf")
    path = output_dir / filename
    html_str = render_html_string(data)
    HTML(string=html_str, base_url=str(TEMPLATES_DIR)).write_pdf(str(path))
    return path


def main():
    parser = argparse.ArgumentParser(
        description="Render a weather report (as JSON from fetch_weather.py) to HTML or PDF."
    )
    parser.add_argument("--data-json", required=True, help="Path to JSON file, or '-' for stdin")
    parser.add_argument("--format", required=True, choices=["html", "pdf"])
    parser.add_argument("--output-dir", default=str(DEFAULT_OUTPUT_DIR))
    args = parser.parse_args()

    raw = sys.stdin.read() if args.data_json == "-" else Path(args.data_json).read_text()
    data = json.loads(raw)

    if args.format == "html":
        path = write_html_file(data, args.output_dir)
    else:
        path = write_pdf_file(data, args.output_dir)

    print(str(path))


if __name__ == "__main__":
    main()
