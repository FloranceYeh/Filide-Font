"""Latin-1 Supplement accented letters & ligatures (composed from base ASCII glyphs)."""

import math
from ..constants import BASELINE_Y, CAP_TOP, CX, X_TOP
from ..geometry import carc, shift_pl


def _accent(kind, cx, top_y):
    """Return list of polylines for a diacritic mark placed cleanly above top_y."""
    # top_y is ~4.0 for uppercase, ~9.0 for lowercase
    gap = 1.6 if top_y > 6.0 else 1.2
    y_bot = top_y - gap
    y_top = y_bot - 1.8
    if kind == "acute":
        return [[(cx - 0.9, y_bot), (cx + 1.1, y_top)]]
    if kind == "grave":
        return [[(cx + 0.9, y_bot), (cx - 1.1, y_top)]]
    if kind == "circ":
        return [[(cx - 1.6, y_bot), (cx, y_top), (cx + 1.6, y_bot)]]
    if kind == "tilde":
        pts = []
        for i in range(15):
            t = i / 14.0
            x = cx - 2.0 + 4.0 * t
            y = (y_bot + y_top) / 2.0 - 0.7 * math.sin(t * 2.0 * math.pi)
            pts.append((x, y))
        return [pts]
    if kind == "uml":
        ym = (y_bot + y_top) / 2.0 + 0.2
        return [[(cx - 1.4, ym), (cx - 1.4, ym + 0.01)], [(cx + 1.4, ym), (cx + 1.4, ym + 0.01)]]
    if kind == "ring":
        return [carc(cx, (y_bot + y_top) / 2.0, 1.0, 0, 360, 14)]
    if kind == "cedilla":
        return [[(cx, BASELINE_Y + 0.6), (cx + 0.6, BASELINE_Y + 1.8), (cx - 0.4, BASELINE_Y + 2.8)]]
    return []


def _base_no_dot(base_glyphs, ch):
    """Strip the dot from lowercase 'i' when adding an accent above it."""
    pls = base_glyphs[ch]
    if ch == "i":
        return [pl for pl in pls if len(pl) > 2 or math.hypot(pl[0][0] - pl[-1][0], pl[0][1] - pl[-1][1]) >= 0.05]
    return [list(pl) for pl in pls]


