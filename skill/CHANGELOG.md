# Changelog — Create Weather Report

All notable changes to this skill are documented here.
Format follows [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).
Versions follow [Semantic Versioning](https://semver.org/).

---

## [1.0.0] — 2026-07-04

### Added
- Weather lookup via the free Open-Meteo geocoding + forecast APIs (no API key).
- Interactive location + period selection (today/tomorrow/week/fortnight) and
  output format selection (text/html/pdf), asked on every run.
- Fixed Jinja2/CSS report templates (`today`, `tomorrow`, `week`, `fortnight`)
  sharing a common design system, with explicit A4 page margins for both
  on-screen HTML and PDF export.
- Hand-authored inline SVG weather icons (no emoji/webfont dependency) for
  deterministic rendering across machines.
- ISO date-time filename prefixing so generated reports sort chronologically
  by filename alone.
- Full pytest suite covering geocoding, forecast parsing/slicing, filename
  generation, and HTML/PDF rendering.
