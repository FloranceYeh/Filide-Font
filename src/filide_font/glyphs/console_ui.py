"""Fira Code-inspired Console UI glyphs: Powerline, Technical, Squares, Enclosed,
Supplemental Arrows, Partial Boxes (Block Elements), Progress Bars, Heavy Box Drawing,
and Bagua Trigrams.
"""

import math
from ..constants import CX, YC
from ..geometry import carc


def _fill_rect(x0, y0, x1, y1):
    return ("FILL", [(x0, y0), (x1, y0), (x1, y1), (x0, y1)])


def _fill_poly(pts):
    return ("FILL", list(pts))


def _rect_pl(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]


def _rrect_pl(x0, y0, x1, y1, r=1.4, steps=6):
    return (
        carc(x1 - r, y0 + r, r, -90, 0, steps)
        + carc(x1 - r, y1 - r, r, 0, 90, steps)
        + carc(x0 + r, y1 - r, r, 90, 180, steps)
        + carc(x0 + r, y0 + r, r, 180, 270, steps)
        + [(x1 - r, y0)]
    )


def build():
    """Return dict mapping Console UI Unicode chars -> list of polylines / ('FILL', pts)."""
    g = {}
    cx = CX  # 6.0
    ym = YC  # 12.2

    # =========================================================================
    # 1. POWERLINE (U+E0A0..U+E0A2, U+E0B0..U+E0B3)
    # =========================================================================
    # U+E0A0  Git branch (smooth S-curve merging into left stem, nodes flush)
    _bl, _br, _nr = 3.2, 8.8, 1.55
    _bt, _bb, _bm = 6.2, 18.2, 8.6
    _p0, _p1, _p2, _p3 = (_bl, _bb - _nr), (_bl, 11.8), (_br, 14.2), (_br, _bm + _nr)
    _scurve = [
        (
            (1 - t) ** 3 * _p0[0] + 3 * (1 - t) ** 2 * t * _p1[0] + 3 * (1 - t) * t ** 2 * _p2[0] + t ** 3 * _p3[0],
            (1 - t) ** 3 * _p0[1] + 3 * (1 - t) ** 2 * t * _p1[1] + 3 * (1 - t) * t ** 2 * _p2[1] + t ** 3 * _p3[1],
        )
        for t in [i / 20 for i in range(21)]
    ]
    g["\ue0a0"] = [
        [(_bl, _bt + _nr), (_bl, _bb - _nr)],
        carc(_bl, _bt, _nr, 0, 360, 20),
        carc(_br, _bm, _nr, 0, 360, 20),
        carc(_bl, _bb, _nr, 0, 360, 20),
        _scurve,
    ]
    # U+E0A1  Line number "LN"
    g["\ue0a1"] = [
        [(1.8, 7.4), (1.8, 17.0), (5.0, 17.0)],
        [(7.0, 17.0), (7.0, 7.4), (10.2, 17.0), (10.2, 7.4)],
    ]
    # U+E0A2  Padlock
    g["\ue0a2"] = [
        _rrect_pl(2.2, 11.2, 9.8, 18.4, r=1.0, steps=4),
        [(3.8, 11.2), (3.8, 8.2)] + carc(6.0, 8.2, 2.2, 180, 360, 12) + [(8.2, 11.2)],
        [(6.0, 14.2), (6.0, 15.6)],
    ]
    # U+E0B0  Solid right triangle (exact cell height 0..24)
    g["\ue0b0"] = [_fill_poly([(0.0, 0.0), (12.0, 12.0), (0.0, 24.0)])]
    # U+E0B1  Thin right chevron
    g["\ue0b1"] = [[(1.2, 0.6), (10.8, 12.0), (1.2, 23.4)]]
    # U+E0B2  Solid left triangle (exact cell height 0..24)
    g["\ue0b2"] = [_fill_poly([(12.0, 0.0), (0.0, 12.0), (12.0, 24.0)])]
    # U+E0B3  Thin left chevron
    g["\ue0b3"] = [[(10.8, 0.6), (1.2, 12.0), (10.8, 23.4)]]

    # =========================================================================
    # 2. TECHNICAL SYMBOLS
    # =========================================================================
    # ⌀ U+2300 Diameter
    g["\u2300"] = [carc(cx, ym, 3.6, 0, 360, 24), [(2.8, 17.2), (9.2, 7.2)]]
    # ⌃ U+2303 Ctrl / Up arrowhead
    g["\u2303"] = [[(2.2, 10.6), (6.0, 6.2), (9.8, 10.6)]]
    # ⌄ U+2304 Down arrowhead
    g["\u2304"] = [[(2.2, 13.8), (6.0, 18.2), (9.8, 13.8)]]
    # ⌤ U+2324 Up arrowhead between two horizontal bars (¯∧¯)
    g["\u2324"] = [
        [(1.4, 8.4), (3.8, 8.4)],
        [(8.2, 8.4), (10.6, 8.4)],
        [(2.8, 16.4), (6.0, 9.6), (9.2, 16.4)],
    ]
    # ⌅ U+2305 Projective
    g["\u2305"] = [[(2.4, 9.2), (9.6, 9.2)], [(2.4, 16.0), (6.0, 11.6), (9.6, 16.0)]]
    # ⌆ U+2306 Perspective
    g["\u2306"] = [
        [(2.4, 7.8), (9.6, 7.8)],
        [(2.4, 10.8), (9.6, 10.8)],
        [(2.4, 17.2), (6.0, 13.0), (9.6, 17.2)],
    ]
    # ⌘ U+2318 Command (continuous iOS-style looped square)
    _cs, _cr = 1.6, 1.5
    _cx0, _cx1 = cx - _cs, cx + _cs
    _cy0, _cy1 = ym - _cs, ym + _cs
    g["\u2318"] = [
        carc(_cx1 + _cr, _cy0 - _cr, _cr, 90, -180, 18)
        + carc(_cx1 + _cr, _cy1 + _cr, _cr, 180, -90, 18)
        + carc(_cx0 - _cr, _cy1 + _cr, _cr, 270, 0, 18)
        + carc(_cx0 - _cr, _cy0 - _cr, _cr, 0, -270, 18)
        + [(_cx1 + _cr, _cy0)]
    ]
    # ⌥ U+2325 Option
    g["\u2325"] = [
        [(1.6, 8.2), (4.4, 8.2), (7.6, 16.2), (10.4, 16.2)],
        [(6.8, 8.2), (10.4, 8.2)],
    ]
    # ⎋ U+238B Escape (broken circle with NW arrow)
    # Gap centered symmetrically on NW (225°): arc 265° -> 545° (185°)
    _etx, _ety = cx - 4.3, ym - 4.3
    g["\u238b"] = [
        carc(cx, ym, 3.7, 272, 538, 28),
        [(cx, ym), (_etx, _ety)],
        [(_etx, _ety + 1.9), (_etx, _ety), (_etx + 1.9, _ety)],
    ]
    # ⏏ U+23CF Eject
    g["\u23cf"] = [
        [(2.2, 13.0), (6.0, 7.4), (9.8, 13.0), (2.2, 13.0)],
        [(2.2, 16.8), (9.8, 16.8)],
    ]
    # ⎈ U+2388 Helm
    g["\u2388"] = [
        carc(cx, ym, 3.2, 0, 360, 20),
        [(6.0, 6.4), (6.0, 18.0)],
        [(1.0, ym - 2.9), (11.0, ym + 2.9)],
        [(1.0, ym + 2.9), (11.0, ym - 2.9)],
    ]
    # ⌧ U+2327 X in a rectangle box
    g["\u2327"] = [
        _rrect_pl(1.6, 7.6, 10.4, 16.8, r=1.0, steps=4),
        [(3.8, 9.8), (8.2, 14.6)],
        [(8.2, 9.8), (3.8, 14.6)],
    ]
    # ⌫ U+232B Erase to the left (Backspace)
    g["\u232b"] = [
        [(10.6, 8.0), (4.4, 8.0), (1.4, ym), (4.4, 16.4), (10.6, 16.4), (10.6, 8.0)],
        [(5.2, 10.2), (8.8, 14.2)],
        [(8.8, 10.2), (5.2, 14.2)],
    ]
    # ⌦ U+2326 Erase to the right (Delete)
    g["\u2326"] = [
        [(1.4, 8.0), (7.6, 8.0), (10.6, ym), (7.6, 16.4), (1.4, 16.4), (1.4, 8.0)],
        [(3.2, 10.2), (6.8, 14.2)],
        [(6.8, 10.2), (3.2, 14.2)],
    ]
    # ⌨ U+2328 Keyboard
    g["\u2328"] = [
        _rrect_pl(1.2, 8.2, 10.8, 16.2, r=0.9, steps=4),
        [(3.0, 10.8), (3.0, 10.81)], [(5.0, 10.8), (5.0, 10.81)],
        [(7.0, 10.8), (7.0, 10.81)], [(9.0, 10.8), (9.0, 10.81)],
        [(3.2, 13.8), (8.8, 13.8)],
    ]
    # ⏎ U+23CE Return symbol
    g["\u23ce"] = [
        [(9.8, 7.6), (9.8, 14.4), (2.2, 14.4)],
        [(5.0, 11.4), (2.2, 14.4), (5.0, 17.4)],
    ]
    # ⇧ U+21E7 Shift (upwards white arrow)
    g["\u21e7"] = [
        [(6.0, 5.2), (10.4, 11.0), (7.8, 11.0), (7.8, 18.0), (4.2, 18.0), (4.2, 11.0), (1.6, 11.0), (6.0, 5.2)],
    ]
    #  U+FFFD Replacement character (diamond with ?)
    g["\ufffd"] = [
        [(6.0, 5.2), (11.2, ym), (6.0, 19.2), (0.8, ym), (6.0, 5.2)],
        carc(6.0, 10.2, 1.35, 190, 25, 12) + [(6.0, 12.5)],
        [(6.0, 15.1), (6.0, 15.11)],
    ]

    # =========================================================================
    # 3. SQUARES (geometric, patterned, ballot, halves, quadrants)
    # =========================================================================
    sq_l, sq_r, sq_t, sq_b = 1.2, 10.8, 7.4, 17.0
    # □ U+25A1 White square
    g["\u25a1"] = [_rect_pl(sq_l, sq_t, sq_r, sq_b)]
    # ■ U+25A0 Black square (filled)
    g["\u25a0"] = [_fill_rect(sq_l, sq_t, sq_r, sq_b)]
    # ▢ U+25A2 White square with rounded corners
    g["\u25a2"] = [_rrect_pl(sq_l, sq_t, sq_r, sq_b, r=1.8, steps=8)]
    # ▣ U+25A3 White square containing small black square
    g["\u25a3"] = [_rect_pl(sq_l, sq_t, sq_r, sq_b), _fill_rect(4.2, 10.4, 7.8, 14.0)]
    # ▤ U+25A4 Horizontal fill
    g["\u25a4"] = [
        _rect_pl(sq_l, sq_t, sq_r, sq_b),
        [(sq_l, 10.7), (sq_r, 10.7)],
        [(sq_l, 13.7), (sq_r, 13.7)],
    ]
    # ▥ U+25A5 Vertical fill
    g["\u25a5"] = [
        _rect_pl(sq_l, sq_t, sq_r, sq_b),
        [(4.5, sq_t), (4.5, sq_b)],
        [(7.5, sq_t), (7.5, sq_b)],
    ]
    # ▦ U+25A6 Orthogonal crosshatch fill
    g["\u25a6"] = [
        _rect_pl(sq_l, sq_t, sq_r, sq_b),
        [(sq_l, 10.7), (sq_r, 10.7)],
        [(sq_l, 13.7), (sq_r, 13.7)],
        [(4.5, sq_t), (4.5, sq_b)],
        [(7.5, sq_t), (7.5, sq_b)],
    ]
    # ▧ U+25A7 Upper left to lower right fill
    g["\u25a7"] = [
        _rect_pl(sq_l, sq_t, sq_r, sq_b),
        [(sq_l, sq_t), (sq_r, sq_b)],
        [(sq_l + 3.6, sq_t), (sq_r, sq_b - 3.6)],
        [(sq_l, sq_t + 3.6), (sq_r - 3.6, sq_b)],
    ]
    # ▨ U+25A8 Upper right to lower left fill
    g["\u25a8"] = [
        _rect_pl(sq_l, sq_t, sq_r, sq_b),
        [(sq_r, sq_t), (sq_l, sq_b)],
        [(sq_r - 3.6, sq_t), (sq_l, sq_b - 3.6)],
        [(sq_r, sq_t + 3.6), (sq_l + 3.6, sq_b)],
    ]
    # ▩ U+25A9 Diagonal crosshatch fill
    g["\u25a9"] = [
        _rect_pl(sq_l, sq_t, sq_r, sq_b),
        [(sq_l, sq_t), (sq_r, sq_b)],
        [(sq_r, sq_t), (sq_l, sq_b)],
    ]
    # ☐ U+2610 Ballot box
    g["\u2610"] = [_rect_pl(sq_l, sq_t, sq_r, sq_b)]
    # ☑ U+2611 Ballot box with check
    g["\u2611"] = [
        _rect_pl(sq_l, sq_t, sq_r, sq_b),
        [(3.2, 12.2), (5.2, 14.4), (9.0, 9.8)],
    ]
    # ☒ U+2612 Ballot box with X
    g["\u2612"] = [
        _rect_pl(sq_l, sq_t, sq_r, sq_b),
        [(3.4, 9.6), (8.6, 14.8)],
        [(8.6, 9.6), (3.4, 14.8)],
    ]
    # ◧ U+25E7 Square with left half black
    g["\u25e7"] = [_rect_pl(sq_l, sq_t, sq_r, sq_b), _fill_rect(sq_l, sq_t, cx, sq_b)]
    # ◨ U+25E8 Square with right half black
    g["\u25e8"] = [_rect_pl(sq_l, sq_t, sq_r, sq_b), _fill_rect(cx, sq_t, sq_r, sq_b)]
    # ◩ U+25E9 Square with upper left diagonal half black
    g["\u25e9"] = [_rect_pl(sq_l, sq_t, sq_r, sq_b), _fill_poly([(sq_l, sq_t), (sq_r, sq_t), (sq_l, sq_b)])]
    # ◪ U+25EA Square with lower right diagonal half black
    g["\u25ea"] = [_rect_pl(sq_l, sq_t, sq_r, sq_b), _fill_poly([(sq_r, sq_t), (sq_r, sq_b), (sq_l, sq_b)])]
    # ◫ U+25EB White square with vertical bisecting line
    g["\u25eb"] = [_rect_pl(sq_l, sq_t, sq_r, sq_b), [(cx, sq_t), (cx, sq_b)]]
    # ◰ U+25F0 White square with upper left quadrant
    g["\u25f0"] = [_rect_pl(sq_l, sq_t, sq_r, sq_b), [(cx, sq_t), (cx, ym)], [(sq_l, ym), (cx, ym)]]
    # ◱ U+25F1 White square with lower left quadrant
    g["\u25f1"] = [_rect_pl(sq_l, sq_t, sq_r, sq_b), [(cx, ym), (cx, sq_b)], [(sq_l, ym), (cx, ym)]]
    # ◲ U+25F2 White square with lower right quadrant
    g["\u25f2"] = [_rect_pl(sq_l, sq_t, sq_r, sq_b), [(cx, ym), (cx, sq_b)], [(cx, ym), (sq_r, ym)]]
    # ◳ U+25F3 White square with upper right quadrant
    g["\u25f3"] = [_rect_pl(sq_l, sq_t, sq_r, sq_b), [(cx, sq_t), (cx, ym)], [(cx, ym), (sq_r, ym)]]

    # =========================================================================
    # 4. ENCLOSED SYMBOLS (Circled glyphs)
    # =========================================================================
    # ⊜ U+229C Circled equals
    g["\u229c"] = [
        carc(cx, ym, 4.4, 0, 360, 24),
        [(3.8, ym - 1.3), (8.2, ym - 1.3)],
        [(3.8, ym + 1.3), (8.2, ym + 1.3)],
    ]
    # ⓪ U+24EA Circled digit zero
    g["\u24ea"] = [
        carc(cx, ym, 4.4, 0, 360, 24),
        carc(cx, ym - 0.8, 1.6, 180, 360, 12) + carc(cx, ym + 0.8, 1.6, 0, 180, 12) + [(cx - 1.6, ym - 0.8)],
    ]
    # ⓘ U+24D8 Circled lowercase i
    g["\u24d8"] = [
        carc(cx, ym, 4.4, 0, 360, 24),
        [(cx, ym - 2.3), (cx, ym - 2.29)],
        [(cx, ym - 0.3), (cx, ym + 2.5)],
    ]
    # Ⓜ U+24C2 Circled capital M
    g["\u24c2"] = [
        carc(cx, ym, 4.4, 0, 360, 24),
        [(3.8, ym + 2.4), (3.8, ym - 2.2), (6.0, ym + 0.8), (8.2, ym - 2.2), (8.2, ym + 2.4)],
    ]
    # ⊙ U+2299 Circled dot operator
    g["\u2299"] = [carc(cx, ym, 4.4, 0, 360, 24), [(cx, ym), (cx, ym + 0.01)]]
    # ⊖ U+2296 Circled minus
    g["\u2296"] = [carc(cx, ym, 4.4, 0, 360, 24), [(3.4, ym), (8.6, ym)]]
    # ⊘ U+2298 Circled division slash
    g["\u2298"] = [carc(cx, ym, 4.4, 0, 360, 24), [(8.9, ym - 2.9), (3.1, ym + 2.9)]]

    # =========================================================================
    # 5. SUPPLEMENTAL ARROWS
    # =========================================================================
    # ↺ U+21BA Anticlockwise & ↻ U+21BB Clockwise open circle arrows (Unicode standard)
    _a_ccw = carc(cx, ym, 3.8, 130, -145, 24)
    _ex, _ey = _a_ccw[-1]
    _px, _py = _a_ccw[-2]
    _ang = math.atan2(_ey - _py, _ex - _px)
    _hl = 2.4
    g["\u21ba"] = [
        _a_ccw,
        [
            (_ex - _hl * math.cos(_ang - 0.85), _ey - _hl * math.sin(_ang - 0.85)),
            (_ex, _ey),
            (_ex - _hl * math.cos(_ang + 0.85), _ey - _hl * math.sin(_ang + 0.85)),
        ],
    ]
    g["\u21bb"] = [[(12.0 - x, y) for (x, y) in pl] for pl in g["\u21ba"]]
    # ⇠ U+21E0 Leftwards dashed arrow
    g["\u21e0"] = [
        [(10.2, ym), (8.6, ym)],
        [(6.8, ym), (5.2, ym)],
        [(3.4, ym), (1.8, ym)],
        [(4.8, 9.0), (1.8, ym), (4.8, 15.4)],
    ]
    # ⇡ U+21E1 Upwards dashed arrow
    g["\u21e1"] = [
        [(cx, 17.8), (cx, 16.0)],
        [(cx, 13.8), (cx, 12.0)],
        [(cx, 9.8), (cx, 5.2)],
        [(2.8, 8.6), (cx, 5.2), (9.2, 8.6)],
    ]
    # ⇢ U+21E2 Rightwards dashed arrow
    g["\u21e2"] = [
        [(1.8, ym), (3.4, ym)],
        [(5.2, ym), (6.8, ym)],
        [(8.6, ym), (10.2, ym)],
        [(7.2, 9.0), (10.2, ym), (7.2, 15.4)],
    ]
    # ⇣ U+21E3 Downwards dashed arrow
    g["\u21e3"] = [
        [(cx, 5.2), (cx, 7.0)],
        [(cx, 9.2), (cx, 11.0)],
        [(cx, 13.2), (cx, 17.8)],
        [(2.8, 14.4), (cx, 17.8), (9.2, 14.4)],
    ]
    # ⇤ U+21E4 Leftwards arrow to bar
    g["\u21e4"] = [
        [(1.8, 8.4), (1.8, 16.0)],
        [(10.2, ym), (3.8, ym)],
        [(6.8, 9.0), (3.8, ym), (6.8, 15.4)],
    ]
    # ⇥ U+21E5 Rightwards arrow to bar
    g["\u21e5"] = [
        [(10.2, 8.4), (10.2, 16.0)],
        [(1.8, ym), (8.2, ym)],
        [(5.2, 9.0), (8.2, ym), (5.2, 15.4)],
    ]
    # ↰ U+21B0 Upwards arrow with tip leftwards
    g["\u21b0"] = [
        [(8.0, 17.8), (8.0, 7.6), (2.8, 7.6)],
        [(5.4, 5.0), (2.8, 7.6), (5.4, 10.2)],
    ]
    # ↱ U+21B1 Upwards arrow with tip rightwards
    g["\u21b1"] = [
        [(4.0, 17.8), (4.0, 7.6), (9.2, 7.6)],
        [(6.6, 5.0), (9.2, 7.6), (6.6, 10.2)],
    ]
    # ↲ U+21B2 Downwards arrow with tip leftwards
    g["\u21b2"] = [
        [(8.0, 5.6), (8.0, 15.8), (2.8, 15.8)],
        [(5.4, 13.2), (2.8, 15.8), (5.4, 18.4)],
    ]
    # ↳ U+21B3 Downwards arrow with tip rightwards
    g["\u21b3"] = [
        [(4.0, 5.6), (4.0, 15.8), (9.2, 15.8)],
        [(6.6, 13.2), (9.2, 15.8), (6.6, 18.4)],
    ]
    # ↵ U+21B5 Downwards arrow with corner leftwards
    g["\u21b5"] = [
        [(9.2, 6.4), (9.2, 14.8), (2.4, 14.8)],
        [(5.2, 12.0), (2.4, 14.8), (5.2, 17.6)],
    ]
    # ↩ U+21A9 Leftwards arrow with hook (hook top, arrow bottom-left)
    g["\u21a9"] = [
        [(2.6, 15.0), (7.2, 15.0)] + carc(7.2, 12.2, 2.8, 90, -90, 14) + [(4.6, 9.4)],
        [(5.2, 12.4), (2.6, 15.0), (5.2, 17.6)],
    ]
    # ↪ U+21AA Rightwards arrow with hook (hook top, arrow bottom-right)
    g["\u21aa"] = [
        [(9.4, 15.0), (4.8, 15.0)] + carc(4.8, 12.2, 2.8, 90, 270, 14) + [(7.4, 9.4)],
        [(6.8, 12.4), (9.4, 15.0), (6.8, 17.6)],
    ]
    # ⇞ U+21DE Upwards arrow with double stroke (Page Up)
    g["\u21de"] = [
        [(cx, 18.0), (cx, 5.0)],
        [(2.6, 8.4), (cx, 5.0), (9.4, 8.4)],
        [(3.2, 12.2), (8.8, 12.2)],
        [(3.2, 15.2), (8.8, 15.2)],
    ]
    # ⇟ U+21DF Downwards arrow with double stroke (Page Down)
    g["\u21df"] = [
        [(cx, 5.0), (cx, 18.0)],
        [(2.6, 14.6), (cx, 18.0), (9.4, 14.6)],
        [(3.2, 8.2), (8.8, 8.2)],
        [(3.2, 11.2), (8.8, 11.2)],
    ]
    # ⇕ U+21D5 Up down double arrow
    g["\u21d5"] = [
        [(4.4, 8.4), (4.4, 16.0)],
        [(7.6, 8.4), (7.6, 16.0)],
        [(2.4, 8.8), (cx, 4.8), (9.6, 8.8)],
        [(2.4, 15.6), (cx, 19.6), (9.6, 15.6)],
    ]
    # ⇳ U+21F3 Up down white arrow
    g["\u21f3"] = [
        [(cx, 4.6), (9.8, 9.0), (7.6, 9.0), (7.6, 15.4), (9.8, 15.4), (cx, 19.8), (2.2, 15.4), (4.4, 15.4), (4.4, 9.0), (2.2, 9.0), (cx, 4.6)],
    ]
    # ⇝ U+21DD Rightwards squiggle arrow
    g["\u21dd"] = [
        [(1.2 + i * 0.42, ym - 1.5 * math.sin(i * math.pi / 4.0)) for i in range(17)] + [(10.4, ym)],
        [(7.8, 9.2), (10.4, ym), (7.8, 15.2)],
    ]
    # ⇄ U+21C4 Rightwards arrow over leftwards arrow
    g["\u21c4"] = [
        [(2.0, 9.4), (10.0, 9.4)],
        [(7.4, 7.0), (10.0, 9.4), (7.4, 11.8)],
        [(10.0, 15.0), (2.0, 15.0)],
        [(4.6, 12.6), (2.0, 15.0), (4.6, 17.4)],
    ]
    # ⇆ U+21C6 Leftwards arrow over rightwards arrow
    g["\u21c6"] = [
        [(10.0, 9.4), (2.0, 9.4)],
        [(4.6, 7.0), (2.0, 9.4), (4.6, 11.8)],
        [(2.0, 15.0), (10.0, 15.0)],
        [(7.4, 12.6), (10.0, 15.0), (7.4, 17.4)],
    ]
    # ❮ U+276E Heavy left-pointing angle quotation mark
    g["\u276e"] = [_fill_poly([(8.4, 6.2), (9.8, 7.4), (5.0, ym), (9.8, 17.0), (8.4, 18.2), (2.2, ym)])]
    # ❯ U+276F Heavy right-pointing angle quotation mark
    g["\u276f"] = [_fill_poly([(3.6, 6.2), (2.2, 7.4), (7.0, ym), (2.2, 17.0), (3.6, 18.2), (9.8, ym)])]

    # =========================================================================
    # 6. PARTIAL BOXES / BLOCK ELEMENTS (U+2580..U+259F, exact 0..12 x 0..24)
    # =========================================================================
    g["\u2580"] = [_fill_rect(0.0, 0.0, 12.0, 12.0)]   # ▀ Upper half block
    for i in range(1, 9):
        # ▁ (U+2581) .. █ (U+2588): lower i/8 block
        top_y = 24.0 * (1.0 - i / 8.0)
        g[chr(0x2580 + i)] = [_fill_rect(0.0, top_y, 12.0, 24.0)]
    for i in range(1, 8):
        # ▉ (U+2589 = 7/8) .. ▏ (U+258F = 1/8): left (8-i)/8 block
        right_x = 12.0 * ((8 - i) / 8.0)
        g[chr(0x2588 + i)] = [_fill_rect(0.0, 0.0, right_x, 24.0)]
    g["\u2590"] = [_fill_rect(6.0, 0.0, 12.0, 24.0)]   # ▐ Right half block
    g["\u2594"] = [_fill_rect(0.0, 0.0, 12.0, 3.0)]    # ▔ Upper 1/8 block
    g["\u2595"] = [_fill_rect(10.5, 0.0, 12.0, 24.0)]  # ▕ Right 1/8 block

    # Quadrants (U+2596..U+259F)
    q_tl = _fill_rect(0.0, 0.0, 6.0, 12.0)
    q_tr = _fill_rect(6.0, 0.0, 12.0, 12.0)
    q_bl = _fill_rect(0.0, 12.0, 6.0, 24.0)
    q_br = _fill_rect(6.0, 12.0, 12.0, 24.0)
    g["\u2596"] = [q_bl]                       # ▖
    g["\u2597"] = [q_br]                       # ▗
    g["\u2598"] = [q_tl]                       # ▘
    g["\u2599"] = [q_tl, q_bl, q_br]           # ▙
    g["\u259a"] = [q_tl, q_br]                 # ▚
    g["\u259b"] = [q_tl, q_tr, q_bl]           # ▛
    g["\u259c"] = [q_tl, q_tr, q_br]           # ▜
    g["\u259d"] = [q_tr]                       # ▝
    g["\u259e"] = [q_tr, q_bl]                 # ▞
    g["\u259f"] = [q_tr, q_bl, q_br]           # ▟

    # =========================================================================
    # 7. PROGRESS BAR ELEMENTS (Fira Code PUA U+EE00..U+EE0B)
    # =========================================================================
    pb_t, pb_b = 6.4, 18.0
    pb_ft, pb_fb = 9.6, 14.8
    # U+EE00 Empty left
    g["\uee00"] = [[(12.0, pb_t), (2.2, pb_t), (2.2, pb_b), (12.0, pb_b)]]
    # U+EE01 Empty middle
    g["\uee01"] = [[(0.0, pb_t), (12.0, pb_t)], [(0.0, pb_b), (12.0, pb_b)]]
    # U+EE02 Empty right
    g["\uee02"] = [[(0.0, pb_t), (9.8, pb_t), (9.8, pb_b), (0.0, pb_b)]]
    # U+EE03 Filled left
    g["\uee03"] = [
        [(12.0, pb_t), (2.2, pb_t), (2.2, pb_b), (12.0, pb_b)],
        _fill_rect(4.2, pb_ft, 12.0, pb_fb),
    ]
    # U+EE04 Filled middle
    g["\uee04"] = [
        [(0.0, pb_t), (12.0, pb_t)],
        [(0.0, pb_b), (12.0, pb_b)],
        _fill_rect(0.0, pb_ft, 12.0, pb_fb),
    ]
    # U+EE05 Filled right
    g["\uee05"] = [
        [(0.0, pb_t), (9.8, pb_t), (9.8, pb_b), (0.0, pb_b)],
        _fill_rect(0.0, pb_ft, 7.8, pb_fb),
    ]
    # U+EE06..U+EE0B 6 Spinner arc frames (120-degree rotating arc)
    for k in range(6):
        start_deg = k * 60 - 90
        end_deg = start_deg + 135
        g[chr(0xEE06 + k)] = [carc(cx, ym, 4.2, start_deg, end_deg, 18)]

    # =========================================================================
    # 8. ADDITIONAL BOX DRAWING (heavy variants + diagonals)
    # =========================================================================
    h = 2.0  # heavy box bar half-thickness (4.0 grid units wide)
    g["\u2501"] = [_fill_rect(0.0, 12.0 - h, 12.0, 12.0 + h)]   # ━
    g["\u2503"] = [_fill_rect(6.0 - h, 0.0, 6.0 + h, 24.0)]     # ┃
    g["\u250f"] = [_fill_rect(6.0 - h, 12.0 - h, 12.0, 12.0 + h), _fill_rect(6.0 - h, 12.0 - h, 6.0 + h, 24.0)]  # ┏
    g["\u2513"] = [_fill_rect(0.0, 12.0 - h, 6.0 + h, 12.0 + h), _fill_rect(6.0 - h, 12.0 - h, 6.0 + h, 24.0)]   # ┓
    g["\u2517"] = [_fill_rect(6.0 - h, 12.0 - h, 12.0, 12.0 + h), _fill_rect(6.0 - h, 0.0, 6.0 + h, 12.0 + h)]   # ┗
    g["\u251b"] = [_fill_rect(0.0, 12.0 - h, 6.0 + h, 12.0 + h), _fill_rect(6.0 - h, 0.0, 6.0 + h, 12.0 + h)]    # ┛
    g["\u2523"] = [_fill_rect(6.0 - h, 0.0, 6.0 + h, 24.0), _fill_rect(6.0 - h, 12.0 - h, 12.0, 12.0 + h)]         # ┣
    g["\u252b"] = [_fill_rect(6.0 - h, 0.0, 6.0 + h, 24.0), _fill_rect(0.0, 12.0 - h, 6.0 + h, 12.0 + h)]          # ┫
    g["\u2533"] = [_fill_rect(0.0, 12.0 - h, 12.0, 12.0 + h), _fill_rect(6.0 - h, 12.0 - h, 6.0 + h, 24.0)]        # ┳
    g["\u253b"] = [_fill_rect(0.0, 12.0 - h, 12.0, 12.0 + h), _fill_rect(6.0 - h, 0.0, 6.0 + h, 12.0 + h)]         # ┻
    g["\u254b"] = [_fill_rect(0.0, 12.0 - h, 12.0, 12.0 + h), _fill_rect(6.0 - h, 0.0, 6.0 + h, 24.0)]             # ╋
    g["\u2571"] = [[(12.0, 0.0), (0.0, 24.0)]]                                                                     # ╱
    g["\u2572"] = [[(0.0, 0.0), (12.0, 24.0)]]                                                                     # ╲
    g["\u2573"] = [[(0.0, 0.0), (12.0, 24.0)], [(12.0, 0.0), (0.0, 24.0)]]                                         # ╳

    # =========================================================================
    # 9. BAGUA TRIGRAMS (U+2630..U+2637)
    # =========================================================================
    # Bits from top to bottom: 0 = solid (yang), 1 = broken (yin)
    # U+2630 ☰ (000), U+2631 ☱ (100), U+2632 ☲ (010), U+2633 ☳ (110),
    # U+2634 ☴ (001), U+2635 ☵ (101), U+2636 ☶ (011), U+2637 ☷ (111)
    y_rows = [8.2, 12.2, 16.2]
    for idx in range(8):
        pls = []
        for bit_pos in range(3):
            y = y_rows[bit_pos]
            is_broken = bool((idx >> bit_pos) & 1)
            if is_broken:
                pls.append([(1.6, y), (4.5, y)])
                pls.append([(7.5, y), (10.4, y)])
            else:
                pls.append([(1.6, y), (10.4, y)])
        g[chr(0x2630 + idx)] = pls

    return g