def build(base_glyphs):
    """Return dict mapping Latin-1 accented characters -> list of polylines."""
    g = {}
    B = BASELINE_Y
    C = CAP_TOP
    X = X_TOP
    cx = CX

    accent_cx = {
        "i": 4.6,
        "j": 7.2,
    }

    specs = [
        # Uppercase A-U, Y, N, C
        ("À", "A", "grave", C), ("Á", "A", "acute", C), ("Â", "A", "circ", C),
        ("Ã", "A", "tilde", C), ("Ä", "A", "uml", C),   ("Å", "A", "ring", C),
        ("Ç", "C", "cedilla", C),
        ("È", "E", "grave", C), ("É", "E", "acute", C), ("Ê", "E", "circ", C), ("Ë", "E", "uml", C),
        ("Ì", "I", "grave", C), ("Í", "I", "acute", C), ("Î", "I", "circ", C), ("Ï", "I", "uml", C),
        ("Ñ", "N", "tilde", C),
        ("Ò", "O", "grave", C), ("Ó", "O", "acute", C), ("Ô", "O", "circ", C),
        ("Õ", "O", "tilde", C), ("Ö", "O", "uml", C),
        ("Ù", "U", "grave", C), ("Ú", "U", "acute", C), ("Û", "U", "circ", C), ("Ü", "U", "uml", C),
        ("Ý", "Y", "acute", C), ("Ÿ", "Y", "uml", C),
        # Lowercase a-u, y, n, c
        ("à", "a", "grave", X), ("á", "a", "acute", X), ("â", "a", "circ", X),
        ("ã", "a", "tilde", X), ("ä", "a", "uml", X),   ("å", "a", "ring", X),
        ("ç", "c", "cedilla", X),
        ("è", "e", "grave", X), ("é", "e", "acute", X), ("ê", "e", "circ", X), ("ë", "e", "uml", X),
        ("ì", "i", "grave", X), ("í", "i", "acute", X), ("î", "i", "circ", X), ("ï", "i", "uml", X),
        ("ñ", "n", "tilde", X),
        ("ò", "o", "grave", X), ("ó", "o", "acute", X), ("ô", "o", "circ", X),
        ("õ", "o", "tilde", X), ("ö", "o", "uml", X),
        ("ù", "u", "grave", X), ("ú", "u", "acute", X), ("û", "u", "circ", X), ("ü", "u", "uml", X),
        ("ý", "y", "acute", X), ("ÿ", "y", "uml", X),
    ]

    for target, base, kind, top_y in specs:
        pls = _base_no_dot(base_glyphs, base)
        acx = accent_cx.get(base, cx)
        g[target] = pls + _accent(kind, acx, top_y)

    # Dotless i
    g["ı"] = _base_no_dot(base_glyphs, "i")

    # Slashed O / o
    g["Ø"] = [list(pl) for pl in base_glyphs["O"]] + [[(2.2, 18.2), (9.8, 3.8)]]
    g["ø"] = [list(pl) for pl in base_glyphs["o"]] + [[(2.4, 18.2), (9.6, 8.8)]]

    # German sharp s (ß)
    g["ß"] = [
        [(3.2, B), (3.2, 6.8)]
        + carc(6.0, 6.8, 2.8, 180, 360, 18)
        + carc(6.0, 8.0, 2.8, 0, 90, 10)
        + [(5.4, 10.8)]
        + carc(5.8, 14.4, 3.6, 270, 450, 18)
        + [(4.4, 18.0)],
    ]

    # Non-breaking space (U+00A0) & Soft hyphen (U+00AD)
    g["\u00A0"] = []
    g["\u00AD"] = [[(3.2, 12.2), (8.8, 12.2)]]

    # Eth / Ð / đ / ð (keep Ð unchanged; ð uses one C1-smooth unbroken bowl + arch)
    g["Ð"] = [list(pl) for pl in base_glyphs["D"]] + [[(1.4, 11.0), (5.8, 11.0)]]
    g["đ"] = [list(pl) for pl in base_glyphs["d"]] + [[(6.6, 6.4), (10.8, 6.4)]]
    def _cbez(p0, p1, p2, p3, steps=18):
        pts = []
        for i in range(steps + 1):
            t = i / float(steps)
            u = 1.0 - t
            pts.append((
                u**3 * p0[0] + 3 * u**2 * t * p1[0] + 3 * u * t**2 * p2[0] + t**3 * p3[0],
                u**3 * p0[1] + 3 * u**2 * t * p1[1] + 3 * u * t**2 * p2[1] + t**3 * p3[1],
            ))
        return pts

    g["ð"] = [
        # Perfectly smooth closed oval bowl (cardinal Bezier tangents, zero pinch)
        _cbez((9.50, 13.70), (9.50, 11.33), (7.93, 9.40), (6.00, 9.40), 14)
        + _cbez((6.00, 9.40), (4.07, 9.40), (2.50, 11.33), (2.50, 13.70), 14)[1:]
        + _cbez((2.50, 13.70), (2.50, 16.07), (4.07, 18.00), (6.00, 18.00), 14)[1:]
        + _cbez((6.00, 18.00), (7.93, 18.00), (9.50, 16.07), (9.50, 13.70), 14)[1:]
        # C1-tangent continuous arch flowing straight up from (9.50, 13.70) to δ cap height
        + _cbez((9.5, 13.7), (9.5, 7.6), (6.4, 4.1), (3.6, 4.3), 20)[1:],
        # Raised symmetric crossbar centered on the upper stem
        [(5.2, 7.19), (10.0, 6.09)],
    ]

    # Icelandic Thorn / Þ / þ
    g["Þ"] = [
        [(3.0, C), (3.0, B)],
        [(3.0, 7.2), (6.4, 7.2)] + carc(6.4, 10.6, 3.4, 270, 450, 18) + [(3.0, 14.0)],
    ]
    g["þ"] = [
        [(3.0, C), (3.0, 22.0)],
        [(3.0, 9.6), (6.2, 9.6)] + carc(6.2, 13.6, 4.0, 270, 450, 18) + [(3.0, 17.6)],
    ]

    # Æ / æ & Œ / œ (compact ligature forms fitted into 12-unit cell)
    g["Æ"] = [
        [(1.6, B), (5.6, C), (5.6, B)],
        [(1.6 + (B - 13.0) / (B - C) * (5.6 - 1.6), 13.0), (5.6, 13.0)],
        [(5.6, C), (10.4, C)],
        [(5.6, 11.0), (9.6, 11.0)],
        [(5.6, B), (10.4, B)],
    ]
    g["æ"] = [
        # Classic double-story 'a' top arch flowing down the shared middle spine (x=6.0)
        carc(3.8, 11.2, 2.2, 205, 360, 18) + [(6.0, B)],
        # Lower bowl with semicircular left end and horizontal top/bottom meeting x=6.0
        [(6.0, 13.5), (3.85, 13.5)]
        + carc(3.85, 15.75, 2.25, 270, 90, 18)
        + [(6.0, B)],
        # 'e' crossbar (collinear at y=13.5) + upper arch & lower bowl merging into x=6.0
        [(6.0, 13.5), (10.4, 13.5)]
        + carc(8.2, 11.2, 2.2, 360, 180, 18)
        + carc(8.2, 15.8, 2.2, 180, 35, 20),
    ]
    g["Œ"] = [
        # O and E flush at x=6.6 with identical cap height (C=4.0 to B=18.0)
        carc(4.0, 6.6, 2.6, 180, 360, 18) + carc(4.0, 15.4, 2.6, 0, 180, 18) + [(1.4, 6.6)],
        [(10.6, C), (6.6, C), (6.6, B), (10.6, B)],
        [(6.6, 11.0), (9.8, 11.0)],
    ]
    g["œ"] = [
        carc(3.8, 12.2, 2.2, 180, 360, 14) + carc(3.8, 14.8, 2.2, 0, 180, 14) + [(1.6, 12.2)],
        [(6.0, 13.1), (10.4, 13.1)] + carc(8.2, 12.2, 2.2, 0, -180, 14) + carc(8.2, 14.8, 2.2, 180, 38, 14),
    ]

    # Slightly nudge shifted marks check
    _ = shift_pl
    return g
