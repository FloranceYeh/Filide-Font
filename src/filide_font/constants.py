"""Grid, stroke, version, and font metric constants for Filide Font."""

from pathlib import Path

_VERSION_FILE = Path(__file__).resolve().parents[2] / "VERSION"
VERSION = _VERSION_FILE.read_text(encoding="utf-8").strip() if _VERSION_FILE.exists() else "1.0"
FONT_VERSION_STR = f"Version {float(VERSION):.3f}"

# Grid specification (SVG coords: x right, y down)
# Cell advance = 12.0 units -> scaled * 50 = 600 font units (em = 1000)
SCALE = 50.0
ADVANCE_GRID = 12.0
ADVANCE_UNITS = int(ADVANCE_GRID * SCALE)  # 600
BASELINE_Y = 18.0
CAP_TOP = 4.0      # height = 14.0 -> 700 font units
X_TOP = 9.0        # height = 9.0  -> 450 font units (tighter, cleaner lowercase)
DESC_BOT = 22.0    # depth  = 4.0  -> -200 font units
CX = 6.0

# Operator midline (shared across arrows, equality, wave, and barrier ligatures)
YC = 12.2

# Stroke width in grid units (1.6 * 50 = 80 font units)
STROKE_GRID = 1.6
STROKE = STROKE_GRID
STROKE_RADIUS = STROKE_GRID / 2.0
