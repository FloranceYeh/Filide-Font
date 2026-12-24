"""OpenType stylistic alternate glyphs (zero, cv01-cv11)."""

import math
from ..constants import BASELINE_Y, CAP_TOP, X_TOP, DESC_BOT, CX
from ..geometry import carc


def build_alternates():
    """Return non-cmap single-cell alternate glyphs keyed by OpenType glyph name."""
    B = BASELINE_Y   # 18.0
    C = CAP_TOP      # 4.0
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

    # cv01: Plain open zero (no slash, no dot)
    alts["uni0030.plain"] = [
        list(zero_oval),
    ]

    # cv02: Double-story 'a' (circular top arch into vertical stem + rounded lower loop)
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

    # cv03: Double-story 'g' (compact upper bowl + ear + neck + rounded lower loop)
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

    # cv04: Minimal '1' without base serif
    alts["uni0031.cv04"] = [
        [(3.8, 6.8), (6.6, C), (6.6, B)],
    ]

    # cv05: Serifed 'i' (centered dot + top flag + straight stem + flat base)
    alts["uni0069.cv05"] = [
        [(cx, 5.2), (cx, 5.21)],
        [(3.8, 9.4), (cx, 9.4), (cx, B)],
        [(3.4, B), (8.6, B)],
    ]

    # cv06: Straight vertical 'l' without bottom hook
    alts["uni006C.cv06"] = [
        [(cx, C), (cx, B)],
    ]

    # cv07: Open-top '4'
    alts["uni0034.cv07"] = [
        [(2.6, C), (2.6, 12.8), (9.8, 12.8)],
        [(7.6, 8.2), (7.6, B)],
    ]

    # cv08: Barred / crossed '7'
    alts["uni0037.cv08"] = [
        [(2.4, C), (9.6, C), (4.6, B)],
        [(3.8, 11.2), (8.6, 11.2)],
    ]

    # cv09: Flat-top '3'
    alts["uni0033.cv09"] = [
        [(2.8, C), (9.2, C), (5.5, 9.9), (6.0, 9.9)]
        + carc(6.0, 13.95, 4.05, 270, 505, 30),
    ]

    # cv10: Centered math asterisk '*' (lowered to midline y=11.0, balanced compact radius)
    r_ast = 3.7
    yc_ast = 11.0
    alts["uni002A.cv10"] = [
        [
            (cx - r_ast * math.cos(math.radians(a)), yc_ast - r_ast * math.sin(math.radians(a))),
            (cx + r_ast * math.cos(math.radians(a)), yc_ast + r_ast * math.sin(math.radians(a))),
        ]
        for a in (90, 30, 150)
    ]

    # cv11: Serifed uppercase 'I' (top/bottom horizontal bars)
    alts["uni0049.cv11"] = [
        [(3.2, C), (8.8, C)],
        [(cx, C), (cx, B)],
        [(3.2, B), (8.8, B)],
    ]

    return alts
