# Create Weather Report

Fetches current conditions and forecasts for a given location, using the
free Open-Meteo API (no API key required). Reports back as plain chat
text, or as a pixel-consistent `.html` page or `.pdf` document generated
from a fixed set of Jinja2/CSS templates.

**Version:** 1.0.0
**License:** MIT
**Author:** Anthony Harrison
**Homepage:** https://openaiskillpackage.com/

---

## Prerequisites

- Python 3.8+
- `pip install requests jinja2` (add `weasyprint` if you want the `pdf`
  format)
- On macOS, WeasyPrint needs a non-SIP-protected Python (e.g. a venv built
  from Homebrew's Python) plus Cairo and Pango installed via Homebrew —
  see `SKILL.md` → Prerequisites for the full explanation and the exact
  failure mode if this is skipped.
- Network access to `geocoding-api.open-meteo.com` and
  `api.open-meteo.com` (both free, no key).

---

## Quick Start

```bash
# Plain text, current conditions
python3 assets/scripts/weather_report.py --location "Paris" --period today --format text

# 14-day forecast as a PDF
python3 assets/scripts/weather_report.py --location "Tokyo, Japan" --period fortnight --format pdf
```

See `SKILL.md` for the full interactive procedure an AI agent follows
when running this skill (it always asks the user for location/period and
output format first).

---

## Inputs

See `inputs/schema.json` for the full schema. In short: `location`
(required, free text), `period` (`today` default, or `tomorrow`/`week`/
`fortnight`), `format` (`text` default, or `html`/`pdf`), and `output_dir`
(only used for `html`/`pdf`).

---

## Output

- **`text`** — a short formatted report printed to stdout / posted in
  chat. Nothing is written to disk.
- **`html`** / **`pdf`** — a file written to `output_dir` (default
  `assets/output/`), named `YYYYMMDD-HHMMSS_<location-slug>_<period>.<ext>`
  so that sorting the directory alphabetically also sorts it
  chronologically. Every report for a given period uses the same fixed
  template (`assets/templates/{period}.html.j2`), so the layout, fonts,
  colors, and A4 page margins (20mm top/bottom, 18mm left/right) are
  identical every time it's generated.

All output includes the required Open-Meteo attribution
("Weather data by Open-Meteo.com (CC BY 4.0)") — do not remove it.

---

## Source Repository

https://github.com/HarrisonOfTheNorth/AISKILL-CREATE-WEATHER-REPORT — two
branches: `main` (releases) and `working` (active development).
