"""Numeric ASCII glyphs (0-9)."""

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
    # DIGITS 0-9 (y: 4.0 to 18.0, true circular arcs, seamless joins)
    # =========================================================================
    g["0"] = [
        carc(6.0, 7.6, 3.6, 180, 360, 24) + carc(6.0, 14.4, 3.6, 0, 180, 24) + [(2.4, 7.6)],
        [(4.2, 13.6), (7.8, 8.4)],
    ]
    g["1"] = [
        [(3.6, 6.8), (6.4, 4.0), (6.4, 18.0)],
        [(3.6, 18.0), (9.0, 18.0)],
    ]
    g["2"] = [
        carc(6.0, 7.5, 3.5, 195, 395, 28) + [(2.5, 18.0), (9.5, 18.0)],
    ]
    # '3': exact shared midpoint (6.0, 10.6) from two true circles
    g["3"] = [
        carc(6.0, 7.3, 3.3, 210, 450, 26),
        carc(6.0, 14.3, 3.7, 270, 510, 28),
    ]
    g["4"] = [
        [(7.8, 18.0), (7.8, 4.0), (2.2, 13.6), (9.8, 13.6)],
    ]
    # '5': crisp top bar + drop + flat tangent into true circular lower belly (r=3.9, y=10.2..18.0)
    g["5"] = [
        [(9.2, 4.0), (3.1, 4.0), (3.1, 10.2), (6.0, 10.2)]
        + carc(6.0, 14.1, 3.9, 270, 505, 32),
    ]
    # '6': airy true circle bowl (r=3.4) + exact tangent diagonal stem from top
    g["6"] = [
        [(7.2, 4.0), (2.99, 12.98)],
        carc(6.0, 14.6, 3.4, 208, 568, 36),
    ]
    g["7"] = [
        [(2.4, 4.0), (9.6, 4.0), (4.6, 18.0)],
    ]
    # '8': two exact tangent true circles stacked symmetrically
    g["8"] = [
        carc(6.0, 7.3, 3.3, 0, 360, 32),
        carc(6.0, 14.3, 3.7, 0, 360, 34),
    ]
    # '9': exact 180° rotational twin of '6' (airy r=3.4 circle + exact tangent tail)
    g["9"] = [
        [(4.8, 18.0), (9.01, 9.02)],
        carc(6.0, 7.4, 3.4, 28, 388, 36),
    ]

    return g
