#!/usr/bin/env python3
"""
weather_report.py — WEATHER v1.0.0

Single entry point the skill's SKILL.md tells the AI agent to run. Ties
together fetch_weather.py (Open-Meteo lookup) and render_report.py
(HTML/PDF templating) behind one CLI, and also implements the plain-text
chat output format (which has no template, since it's read directly by
the user in conversation rather than saved to a file).

Usage:
    python3 weather_report.py --location "<place>" --period {today,tomorrow,week,fortnight} \
        --format {text,html,pdf} [--output-dir <dir>]

On success, prints either the plain-text report (format=text) or the
absolute path to the file that was written (format=html/pdf) to stdout.
On failure, prints a one-line error message to stderr and exits non-zero.
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from fetch_weather import get_weather_report_data, WeatherLookupError  # noqa: E402
import render_report  # noqa: E402


def format_text_report(data: dict) -> str:
    lines = []
    lines.append(f"Weather for {data['location_label']}")
    lines.append(render_report.PERIOD_LABELS[data["period"]])
    lines.append("")

    if data["period"] == "today":
        c = data["current"]
        t = data["today"]
        lines.append(f"Now: {c['temperature']}{data['units']['temperature']}, {c['description']} "
                      f"(feels like {c['feels_like']}{data['units']['temperature']})")
        lines.append(f"Humidity {c['humidity']}% | Wind {c['wind_speed']} {data['units']['wind_speed']} | "
                      f"Precipitation {c['precipitation']} {data['units']['precipitation']}")
        lines.append(f"Today's high/low: {t['temp_max']}{data['units']['temperature']} / "
                      f"{t['temp_min']}{data['units']['temperature']}")
        lines.append(f"Chance of precipitation: {t['precipitation_probability']}% | "
                      f"Max wind gust: {t['wind_gusts_max']} {data['units']['wind_speed']} | "
                      f"UV index: {t['uv_index_max']}")
        lines.append(f"Sunrise {t['sunrise']} | Sunset {t['sunset']}")
    elif data["period"] == "tomorrow":
        d = data["days"][0]
        lines.append(f"{d['weekday']} {d['day_short']}: {d['description']}, "
                      f"{d['temp_max']}{data['units']['temperature']} / {d['temp_min']}{data['units']['temperature']}")
        lines.append(f"Feels like {d['feels_like_max']}{data['units']['temperature']} / "
                      f"{d['feels_like_min']}{data['units']['temperature']}")
        lines.append(f"Chance of precipitation: {d['precipitation_probability']}% | "
                      f"Max wind gust: {d['wind_gusts_max']} {data['units']['wind_speed']} | "
                      f"UV index: {d['uv_index_max']}")
        lines.append(f"Sunrise {d['sunrise']} | Sunset {d['sunset']}")
    else:
        for d in data["days"]:
            lines.append(
                f"{d['weekday']:<10} {d['day_short']:<7} {d['description']:<18} "
                f"{d['temp_max']:>3}{data['units']['temperature']}/{d['temp_min']:>3}{data['units']['temperature']}  "
                f"precip {d['precipitation_probability']:>3}%  wind {d['wind_speed_max']:>3} {data['units']['wind_speed']}"
            )

    lines.append("")
    lines.append(data["attribution"])
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Fetch and report the weather for a location.")
    parser.add_argument("--location", required=True, help="Free-text place name, e.g. 'Sydney, Australia'")
    parser.add_argument(
        "--period", default="today", choices=["today", "tomorrow", "week", "fortnight"],
        help="Reporting period (default: today)",
    )
    parser.add_argument(
        "--format", default="text", choices=["text", "html", "pdf"],
        help="Output format (default: text)",
    )
    parser.add_argument(
        "--output-dir", default=str(render_report.DEFAULT_OUTPUT_DIR),
        help="Directory to write .html/.pdf files into (ignored for --format text)",
    )
    args = parser.parse_args()

    try:
        data = get_weather_report_data(args.location, args.period)
    except WeatherLookupError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)

    if args.format == "text":
        print(format_text_report(data))
    elif args.format == "html":
        path = render_report.write_html_file(data, args.output_dir)
        print(str(path))
    else:
        path = render_report.write_pdf_file(data, args.output_dir)
        print(str(path))


if __name__ == "__main__":
    main()
