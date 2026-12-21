"""Lowercase ASCII glyphs (a-z)."""

from ..constants import BASELINE_Y, CAP_TOP, X_TOP, DESC_BOT, CX
from ..geometry import carc


def build():
    g = {}
    B = BASELINE_Y   # 18.0
    C = CAP_TOP      # 4.0
    X = X_TOP        # 9.0
    D = DESC_BOT     # 22.0
    XM = (X + B) / 2.0   # 13.5
    CM = (C + B) / 2.0   # 11.0
    cx = CX          # 6.0

    # =========================================================================
    # LOWERCASE a-z (compact x-height y: 9.0 to 18.0, symmetrical, true circles)
    # Bowl radius r_b = 2.9 centered at CX = 6.0 -> x in [3.1, 8.9]
    # Vertical stadium: top arc center y = 11.9, bottom arc center y = 15.1 (9.0..18.0)
    # =========================================================================
    RB = 2.9
    YT = 9.0 + RB   # 11.9
    YB = 18.0 - RB  # 15.1

    # Single-story 'a': exact same compact stadium-circle bowl as b/d/p/q (y=9..18), zero dangling stem!
    g["a"] = [
        carc(6.0, YT, RB, 180, 360, 20) + carc(6.0, YB, RB, 0, 180, 20) + [(3.1, YT)],
        [(8.9, YT), (8.9, 18.0)],
    ]
    # 'b': vertical ascender + tangent tight circle
    g["b"] = [
        [(3.1, 4.0), (3.1, 18.0)],
        carc(6.0, YT, RB, 180, 360, 20) + carc(6.0, YB, RB, 0, 180, 20) + [(3.1, YT)],
    ]
    # 'c': symmetric open stadium arc
    g["c"] = [
        carc(6.0, YT, RB, 330, 180, 18) + carc(6.0, YB, RB, 180, 30, 18),
    ]
    # 'd': exact horizontal mirror of 'b'
    g["d"] = [
        [(8.9, 4.0), (8.9, 18.0)],
        carc(6.0, YT, RB, 180, 360, 20) + carc(6.0, YB, RB, 0, 180, 20) + [(3.1, YT)],
    ]
    # 'e': single continuous stroke from crossbar around top and bottom
    g["e"] = [
        [(3.1, 13.0), (8.9, 13.0)]
        + carc(6.0, YT, RB, 0, -180, 20)
        + carc(6.0, YB, RB, 180, 38, 18),
    ]
    # 'f': single stem with true circular top hook + symmetric short crossbar
    g["f"] = [
        carc(7.4, 6.2, 2.2, 320, 180, 18) + [(5.2, 18.0)],
        [(3.2, 9.2), (8.2, 9.2)],
    ]
    # 'g': x-height top aligned (y=9.0), snug balanced bowl (y=9.0..16.6), seamless tangent descender to y=22.0
    g["g"] = [
        carc(6.0, 11.9, RB, 180, 360, 22) + carc(6.0, 13.7, RB, 0, 180, 22) + [(3.1, 11.9)],
        [(8.9, 11.9), (8.9, 19.1)] + carc(6.0, 19.1, RB, 0, 145, 24),
    ]
    # 'h': vertical ascender + single continuous true circular arch
    g["h"] = [
        [(3.1, 4.0), (3.1, 18.0)],
        [(3.1, YT)] + carc(6.0, YT, RB, 180, 360, 24) + [(8.9, 18.0)],
    ]
    # 'i': minimal cursive style — round dot + single stem curving into true circular hook!
    g["i"] = [
        [(4.8, 5.2), (4.8, 5.21)],
        [(4.8, 9.4), (4.8, 15.5)] + carc(7.3, 15.5, 2.5, 180, 45, 22),
    ]
    # 'j': exact descender sibling of 'i' — round dot + true circular bottom hook!
    g["j"] = [
        [(7.0, 5.2), (7.0, 5.21)],
        [(7.0, 9.4), (7.0, 19.4)] + carc(4.6, 19.4, 2.4, 0, 150, 20),
    ]
    # 'k': symmetric angled arms meeting cleanly at exact midpoint
    g["k"] = [
        [(3.2, 4.0), (3.2, 18.0)],
        [(8.6, 9.2), (3.2, 14.0)],
        [(5.4, 12.0), (8.8, 18.0)],
    ]
    # 'l': single continuous stroke with true circular bottom hook (zero extra bars!)
    g["l"] = [
        [(4.8, 4.0), (4.8, 15.5)] + carc(7.3, 15.5, 2.5, 180, 45, 22),
    ]
    # 'm': perfectly symmetrical double arch with tight counters (r = 2.1)
    RM = 2.1
    YM = 9.0 + RM  # 11.1
    g["m"] = [
        [(1.8, 18.0), (1.8, 9.2)],
        [(1.8, YM)] + carc(3.9, YM, RM, 180, 360, 18) + [(6.0, 18.0)],
        [(6.0, YM)] + carc(8.1, YM, RM, 180, 360, 18) + [(10.2, 18.0)],
    ]
    # 'n': exact symmetrical single arch
    g["n"] = [
        [(3.1, 18.0), (3.1, 9.2)],
        [(3.1, YT)] + carc(6.0, YT, RB, 180, 360, 24) + [(8.9, 18.0)],
    ]
    # 'o': clean symmetrical stadium-circle (tighter counter)
    g["o"] = [
        carc(6.0, YT, RB, 180, 360, 20) + carc(6.0, YB, RB, 0, 180, 20) + [(3.1, YT)],
    ]
    # 'p': mirror vertical of 'b'
    g["p"] = [
        [(3.1, 9.0), (3.1, 22.0)],
        carc(6.0, YT, RB, 180, 360, 20) + carc(6.0, YB, RB, 0, 180, 20) + [(3.1, YT)],
    ]
    # 'q': exact horizontal mirror of 'p'
    g["q"] = [
        [(8.9, 9.0), (8.9, 22.0)],
        carc(6.0, YT, RB, 180, 360, 20) + carc(6.0, YB, RB, 0, 180, 20) + [(3.1, YT)],
    ]
    # 'r': vertical stem + true circular shoulder arc
    g["r"] = [
        [(3.6, 18.0), (3.6, 9.2)],
        [(3.6, 12.2)] + carc(6.6, 12.2, 3.0, 180, 315, 20),
    ]
    # 's': two exact tangent true circles (radius 2.25) -> 9.0 to 18.0 perfectly!
    g["s"] = [
        carc(6.0, 11.0, 2.0, 330, 90, 26) + carc(6.0, 15.5, 2.5, 270, 510, 28),
    ]
    # 't': single continuous stem with true circular bottom hook + symmetric crossbar
    g["t"] = [
        [(4.8, 5.2), (4.8, 15.5)] + carc(7.3, 15.5, 2.5, 180, 45, 22),
        [(2.8, 9.2), (8.2, 9.2)],
    ]
    # 'u': exact vertical flip of 'n'
    g["u"] = [
        [(3.1, 9.2), (3.1, YB)] + carc(6.0, YB, RB, 180, 0, 24) + [(8.9, 9.2), (8.9, 18.0)],
    ]
    # 'v': symmetrical
    g["v"] = [
        [(2.9, 9.2), (6.0, 18.0), (9.1, 9.2)],
    ]
    # 'w': symmetrical
    g["w"] = [
        [(2.0, 9.2), (3.7, 18.0), (6.0, 11.6), (8.3, 18.0), (10.0, 9.2)],
    ]
    # 'x': symmetrical
    g["x"] = [
        [(3.0, 9.2), (9.0, 18.0)],
        [(9.0, 9.2), (3.0, 18.0)],
    ]
    # 'y': symmetrical bowl-like 'u' + continuous true circular descender hook!
    g["y"] = [
        [(3.1, 9.2), (3.1, 14.5)] + carc(6.0, 14.5, 2.9, 180, 0, 22),
        [(8.9, 9.2), (8.9, 19.1)] + carc(6.0, 19.1, 2.9, 0, 155, 22),
    ]
    # 'z': symmetrical
    g["z"] = [
        [(3.0, 9.2), (9.0, 9.2), (3.0, 18.0), (9.0, 18.0)],
    ]

    return g
