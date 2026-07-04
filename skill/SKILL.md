# Create Weather Report

**Skill:** `CREATE-WEATHER-REPORT-1.0.0.aiskill`
**Type:** procedural
**Homepage:** https://openaiskillpackage.com/

Fetches current conditions and forecasts for a given location from the
Open-Meteo API and reports them back to the user as plain chat text, a
pixel-consistent HTML page, or a pixel-consistent PDF document.

---

## Prerequisites

- Python 3.8 or later
- pip packages: `requests`, `jinja2`, and (only if the user picks the `pdf`
  format) `weasyprint`
- **macOS only:** the system Python at `/usr/bin/python3` is
  SIP-protected and silently ignores `DYLD_LIBRARY_PATH`, which breaks
  WeasyPrint's ability to find Cairo/Pango/GLib even when they are
  installed via Homebrew. Use a non-system Python interpreter — either a
  virtualenv created from Homebrew's Python (`/opt/homebrew/bin/python3 -m
  venv .venv`) or Homebrew's Python directly. This repo already has a
  `.venv/` with all three packages installed; prefer `.venv/bin/python3`
  when running any script in this skill from within this repo.
- WeasyPrint also needs Cairo, Pango, and GLib available on the system
  (on this machine, installed via Homebrew: `cairo`, `pango`; GLib comes
  along as a dependency of those). No further system libraries were
  needed to get PDF export working here.
- Network access to `geocoding-api.open-meteo.com` and `api.open-meteo.com`
  (both free, no API key).

**If any of the above is missing when the skill runs:** identify exactly
what needs installing (package name + install command), explain it to the
user, and get explicit consent before running any install command
(`pip install ...`, `brew install ...`, etc.). Never install silently.

---

## Inputs

This skill is interactive. **Every time it runs, ask the user two
questions before doing anything else** (do not assume defaults silently
for either one — only apply the stated default if the user has no
preference when asked):

**Question 1 — Location and period.** Ask for:
- The **location** (any free-text place name, e.g. "Paris", "Springfield,
  IL", "Sydney, Australia"). More specific queries resolve more
  reliably — if the location is ambiguous or not found, tell the user
  and ask them to be more specific (e.g. add a country or region).
- The **reporting period**, one of:
  | Value | Meaning | Default |
  |---|---|---|
  | `today` | Current conditions + today's high/low/sunrise/sunset | **Yes — default if the user doesn't specify** |
  | `tomorrow` | Forecast for tomorrow only | |
  | `week` | 7-day daily forecast | |
  | `fortnight` | 14-day daily forecast | |

**Question 2 — Output format.** Ask which of the three output formats the
user wants:
| Value | Meaning |
|---|---|
| `text` | Formatted plain text posted directly in the chat — no file is written |
| `html` | A standalone `.html` report file, saved to disk |
| `pdf` | A standalone `.pdf` report file, saved to disk |

Full machine-readable schema: `inputs/schema.json`.

---

## Execution

### Step 1 — Ask the two required questions

Ask the user for location + period, and separately for output format, as
described above. Do not proceed until both are answered.

### Step 2 — Verify dependencies

Check that `requests` and `jinja2` (and `weasyprint`, if format is `pdf`)
are importable by the Python interpreter you're about to use. If not,
follow the consent process in Prerequisites before installing anything.

### Step 3 — Run the report

Run `assets/scripts/weather_report.py` with the answers from Step 1:

```bash
python3 assets/scripts/weather_report.py \
  --location "<location>" \
  --period <today|tomorrow|week|fortnight> \
  --format <text|html|pdf> \
  --output-dir assets/output
