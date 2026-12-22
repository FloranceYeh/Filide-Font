"""Handwriting / cursive-style Italic lowercase glyphs (a-z subset).

Applied when building static Italic weights (LightItalic, Italic, BoldItalic)
on top of the base upright glyphs before applying the 10-degree slant shear.
All coordinates sit in the standard 12x24 Filide logical grid.
"""

from ..constants import BASELINE_Y, CAP_TOP, X_TOP, DESC_BOT, CX
from ..geometry import carc


def _quad(p0, p1, p2, steps=18):
    """Sample a quadratic Bezier curve."""
    pts = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        x = mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0]
        y = mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]
        pts.append((x, y))
    return pts


def _cubic(p0, p1, p2, p3, steps=22):
    """Sample a cubic Bezier curve."""
    pts = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        x = (
            mt**3 * p0[0]
            + 3 * mt**2 * t * p1[0]
            + 3 * mt * t**2 * p2[0]
            + t**3 * p3[0]
        )
        y = (
            mt**3 * p0[1]
            + 3 * mt**2 * t * p1[1]
            + 3 * mt * t**2 * p2[1]
            + t**3 * p3[1]
        )
        pts.append((x, y))
    return pts


def build_italic_cursive():
    """Return dict mapping lowercase characters to cursive-style polylines."""
    g = {}
    B = BASELINE_Y   # 18.0
    C = CAP_TOP      # 4.0
    X = X_TOP        # 9.0
    D = DESC_BOT     # 22.0
    cx = CX          # 6.0

    # 'a': cursive oval bowl + flowing right downstroke with baseline exit flick
    g["a"] = [
        carc(5.6, 12.6, 3.2, 180, 360, 20)
        + carc(5.6, 14.8, 3.2, 0, 180, 20)
        + [(2.4, 12.6)],
        [(8.8, 10.6), (8.8, 15.6)] + _quad((8.8, 15.6), (8.8, B), (10.3, 17.1), 10),
    ]

    # 'b': entry-curved ascender sweeping into open rounded bowl
    g["b"] = [
        _quad((2.3, 4.9), (3.4, 4.0), (3.2, 6.2), 10) + [(3.0, B)],
        carc(6.0, 12.6, 3.1, 180, 360, 20)
        + carc(6.0, 14.9, 3.1, 0, 180, 20)
        + [(2.9, 12.6)],
    ]

    # 'c': soft swept-in calligraphic curve
    g["c"] = [
        carc(6.2, 12.5, 3.3, 330, 180, 20)
        + carc(6.2, 14.7, 3.3, 180, 35, 20),
    ]

    # 'd': rounded bowl + flowing ascender with baseline exit flick
    g["d"] = [
        carc(5.6, 12.6, 3.2, 180, 360, 20)
        + carc(5.6, 14.8, 3.2, 0, 180, 20)
        + [(2.4, 12.6)],
        [(8.8, C + 0.3), (8.8, 15.6)] + _quad((8.8, 15.6), (8.8, B), (10.3, 17.1), 10),
    ]

    # 'e': continuous soft calligraphic loop
    g["e"] = [
        [(2.7, 13.1), (9.3, 13.1)]
        + _cubic((9.3, 13.1), (9.3, 8.8), (2.7, 8.8), (2.7, 13.6), 20)
        + _cubic((2.7, 13.6), (2.7, 18.2), (7.6, 18.6), (9.7, 16.4), 18),
    ]

    # 'f': classic italic descender 'f' with top & bottom swept hooks + soft crossbar
    g["f"] = [
        carc(7.5, 6.2, 2.2, 330, 180, 16)
        + [(5.3, 19.6)]
        + carc(3.1, 19.6, 2.2, 0, 155, 16),
        [(2.6, 9.2), (8.8, 9.2)],
    ]

    # 'g': rounded upper bowl flowing into graceful curved descender tail
    g["g"] = [
        carc(5.8, 12.4, 3.1, 180, 360, 20)
        + carc(5.8, 13.4, 3.1, 0, 180, 20)
        + [(2.7, 12.4)],
        [(8.9, 10.2), (8.9, 18.6)] + _cubic((8.9, 18.6), (8.9, D + 0.1), (4.2, D + 0.1), (2.6, 19.7), 20),
    ]

    # 'h': gentle entry flick + ascender + rounded arch + exit tail
    g["h"] = [
        _quad((2.0, 4.9), (3.1, 4.0), (2.9, 6.2), 10) + [(2.8, B)],
        [(2.8, 13.0)]
        + carc(5.9, 12.4, 3.1, 190, 360, 22)
        + [(9.0, 15.6)]
        + _quad((9.0, 15.6), (9.0, B), (10.5, 17.0), 10),
    ]

    # 'i': centered dot + entry flag + smooth baseline exit flick
    g["i"] = [
        [(6.0, 5.1), (6.0, 5.11)],
        [(3.7, 10.1), (5.5, 9.4), (5.5, 15.5)]
        + _quad((5.5, 15.5), (5.5, B), (8.6, 16.9), 14),
    ]

    # 'j': centered dot + graceful swept descender tail
    g["j"] = [
        [(7.1, 5.1), (7.1, 5.11)],
        [(4.9, 10.1), (6.9, 9.4), (6.9, 19.0)]
        + carc(4.4, 19.0, 2.5, 0, 155, 18),
    ]

    # 'k': sweeping ascender + rounded upper loop/bow + kick tail
    g["k"] = [
        _quad((2.0, 4.9), (3.0, 4.0), (2.8, 6.2), 10) + [(2.8, B)],
        _cubic((2.8, 13.2), (6.8, 8.0), (9.9, 9.3), (8.0, 12.4), 18)
        + [(4.2, 13.4)],
        [(4.8, 13.2), (8.1, 16.5)]
        + _quad((8.1, 16.5), (9.0, 17.9), (10.3, 17.0), 10),
    ]

    # 'l': tall graceful flowing stem with subtle entry loop & baseline exit hook
    g["l"] = [
        _cubic((4.5, 10.0), (8.3, 6.5), (8.2, 3.9), (6.2, 3.9), 16)
        + _cubic((6.2, 3.9), (4.3, 3.9), (4.2, 8.0), (4.3, 15.2), 16)
        + _quad((4.5, 15.2), (4.5, B), (8.5, 16.9), 14),
    ]

    # 'm': entry flick + two smooth arches + baseline-aligned exit tail (exact y=B)
    RM = 1.95
    g["m"] = [
        [(1.2, 10.0), (2.1, 9.3), (2.1, B)],
        [(2.1, 12.2)] + carc(4.05, 11.4, RM, 190, 360, 16) + [(6.0, B)],
        [(6.0, 12.2)] + carc(7.95, 11.4, RM, 190, 360, 16) + [(9.9, 16.0)]
        + _quad((9.9, 16.0), (9.9, B), (10.9, B), 10),
    ]

    # 'n': entry flick + wide smooth arch + baseline-aligned exit tail (exact y=B)
    g["n"] = [
        [(1.7, 10.0), (2.7, 9.3), (2.7, B)],
        [(2.7, 12.5)] + carc(5.85, 12.3, 3.15, 190, 360, 20) + [(9.0, 16.0)]
        + _quad((9.0, 16.0), (9.0, B), (10.3, B), 10),
    ]

    # 'r': classic cursive r (entry flick + sweeping shoulder + slight dip)
    g["r"] = [
        [(2.2, 10.0), (3.1, 9.3), (3.1, B)],
        _cubic((3.1, 12.6), (4.2, 8.7), (8.0, 8.7), (9.3, 10.6), 18),
    ]

    # 's': flowing rounded cursive s
    g["s"] = [
        carc(6.1, 11.2, 2.2, 335, 270, 10)
        + [(5.4, 9.0)]
        + carc(5.4, 11.25, 2.25, 270, 90, 18)
        + [(6.6, 13.5)]
        + carc(6.6, 15.75, 2.25, 270, 450, 18)
        + [(5.2, 18.0)]
        + carc(5.2, 15.8, 2.2, 90, 155, 10),
    ]

    # 't': flowing stem with soft baseline exit curve + gentle crossbar
    g["t"] = [
        [(5.0, 5.1), (5.0, 15.4)]
        + _quad((5.0, 15.4), (5.0, B), (8.7, 16.9), 14),
        [(2.7, 9.2), (8.8, 9.2)],
    ]

    # 'u': entry flick + rounded valley + exit tail
    g["u"] = [
        [(1.7, 10.0), (2.7, 9.3), (2.7, 14.5)]
        + carc(5.85, 14.5, 3.15, 180, 0, 20)
        + [(9.0, 9.3), (9.0, 15.6)]
        + _quad((9.0, 15.6), (9.0, B), (10.5, 17.0), 10),
    ]

    # 'v': entry flick + rounded cursive v with soft exit curl
    g["v"] = [
        _quad((1.2, 10.4), (1.8, 9.2), (2.4, 9.4), 8)
        + _cubic((2.4, 9.4), (2.7, 14.8), (4.6, B + 0.1), (6.0, B), 16)
        + _cubic((6.0, B), (7.6, B - 0.3), (9.4, 14.0), (9.6, 9.3), 16),
    ]

    # 'w': entry flick + flowing rounded cursive w
    g["w"] = [
        _quad((0.9, 10.4), (1.4, 9.2), (1.9, 9.4), 8)
        + _cubic((1.9, 9.4), (2.2, 15.6), (3.1, B), (4.1, B), 12)
        + _cubic((4.1, B), (5.0, B), (5.8, 14.8), (6.0, 11.4), 12)
        + _cubic((6.0, 11.4), (6.2, 14.8), (7.0, B), (7.9, B), 12)
        + _cubic((7.9, B), (8.9, B), (10.0, 15.6), (10.3, 9.3), 12),
    ]

    # 'x': cursive x with top-left entry hook and bottom-right baseline hook
    g["x"] = [
        _quad((1.5, 10.3), (2.2, 9.0), (3.1, 9.4), 8)
        + _cubic((3.1, 9.4), (5.2, 11.6), (6.8, 14.8), (8.7, 17.5), 14)
        + _quad((8.7, 17.5), (9.3, B), (10.5, B), 8),
        _quad((10.0, 9.6), (9.2, 9.0), (8.4, 9.8), 8)
        + [(3.6, 17.2)]
        + _quad((3.6, 17.2), (2.8, B), (1.7, B), 8),
    ]

    # 'y': rounded valley flowing into sweeping cursive descender tail
    g["y"] = [
        [(1.7, 10.0), (2.7, 9.3), (2.7, 14.3)]
        + carc(5.8, 14.3, 3.1, 180, 0, 20),
        [(8.9, 9.3), (8.9, 18.6)]
        + _cubic((8.9, 18.6), (8.9, D + 0.1), (4.2, D + 0.1), (2.6, 19.7), 20),
    ]

    return g
