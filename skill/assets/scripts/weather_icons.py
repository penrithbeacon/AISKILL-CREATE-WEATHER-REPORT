"""
weather_icons.py — WEATHER v1.0.0

Fixed, hand-authored monochrome SVG icon set keyed by the icon names produced
in fetch_weather.describe_weather_code(). Deliberately not emoji/webfont
based: emoji glyphs render differently (or not at all) depending on which
color-emoji font happens to be installed on the host machine, which would
break the "identical output every run" requirement. Plain inline SVG with
currentColor strokes renders identically everywhere WeasyPrint or a browser
can run, with no external font or network dependency.
"""

_STROKE = 'fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"'

_SUN = '<circle cx="24" cy="22" r="8" %s/><g %s><path d="M24 4v5M24 35v5M6 22h5M37 22h5M11 9l3.5 3.5M33.5 9L30 12.5M11 35l3.5-3.5M33.5 35L30 31.5"/></g>' % (_STROKE, _STROKE)
_CLOUD = '<path d="M14 33h20a7 7 0 0 0 1-13.9A10 10 0 0 0 15.6 22.6 6 6 0 0 0 14 33z" %s/>' % _STROKE
_SMALL_SUN_BEHIND = '<circle cx="17" cy="16" r="6" %s/>' % _STROKE
_FOG_LINES = '<path d="M9 38h30M9 32h30" %s/>' % _STROKE
_RAIN_LIGHT = '<path d="M18 37l-2 4M25 37l-2 4M32 37l-2 4" %s/>' % _STROKE
_RAIN_HEAVY = '<path d="M16 37l-3 5M23 37l-3 5M30 37l-3 5M37 37l-3 5" %s/>' % _STROKE
_SNOW = ('<g %s>'
         '<path d="M18 36v6M15 39h6"/>'
         '<path d="M25 36v6M22 39h6"/>'
         '<path d="M32 36v6M29 39h6"/>'
         '</g>') % _STROKE
_BOLT = '<path d="M25 34l-6 9h6l-3 7 9-11h-6l4-5z" fill="currentColor" stroke="currentColor" stroke-width="1" stroke-linejoin="round"/>'
_QUESTION = '<circle cx="24" cy="24" r="16" %s/><text x="24" y="30" font-size="16" text-anchor="middle" fill="currentColor" stroke="none">?</text>' % _STROKE

SVG_ICONS = {
    "sunny": f'<svg viewBox="0 0 48 48">{_SUN}</svg>',
    "mostly-sunny": f'<svg viewBox="0 0 48 48"><g transform="translate(-4,-2)">{_SUN}</g>{_CLOUD}</svg>',
    "partly-cloudy": f'<svg viewBox="0 0 48 48">{_SMALL_SUN_BEHIND}{_CLOUD}</svg>',
    "cloudy": f'<svg viewBox="0 0 48 48">{_CLOUD}</svg>',
    "fog": f'<svg viewBox="0 0 48 48">{_CLOUD}{_FOG_LINES}</svg>',
    "drizzle": f'<svg viewBox="0 0 48 48">{_CLOUD}{_RAIN_LIGHT}</svg>',
    "sleet": f'<svg viewBox="0 0 48 48">{_CLOUD}{_RAIN_LIGHT}{_SNOW}</svg>',
    "rain": f'<svg viewBox="0 0 48 48">{_CLOUD}{_RAIN_HEAVY}</svg>',
    "heavy-rain": f'<svg viewBox="0 0 48 48">{_CLOUD}{_RAIN_HEAVY}</svg>',
    "snow": f'<svg viewBox="0 0 48 48">{_CLOUD}{_SNOW}</svg>',
    "storm": f'<svg viewBox="0 0 48 48">{_CLOUD}{_BOLT}</svg>',
    "unknown": f'<svg viewBox="0 0 48 48">{_QUESTION}</svg>',
}


def icon_svg(icon_key: str) -> str:
    return SVG_ICONS.get(icon_key, SVG_ICONS["unknown"])
