# AISKILL-CREATE-WEATHER-REPORT

**Create Weather Report** — Fetches current conditions and forecasts for a given location

| | |
|---|---|
| Version | `1.0.0` |
| License | `MIT` |
| Author | Anthony Harrison |
| Homepage | https://openaiskillpackage.com/ |
| Spec | [Open AI Skill Package Specification](https://openaiskillpackage.com/) |

---

## What This Skill Does

Looks up the weather for a place name the user gives it, using the free
[Open-Meteo](https://open-meteo.com/) API (no API key required), and
reports it back in one of three ways the user chooses each time the
skill runs:

- **Plain text** posted directly in the chat.
- A standalone **HTML** report file.
- A standalone **PDF** report file.

The user is always asked, on every run, for (1) the location and the
reporting period — today (default), tomorrow, a 7-day forecast, or a
14-day forecast — and (2) which of the three output formats to use. The
HTML and PDF outputs for a given period are rendered from the exact same
fixed Jinja2/CSS template, so the layout, fonts, colors, and A4 page
margins are identical every time that report is generated. See
`skill/SKILL.md` for the full procedure.

---

## Prerequisites

Before using this skill, ensure the following are available in the AI agent's environment:

- Python 3.8 or later
- `pip install requests jinja2` (add `weasyprint` only if the `pdf`
  format will be used)
- Network access to `geocoding-api.open-meteo.com` and
  `api.open-meteo.com`
- **macOS:** WeasyPrint needs a non-SIP-protected Python interpreter
  (e.g. a venv built from Homebrew's Python) plus Cairo and Pango
  installed via Homebrew. See `skill/SKILL.md` → Prerequisites for why,
  and the exact error this produces if skipped.

---

## Quick Start

Download the latest `.aiskill` file from the
[Releases](https://github.com/HarrisonOfTheNorth/AISKILL-CREATE-WEATHER-REPORT/releases)
page and point your AI agent at it, or run the scripts directly:

```bash
python3 skill/assets/scripts/weather_report.py --location "Paris" --period today --format text
```

---

## Skill Archive Contents

```
CREATE-WEATHER-REPORT-1.0.0.aiskill  (ZIP archive)
├── manifest.yaml          # identity & metadata
├── SKILL.md               # AI entry point — execution instructions
├── README.md              # this file (skill-level)
├── CHANGELOG.md           # version history
├── checksums.yaml         # SHA-256 integrity hashes
├── assets/
│   ├── scripts/           # fetch_weather.py, render_report.py, weather_report.py, weather_icons.py
│   ├── templates/         # base.html.j2 + today/tomorrow/week/fortnight report templates
│   ├── output/            # generated .html/.pdf reports land here (gitignored)
│   └── tests/             # pytest suite
└── inputs/
    └── schema.json        # input schema
```

---

## Development Workflow

Repository: https://github.com/HarrisonOfTheNorth/AISKILL-CREATE-WEATHER-REPORT.
It has two branches: `working` for active development, and `main`
reserved for completed releases.

```bash
# 1. Develop on the working branch
git checkout working

# 2. Edit skill files in skill/
#    - skill/SKILL.md        — execution instructions
#    - skill/assets/scripts/ — the computation
#    - skill/assets/templates/ — the HTML/PDF report templates
#    - skill/assets/tests/   — unit tests

# 3. Run tests (must pass before packaging)
.venv/bin/python3 -m pytest skill/assets/tests/ -v

# 4. Package skill/ into a dist/*.aiskill zip, regenerating checksums.yaml

# 5. Bump version in skill/manifest.yaml, update skill/CHANGELOG.md

# 6. Merge into main once ready for release
git checkout main
git merge working
git tag v[NEW-VERSION]

# 7. Push and publish a GitHub Release with the packaged .aiskill attached
git push origin main working --tags
gh release create v[NEW-VERSION] dist/CREATE-WEATHER-REPORT-[NEW-VERSION].aiskill
```

---

## Version History

See [CHANGELOG.md](CHANGELOG.md) for the full version history.

---

## License

MIT

---

## Contact

**Anthony Harrison** — widgets@penrithbeacon.com
