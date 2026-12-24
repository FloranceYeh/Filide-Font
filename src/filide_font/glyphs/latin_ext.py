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
    if kind == "macron":
        ym = (y_bot + y_top) / 2.0
        return [[(cx - 2.0, ym), (cx + 2.0, ym)]]
    if kind == "breve":
        return [[(cx - 1.8, y_top), (cx - 0.9, y_bot), (cx + 0.9, y_bot), (cx + 1.8, y_top)]]
    if kind == "dot":
        ym = (y_bot + y_top) / 2.0 + 0.1
        return [[(cx, ym), (cx, ym + 0.01)]]
    if kind == "caron":
        return [[(cx - 1.6, y_top), (cx, y_bot), (cx + 1.6, y_top)]]
    if kind == "dblacute":
        return [
            [(cx - 1.9, y_bot), (cx - 0.5, y_top)],
            [(cx + 1.1, y_bot), (cx + 2.5, y_top)],
        ]
    if kind == "ogonek":
        return [[(cx + 0.8, BASELINE_Y), (cx + 0.2, BASELINE_Y + 1.8), (cx + 1.4, BASELINE_Y + 2.6)]]
    if kind == "comma_below":
        return [[(cx + 0.2, BASELINE_Y + 0.9), (cx - 0.4, BASELINE_Y + 2.5)]]
    if kind == "caron_alt":
        # Compact right-side apostrophe caron for ď, ľ, Ľ, ť
        return [[(cx + 2.2, CAP_TOP + 0.2), (cx + 1.5, CAP_TOP + 2.0)]]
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

    # ------------------------------------------------------------------
    # Latin Extended-A (U+0100..U+017F): complete remaining 123 glyphs
    # ------------------------------------------------------------------
    ext_a_specs = [
        # A/a
        ("Ā", "A", "macron", C), ("ā", "a", "macron", X),
        ("Ă", "A", "breve", C),  ("ă", "a", "breve", X),
        ("Ą", "A", "ogonek", C), ("ą", "a", "ogonek", X),
        # C/c
        ("Ć", "C", "acute", C),  ("ć", "c", "acute", X),
        ("Ĉ", "C", "circ", C),   ("ĉ", "c", "circ", X),
        ("Ċ", "C", "dot", C),    ("ċ", "c", "dot", X),
        ("Č", "C", "caron", C),  ("č", "c", "caron", X),
        # D/d
        ("Ď", "D", "caron", C),
        # E/e
        ("Ē", "E", "macron", C), ("ē", "e", "macron", X),
        ("Ĕ", "E", "breve", C),  ("ĕ", "e", "breve", X),
        ("Ė", "E", "dot", C),    ("ė", "e", "dot", X),
        ("Ę", "E", "ogonek", C), ("ę", "e", "ogonek", X),
        ("Ě", "E", "caron", C),  ("ě", "e", "caron", X),
        # G/g
        ("Ĝ", "G", "circ", C),   ("ĝ", "g", "circ", X),
        ("Ğ", "G", "breve", C),  ("ğ", "g", "breve", X),
        ("Ġ", "G", "dot", C),    ("ġ", "g", "dot", X),
        ("Ģ", "G", "cedilla", C), ("ģ", "g", "dot", X),
        # H/h
        ("Ĥ", "H", "circ", C),   ("ĥ", "h", "circ", C),
        # I/i
        ("Ĩ", "I", "tilde", C),  ("ĩ", "i", "tilde", X),
        ("Ī", "I", "macron", C), ("ī", "i", "macron", X),
        ("Ĭ", "I", "breve", C),  ("ĭ", "i", "breve", X),
        ("Į", "I", "ogonek", C), ("į", "i", "ogonek", X),
        ("İ", "I", "dot", C),
        # J/j
        ("Ĵ", "J", "circ", C),   ("ĵ", "j", "circ", X),
        # K/k
        ("Ķ", "K", "comma_below", C), ("ķ", "k", "comma_below", X),
        # L/l
        ("Ĺ", "L", "acute", C),  ("ĺ", "l", "acute", C),
        ("Ļ", "L", "comma_below", C), ("ļ", "l", "comma_below", X),
        # N/n
        ("Ń", "N", "acute", C),  ("ń", "n", "acute", X),
        ("Ņ", "N", "comma_below", C), ("ņ", "n", "comma_below", X),
        ("Ň", "N", "caron", C),  ("ň", "n", "caron", X),
        # O/o
        ("Ō", "O", "macron", C), ("ō", "o", "macron", X),
        ("Ŏ", "O", "breve", C),  ("ŏ", "o", "breve", X),
        ("Ő", "O", "dblacute", C), ("ő", "o", "dblacute", X),
        # R/r
        ("Ŕ", "R", "acute", C),  ("ŕ", "r", "acute", X),
        ("Ŗ", "R", "comma_below", C), ("ŗ", "r", "comma_below", X),
        ("Ř", "R", "caron", C),  ("ř", "r", "caron", X),
        # S/s
        ("Ś", "S", "acute", C),  ("ś", "s", "acute", X),
        ("Ŝ", "S", "circ", C),   ("ŝ", "s", "circ", X),
        ("Ş", "S", "cedilla", C), ("ş", "s", "cedilla", X),
        ("Š", "S", "caron", C),  ("š", "s", "caron", X),
        # T/t
        ("Ţ", "T", "cedilla", C), ("ţ", "t", "cedilla", X),
        ("Ť", "T", "caron", C),
        # U/u
        ("Ũ", "U", "tilde", C),  ("ũ", "u", "tilde", X),
        ("Ū", "U", "macron", C), ("ū", "u", "macron", X),
        ("Ŭ", "U", "breve", C),  ("ŭ", "u", "breve", X),
        ("Ů", "U", "ring", C),   ("ů", "u", "ring", X),
        ("Ű", "U", "dblacute", C), ("ű", "u", "dblacute", X),
        ("Ų", "U", "ogonek", C), ("ų", "u", "ogonek", X),
        # W/w, Y/y, Z/z
        ("Ŵ", "W", "circ", C),   ("ŵ", "w", "circ", X),
        ("Ŷ", "Y", "circ", C),   ("ŷ", "y", "circ", X),
        ("Ź", "Z", "acute", C),  ("ź", "z", "acute", X),
        ("Ż", "Z", "dot", C),    ("ż", "z", "dot", X),
        ("Ž", "Z", "caron", C),  ("ž", "z", "caron", X),
    ]

    # Per-character accent X overrides so marks center on stems / legs
    target_acx = {
        "ĥ": 3.0,
        "Ĺ": 3.8,
        "ĺ": 4.6,
        "Ą": 8.8,
        "ą": 8.5,
        "Ę": 8.6,
        "ę": 6.6,
        "Į": 5.2,
        "į": 3.8,
        "Ų": 5.2,
        "ų": 8.4,
    }

    for target, base, kind, top_y in ext_a_specs:
        if target in g:
            continue
        if target == "ĵ":
            pls = [pl for pl in base_glyphs["j"] if len(pl) > 2 or math.hypot(pl[0][0] - pl[-1][0], pl[0][1] - pl[-1][1]) >= 0.05]
        elif target == "į":
            # Retain the dot on lowercase i with ogonek below
            pls = [list(pl) for pl in base_glyphs["i"]]
        else:
            pls = _base_no_dot(base_glyphs, base)
        acx = target_acx.get(target, accent_cx.get(base, cx))
        if target == "ģ":
            # Turned comma above g
            g[target] = [list(pl) for pl in base_glyphs["g"]] + [[(cx + 0.2, X - 1.5), (cx - 0.3, X - 3.0)]]
        elif target == "İ":
            g[target] = [list(pl) for pl in base_glyphs["I"]] + _accent("dot", cx, C)
        else:
            g[target] = pls + _accent(kind, acx, top_y)

    # Caron-alt letters (ď, Ľ, ľ, ť) with clean separation from stems
    g["ď"] = shift_pl(base_glyphs["d"], -1.3, 0.0) + [[(10.2, C - 0.2), (9.4, C + 2.0)]]
    g["Ľ"] = shift_pl(base_glyphs["L"], -0.6, 0.0) + [[(7.8, C - 0.2), (7.0, C + 2.0)]]
    g["ľ"] = shift_pl(base_glyphs["l"], -0.8, 0.0) + [[(8.6, C - 0.2), (7.8, C + 2.0)]]
    g["ť"] = shift_pl(base_glyphs["t"], -0.8, 0.0) + [[(9.2, C - 0.2), (8.4, C + 2.0)]]

    # D with stroke (Đ U+0110) — visually identical to Eth Ð
    g["Đ"] = [list(pl) for pl in g["Ð"]]

    # H/h with stroke (Ħ/ħ)
    g["Ħ"] = [list(pl) for pl in base_glyphs["H"]] + [[(1.5, 6.8), (10.5, 6.8)]]
    g["ħ"] = [list(pl) for pl in base_glyphs["h"]] + [[(1.6, 6.4), (5.6, 6.4)]]

    # T/t with stroke (Ŧ/ŧ)
    g["Ŧ"] = [list(pl) for pl in base_glyphs["T"]] + [[(3.2, 11.4), (8.8, 11.4)]]
    g["ŧ"] = [list(pl) for pl in base_glyphs["t"]] + [[(3.4, 13.8), (8.6, 13.8)]]

    # L/l with stroke (Ł/ł)
    g["Ł"] = [list(pl) for pl in base_glyphs["L"]] + [[(1.6, 13.0), (7.2, 9.4)]]
    g["ł"] = [list(pl) for pl in base_glyphs["l"]] + [[(3.2, 12.6), (8.8, 9.2)]]

    # L/l with middle dot (Ŀ/ŀ)
    g["Ŀ"] = [list(pl) for pl in base_glyphs["L"]] + [[(8.2, 11.0), (8.2, 11.02)]]
    g["ŀ"] = shift_pl(base_glyphs["l"], -0.6, 0.0) + [[(8.4, 11.0), (8.4, 11.02)]]

    # Compact IJ / ij ligatures
    g["Ĳ"] = [  # Derived from U with a clean bottom-left break (serifless I + curved J)
        [(2.4, C), (2.4, 12.2)],
        carc(6.0, 14.4, 3.6, 152, 0, 24) + [(9.6, C)],
    ]
    g["ĳ"] = [
        [(3.2, X), (3.2, B)],
        [(3.2, 6.2), (3.2, 6.22)],
        [(8.4, X), (8.4, 19.2)] + carc(6.4, 19.2, 2.0, 0, 180, 14),
        [(8.4, 6.2), (8.4, 6.22)],
    ]

    # Small kra (ĸ U+0138) — lowercase-height K
    g["ĸ"] = [
        [(3.0, X), (3.0, B)],
        [(8.8, X), (3.0, 13.6), (9.0, B)],
    ]

    # n preceded by apostrophe (ŉ U+0149)
    g["ŉ"] = [
        [(2.3, C + 1.8), (1.5, C + 4.4)],
        *shift_pl(base_glyphs["n"], 1.1, 0.0),
    ]

    # Eng (Ŋ U+014A / ŋ U+014B)
    g["Ŋ"] = [
        [(2.8, B), (2.8, C), (9.0, B), (9.0, C)],
        [(9.0, B), (9.0, 20.0)] + carc(7.0, 20.0, 2.0, 0, 150, 12),
    ]
    g["ŋ"] = [
        [list(pl) for pl in base_glyphs["n"]][0],
        [(3.0, 12.2)] + carc(6.0, 12.2, 3.0, 180, 360, 14) + [(9.0, 19.8)] + carc(7.0, 19.8, 2.0, 0, 150, 12),
    ]

    # Long s (ſ U+017F)
    g["ſ"] = [
        [(5.0, B), (5.0, 6.8)] + carc(7.4, 6.8, 2.4, 180, 315, 14),
        [(3.0, 9.6), (5.0, 9.6)],
    ]

    return g