```

- `--period` defaults to `today` if omitted.
- `--format` defaults to `text` if omitted.
- `--output-dir` defaults to `assets/output` (relative to this skill's
  directory) if omitted — only relevant for `html`/`pdf`. Files are named
  `YYYYMMDD-HHMMSS_<location-slug>_<period>.<ext>`, e.g.
  `20260704-153000_paris_today.pdf`. Because the timestamp prefix is
  ISO-ordered (year-month-day-hour-minute-second), a plain alphabetical
  directory listing is automatically a chronological listing — no need to
  sort by modified date.

The script prints one of:
- the full plain-text report (format `text`) — relay this to the user
  verbatim in the chat, in a code block or as-is
- the absolute path of the file just written (format `html`/`pdf`) — tell
  the user the file path, and offer to open it if you have a way to do so

On failure, the script prints `Error: <reason>` to stderr and exits
non-zero — see Error Handling below.

---

## Report Templates (HTML/PDF pixel-consistency contract)

The `html` and `pdf` outputs for a given period are generated from the
**same fixed Jinja2 template + CSS**, so the layout, fonts, colors,
spacing, and page margins are identical every time the skill is run for
that period, and identical between the `.html` and `.pdf` versions of the
same report:

| Period | Template file |
|---|---|
| `today` | `assets/templates/today.html.j2` |
| `tomorrow` | `assets/templates/tomorrow.html.j2` |
| `week` | `assets/templates/week.html.j2` |
| `fortnight` | `assets/templates/fortnight.html.j2` |

All four extend `assets/templates/base.html.j2`, which defines the shared
design system (fonts, colors, header/footer, page margins) so all reports
share the same look and feel. `week` and `fortnight` additionally share
`assets/templates/_days_table.html.j2` for the actual per-day row layout.

Page geometry is fixed explicitly, not left to auto-flow:
- Page size: A4, margin **20mm top/bottom, 18mm left/right** — set via
  CSS `@page` (applies to the PDF export) and mirrored with matching
  `.page` padding for on-screen viewing of the raw `.html` file, so the
  margins look the same whether the file is opened in a browser or
  exported to PDF.
- All spacing/sizing in the templates uses fixed units (`mm`/`pt`), not
  percentages or `px`, so nothing reflows based on content length.
- Weather condition icons are hand-authored inline SVG
  (`assets/scripts/weather_icons.py`), not emoji or a webfont — this
  avoids the report looking different depending on which color-emoji font
  happens to be installed on the machine running the skill.
- Do not edit these templates on a per-run basis. If the visual design
  needs to change, edit the template files themselves (a deliberate,
  reviewed change), not the generated output.

**Do not add new templates for periods beyond the four listed above**
without also updating `PERIOD_LABELS` in `assets/scripts/render_report.py`.

---

## Expected Output

**`text` format**, e.g. for `--period today`:
```
Weather for Paris, Île-de-France Region, France
Today's Weather

Now: 17°C, Clear sky (feels like 16°C)
Humidity 61% | Wind 6 km/h | Precipitation 0.0 mm
Today's high/low: 30°C / 16°C
Chance of precipitation: 0% | Max wind gust: 33 km/h | UV index: 7.25
Sunrise 05:53 | Sunset 21:56

Weather data by Open-Meteo.com (CC BY 4.0)
```

**`html`/`pdf` formats:** a file path like
`assets/output/20260704-065300_paris_today.pdf`. The document itself shows
a header (location, period, generation timestamp, timezone, coordinates),
a content section specific to the period (hero card for `today`/
`tomorrow`, a table of days for `week`/`fortnight`), and a footer with the
Open-Meteo attribution (required by its CC BY 4.0 license — never remove
it) and coordinates.

---

## Error Handling

- **Location not found:** the script exits with
  `Error: No location found matching '<location>'. Try a more specific
  name...` — relay this to the user and ask them to rephrase the
  location (e.g. add a country/region).
- **Network/API failure:** the script exits with
  `Error: Could not reach the geocoding/forecast service: <detail>` —
  tell the user the weather service could not be reached and offer to
  retry.
- **Missing Python packages:** `ModuleNotFoundError` before the script
  even runs — identify the missing package, explain the install command,
  and get the user's consent before running it (see Prerequisites).
- **WeasyPrint import/library errors on macOS** (e.g.
  `OSError: cannot load library 'libgobject-2.0-0'`): this means the
  script is being run with the SIP-protected system Python instead of a
  Homebrew-based one. Re-run using `.venv/bin/python3` (or another
  non-system interpreter) instead of `/usr/bin/python3`.
- **Unexpected/garbled data:** if Open-Meteo's response shape changes and
  a `KeyError`/`IndexError` surfaces, report the raw error to the user
  rather than guessing at a fix — do not silently substitute placeholder
  data into a report.
