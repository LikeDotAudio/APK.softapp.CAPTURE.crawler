# Part of the APK.audio project — http://APK.audio — made by Anthony Kuzub
# MIT Licence. Free, for everyone, for ever. Full text in LICENSE at the root.
"""Single palette for the Thick crawler UI -- the Solar Orange dark theme.

Owns every colour literal the app uses: the application, surface and input
backgrounds, the border, the main and muted text, the primary accent and its
hover, and the syntax colours gui_module binds to its "dir", "file" and
"import" Text tags. COLOR_HEADER is declared here but nothing reads it -- the
"header" tag is configured from COLOR_PRIMARY.

Every tab imports this with `from ..styles import *`, so each name is public
and a rename breaks callers silently. Constants only: no Tk import, no ttk
Style object, no widget configuration, which is why it can be imported before
a root window exists. Per-widget styles are built by gui_module and the tabs.
"""

# The accent and its hover are stated once, in contracts/tokens/brand.json at the
# APK.audio repository root, and read here rather than spelled. No fallback and
# no second spelling: a default would go on painting the old colour after the
# token moved -- the drift the old `check.sh brand` lane refused (retired with
# the old orchestrator in 2240c51e5; nothing checks it now). PLAN-218.01.
import json as _json
import os as _os

# Found by walking up from this file to the first ancestor that holds
# contracts/tokens/brand.json -- the monorepo root, wherever this repo is
# checked out under it. (Until 2026-10 this spelled the pre-reorg
# APK:PODS/APK:BareMetal/SRC/contracts/... path, which no longer exists, so the
# window never opened.)
_REL_BRAND_PARTS = ("contracts", "tokens", "brand.json")
_dir = _os.path.abspath(__file__)
_brand_path = None

while True:
    _parent = _os.path.dirname(_dir)
    if _parent == _dir:
        break
    _candidate = _os.path.join(_parent, *_REL_BRAND_PARTS)
    if _os.path.exists(_candidate):
        _brand_path = _candidate
        break
    _dir = _parent

if not _brand_path:
    raise FileNotFoundError(
        "Could not locate the brand token file 'contracts/tokens/brand.json' "
        f"walking up from '{_os.path.abspath(__file__)}'. The crawler reads its "
        "accent from the APK.audio monorepo; run it from a checkout of that repo."
    )

try:
    with open(_brand_path, encoding="utf-8") as _brand_tokens:
        _BRAND = _json.load(_brand_tokens)
    _ACCENT = _BRAND["accent"]["hex"].upper()
    _ACCENT_HOVER = _BRAND["accentHover"]["hex"].upper()
except (OSError, KeyError, ValueError) as _err:
    raise FileNotFoundError(
        f"Failed to read the accent from brand token file '{_brand_path}': {_err}"
    ) from _err

COLOR_PRIMARY = _ACCENT         # Solar Orange (Main buttons, active tabs)
COLOR_PRIMARY_HOVER = _ACCENT_HOVER  # brand accentHover (hover states)
COLOR_BACKGROUND_APP = "#121212"        # Deep Void (Main window background)
COLOR_BACKGROUND_SURFACE = "#1E1E1E"    # Gunmetal (Cards, sidebars, panels)
COLOR_BACKGROUND_INPUT = "#2C2C2C"      # Slightly lighter for input fields
COLOR_BORDER = "#333333"        # Carbon (Borders, dividers)
COLOR_TEXT_MAIN = "#E0E0E0"     # Starlight (Main text)
COLOR_TEXT_MUTED = "#A0A0A0"    # Ash (Secondary text)

# Syntax Highlighting Colors
COLOR_DIRECTORY = "#6a9955"
COLOR_FILE = "#569cd6"
COLOR_HEADER = _ACCENT  # Using primary accent for headers
COLOR_IMPORT = "#4ec9b0"
