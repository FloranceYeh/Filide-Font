"""Grid, stroke, version, and font metric constants for Filide Font."""

from pathlib import Path

_VERSION_FILE = Path(__file__).resolve().parents[2] / "VERSION"
VERSION = _VERSION_FILE.read_text(encoding="utf-8").strip() if _VERSION_FILE.exists() else "1.0"
def _parse_version_float(ver: str) -> float:
    parts = [p for p in ver.strip().split(".") if p.isdigit()]
    if len(parts) >= 3:
        major, minor, patch = int(parts[0]), int(parts[1]), int(parts[2])
        return round(major + minor / 10.0 + patch / 1000.0, 3)
    if len(parts) == 2:
        major, minor = int(parts[0]), int(parts[1])
        return round(major + minor / 10.0, 3)
    return float(parts[0]) if parts else 1.0


VERSION_FLOAT = _parse_version_float(VERSION)
FONT_VERSION_STR = f"Version {VERSION_FLOAT:.3f}"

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


def is_upright_in_italic(codepoint: int) -> bool:
    """Keep full-height terminal/grid glyphs upright in Italic so cell joins stay seamless."""
    return (
        0x2500 <= codepoint <= 0x257F      # Box Drawing (128)
        or 0x2580 <= codepoint <= 0x259F   # Block Elements (32)
        or 0xE0B0 <= codepoint <= 0xE0BF   # Powerline & Powerline Extra dividers
        or 0xEE00 <= codepoint <= 0xEE05   # Fira Code progress bar segments
        or 0x3000 <= codepoint <= 0x303F   # CJK punctuation stays upright
        or codepoint == 0x30FB             # Katakana middle dot ・
    )


def is_fullwidth(codepoint: int) -> bool:
    """Return True for double-width (2-cell / 1200 units) fullwidth & CJK punctuation."""
    return (
        0x3000 <= codepoint <= 0x303F
        or codepoint == 0x30FB
        or 0xFF01 <= codepoint <= 0xFF60
        or 0xFFE0 <= codepoint <= 0xFFE6
    )
