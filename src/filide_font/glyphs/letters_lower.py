"""Lowercase ASCII glyphs (a-z)."""

from ..constants import BASELINE_Y, CAP_TOP, X_TOP, DESC_BOT, CX
from ..geometry import carc


def build():
    g = {}
    B = BASELINE_Y   # 18.0
    C = CAP_TOP      # 4.0
    X = X_TOP        # 9.0 (compact x-height, widened bowls for balanced monospace density)
    D = DESC_BOT     # 22.0
    XM = (X + B) / 2.0   # 13.5
    CM = (C + B) / 2.0   # 11.0
    cx = CX          # 6.0

    # =========================================================================
    # LOWERCASE a-z (x-height y: 9.0 to 18.0, wide balanced bowls, true circles)
    # Bowl radius RB = 3.5 centered at CX = 6.0 -> x in [2.5, 9.5] (ink = 8.6 / 12 = 71.7%)
    # Vertical stadium: top arc center YT = 12.5, bottom arc center YB = 14.5
    # =========================================================================
    RB = 3.5
    XL = cx - RB    # 2.5
    XR = cx + RB    # 9.5
    YT = X + RB     # 12.5
    YB = B - RB     # 14.5

    # Single-story 'a': wide stadium-circle bowl (y=9..18), zero dangling stem
    g["a"] = [
        carc(cx, YT, RB, 180, 360, 22) + carc(cx, YB, RB, 0, 180, 22) + [(XL, YT)],
        [(XR, YT), (XR, B)],
    ]
    # 'b': vertical ascender + tangent wide circle
    g["b"] = [
        [(XL, C), (XL, B)],
        carc(cx, YT, RB, 180, 360, 22) + carc(cx, YB, RB, 0, 180, 22) + [(XL, YT)],
    ]
    # 'c': wide symmetric open stadium arc
    g["c"] = [
        carc(cx, YT, RB, 330, 180, 20) + carc(cx, YB, RB, 180, 30, 20),
    ]
    # 'd': exact horizontal mirror of 'b'
    g["d"] = [
        [(XR, C), (XR, B)],
        carc(cx, YT, RB, 180, 360, 22) + carc(cx, YB, RB, 0, 180, 22) + [(XL, YT)],
    ]
    # 'e': single continuous stroke from crossbar around top and bottom
    g["e"] = [
        [(XL, 13.1), (XR, 13.1)]
        + carc(cx, YT, RB, 0, -180, 22)
        + carc(cx, YB, RB, 180, 38, 20),
    ]
    # 'f': single stem with true circular top hook + wider symmetric crossbar
    g["f"] = [
        carc(7.4, 6.2, 2.2, 320, 180, 18) + [(5.2, B)],
        [(2.6, 9.2), (8.8, 9.2)],
    ]
    # 'g': x-height top aligned (y=9.0), wide balanced bowl, seamless tangent descender to y=22.0
    g["g"] = [
        carc(cx, YT, RB, 180, 360, 22) + carc(cx, 13.2, RB, 0, 180, 22) + [(XL, YT)],
        [(XR, YT), (XR, D - RB)] + carc(cx, D - RB, RB, 0, 145, 24),
    ]
    # 'h': vertical ascender + single continuous wide circular arch
    g["h"] = [
        [(XL, C), (XL, B)],
        [(XL, YT)] + carc(cx, YT, RB, 180, 360, 24) + [(XR, B)],
    ]
    # 'i': minimal cursive style — round dot + single stem curving into circular hook
    g["i"] = [
        [(4.6, 5.2), (4.6, 5.21)],
        [(4.6, 9.4), (4.6, 15.4)] + carc(7.2, 15.4, 2.6, 180, 45, 22),
    ]
    # 'j': exact descender sibling of 'i' — round dot + circular bottom hook
    g["j"] = [
        [(7.2, 5.2), (7.2, 5.21)],
        [(7.2, 9.4), (7.2, 19.4)] + carc(4.6, 19.4, 2.6, 0, 150, 22),
    ]
    # 'k': wider symmetric angled arms meeting cleanly at stem
    g["k"] = [
        [(2.6, C), (2.6, B)],
        [(9.2, 9.2), (2.6, 14.0)],
        [(5.2, 12.1), (9.4, B)],
    ]
    # 'l': single continuous stroke with circular bottom hook
    g["l"] = [
        [(4.6, C), (4.6, 15.4)] + carc(7.2, 15.4, 2.6, 180, 45, 22),
    ]
    # 'm': perfectly symmetrical double arch (already ~83% width)
    RM = 2.1
    YM = 9.0 + RM  # 11.1
    g["m"] = [
        [(1.8, B), (1.8, 9.2)],
        [(1.8, YM)] + carc(3.9, YM, RM, 180, 360, 18) + [(6.0, B)],
        [(6.0, YM)] + carc(8.1, YM, RM, 180, 360, 18) + [(10.2, B)],
    ]
    # 'n': exact symmetrical wide single arch
    g["n"] = [
        [(XL, B), (XL, 9.2)],
        [(XL, YT)] + carc(cx, YT, RB, 180, 360, 24) + [(XR, B)],
    ]
    # 'o': clean symmetrical wide stadium-circle
    g["o"] = [
        carc(cx, YT, RB, 180, 360, 22) + carc(cx, YB, RB, 0, 180, 22) + [(XL, YT)],
    ]
    # 'p': mirror vertical of 'b'
    g["p"] = [
        [(XL, X), (XL, D)],
        carc(cx, YT, RB, 180, 360, 22) + carc(cx, YB, RB, 0, 180, 22) + [(XL, YT)],
    ]
    # 'q': exact horizontal mirror of 'p'
    g["q"] = [
        [(XR, X), (XR, D)],
        carc(cx, YT, RB, 180, 360, 22) + carc(cx, YB, RB, 0, 180, 22) + [(XL, YT)],
    ]
    # 'r': vertical stem + wider circular shoulder arc
    g["r"] = [
        [(2.9, B), (2.9, 9.2)],
        [(2.9, 12.6)] + carc(6.3, 12.6, 3.4, 180, 315, 20),
    ]
    # 's': wider balanced rounded S filling y=9.0..18.0, x~2.7..9.3 (matching wide bowls)
    g["s"] = [
        carc(6.0, 11.25, 2.25, 335, 270, 10)
        + [(5.2, 9.0)]
        + carc(5.2, 11.25, 2.25, 270, 90, 20)
        + [(6.8, 13.5)]
        + carc(6.8, 15.75, 2.25, 270, 450, 20)
        + [(5.2, 18.0)]
        + carc(5.2, 15.75, 2.25, 90, 155, 10),
    ]
    # 't': single continuous stem with circular bottom hook + wider symmetric crossbar
    g["t"] = [
        [(4.6, 5.2), (4.6, 15.4)] + carc(7.2, 15.4, 2.6, 180, 45, 22),
        [(2.6, 9.2), (8.8, 9.2)],
    ]
    # 'u': exact vertical flip of 'n'
    g["u"] = [
        [(XL, 9.2), (XL, YB)] + carc(cx, YB, RB, 180, 0, 24) + [(XR, 9.2), (XR, B)],
    ]
    # 'v': wider symmetrical
    g["v"] = [
        [(2.3, 9.2), (cx, B), (9.7, 9.2)],
    ]
    # 'w': symmetrical (already ~80% width)
    g["w"] = [
        [(2.0, 9.2), (3.7, B), (cx, 11.6), (8.3, B), (10.0, 9.2)],
    ]
    # 'x': wider symmetrical
    g["x"] = [
        [(2.4, 9.2), (9.6, B)],
        [(9.6, 9.2), (2.4, B)],
    ]
    # 'y': wide bowl-like 'u' + continuous circular descender hook
    g["y"] = [
        [(XL, 9.2), (XL, 14.5)] + carc(cx, 14.5, RB, 180, 0, 22),
        [(XR, 9.2), (XR, D - RB)] + carc(cx, D - RB, RB, 0, 155, 22),
    ]
    # 'z': wider symmetrical
    g["z"] = [
        [(2.4, 9.2), (9.6, 9.2), (2.4, B), (9.6, B)],
    ]

    return g
