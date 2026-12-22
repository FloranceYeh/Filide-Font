"""OpenType stylistic alternate glyphs (zero, ss01, ss02)."""

from ..constants import BASELINE_Y, X_TOP, DESC_BOT, CX
from ..geometry import carc


def build_alternates():
    """Return non-cmap single-cell alternate glyphs keyed by OpenType glyph name."""
    B = BASELINE_Y   # 18.0
    X = X_TOP        # 9.0
    D = DESC_BOT     # 22.0
    cx = CX          # 6.0

    alts = {}

    # zero: Dotted zero (matching digits.py '0' stadium oval + centered round dot)
    zero_oval = carc(cx, 7.6, 3.6, 180, 360, 24) + carc(cx, 14.4, 3.6, 0, 180, 24) + [(2.4, 7.6)]
    alts["uni0030.zero"] = [
        zero_oval,
        [(cx, 11.0), (cx, 11.0)],
    ]

    # ss01: Plain open zero (no slash, no dot)
    alts["uni0030.plain"] = [
        list(zero_oval),
    ]

    # ss02: Double-story 'a' (circular top arch into vertical stem + rounded lower loop)
    a_arch = carc(cx, X + 3.1, 3.1, 208, 360, 22) + [(cx + 3.1, B)]
    a_bowl = (
        [(cx + 3.1, 13.4), (5.3, 13.4)]
        + carc(5.3, 15.7, 2.3, 270, 90, 20)
        + [(cx + 3.1, 18.0)]
    )
    alts["uni0061.ss02"] = [
        a_arch,
        a_bowl,
    ]

    # ss02: Double-story 'g' (compact upper bowl + ear + neck + rounded lower loop)
    # Kept open enough at Bold 700 (stroke=2.4) so both counters remain clear.
    g_upper = carc(5.8, 11.6, 2.55, 0, 360, 28)
    g_ear = [(7.7, 9.8), (9.6, 9.2)]
    g_neck = [(4.1, 13.5), (3.3, 15.1), (4.6, 16.5)]
    g_lower = (
        [(4.9, 16.5), (7.1, 16.5)]
        + carc(7.1, 19.25, 2.75, 270, 450, 18)
        + [(4.9, D)]
        + carc(4.9, 19.25, 2.75, 90, 270, 18)
    )
    alts["uni0067.ss02"] = [
        g_upper,
        g_ear,
        g_neck,
        g_lower,
    ]

    return alts
