"""v2.3 programming font extensions: UI/Indicators (15), Math/Logic (20),
Fractions/Misc Punct (16), and remaining Box Drawing (70 -> 128/128 complete).
"""

import math


def _fill_rect(x0, y0, x1, y1):
    return ("FILL", [(x0, y0), (x1, y0), (x1, y1), (x0, y1)])


def _fill_poly(pts):
    return ("FILL", list(pts))


def _arc(cx, cy, r, a0, a1, steps=20):
    return [
        (
            cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / steps)),
            cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / steps)),
        )
        for i in range(steps + 1)
    ]


def _bez(p0, p1, p2, p3, steps=14):
    return [
        (
            (1 - t) ** 3 * p0[0] + 3 * (1 - t) ** 2 * t * p1[0] + 3 * (1 - t) * t ** 2 * p2[0] + t ** 3 * p3[0],
            (1 - t) ** 3 * p0[1] + 3 * (1 - t) ** 2 * t * p1[1] + 3 * (1 - t) * t ** 2 * p2[1] + t ** 3 * p3[1],
        )
        for t in [i / steps for i in range(steps + 1)]
    ]


def _fill_circle(cx, cy, r, steps=20):
    return _fill_poly(
        [
            (cx + r * math.cos(2.0 * math.pi * i / steps), cy + r * math.sin(2.0 * math.pi * i / steps))
            for i in range(steps)
        ]
    )


def _scale_glyph(polylines, sx, sy, target_cx, target_yc, src_cx=6.0, src_yc=11.1):
    out = []
    for pl in polylines:
        if isinstance(pl, tuple) and len(pl) == 2 and pl[0] == "FILL":
            out.append(("FILL", [(target_cx + (x - src_cx) * sx, target_yc + (y - src_yc) * sy) for (x, y) in pl[1]]))
        else:
            out.append([(target_cx + (x - src_cx) * sx, target_yc + (y - src_yc) * sy) for (x, y) in pl])
    return out


def build(base_glyphs):
    """Return dict mapping v2.3 extension chars -> polylines / ('FILL', pts)."""
    g = {}
    cx, ym = 6.0, 12.2

    # =========================================================================
    # 1. UI / INDICATORS (15 glyphs)
    # =========================================================================
    # ◌ U+25CC Dotted circle
    g["\u25cc"] = [_arc(cx, ym, 4.4, a, a + 22, 4) for a in range(0, 360, 45)]
    # ◍ U+25CD Circle with vertical fill
    g["\u25cd"] = [
        _arc(cx, ym, 4.4, 0, 360, 28),
        [(cx, ym - 4.4), (cx, ym + 4.4)],
        [(cx - 2.2, ym - 3.8), (cx - 2.2, ym + 3.8)],
        [(cx + 2.2, ym - 3.8), (cx + 2.2, ym + 3.8)],
    ]
    # ◐ ◑ ◒ ◓ Half-filled circles
    g["\u25d0"] = [_arc(cx, ym, 4.4, 0, 360, 28), _fill_poly(_arc(cx, ym, 4.4, 90, 270, 16))]
    g["\u25d1"] = [_arc(cx, ym, 4.4, 0, 360, 28), _fill_poly(_arc(cx, ym, 4.4, -90, 90, 16))]
    g["\u25d2"] = [_arc(cx, ym, 4.4, 0, 360, 28), _fill_poly(_arc(cx, ym, 4.4, 0, 180, 16))]
    g["\u25d3"] = [_arc(cx, ym, 4.4, 0, 360, 28), _fill_poly(_arc(cx, ym, 4.4, 180, 360, 16))]
    def _dedup(pts, eps=0.05):
        res = []
        for p in pts:
            if not res or math.hypot(p[0] - res[-1][0], p[1] - res[-1][1]) >= eps:
                res.append(p)
        if len(res) > 1 and math.hypot(res[0][0] - res[-1][0], res[0][1] - res[-1][1]) < eps:
            res.pop()
        return res

    def _round_poly(pts, r=0.55, segs=6):
        pts = _dedup(pts)
        n = len(pts)
        out = []
        for i in range(n):
            p_prev, p, p_next = pts[(i - 1) % n], pts[i], pts[(i + 1) % n]
            v1 = (p_prev[0] - p[0], p_prev[1] - p[1])
            v2 = (p_next[0] - p[0], p_next[1] - p[1])
            l1, l2 = math.hypot(*v1), math.hypot(*v2)
            if l1 < 1e-6 or l2 < 1e-6:
                out.append(p)
                continue
            dd = min(r, l1 * 0.45, l2 * 0.45)
            a = (p[0] + v1[0] / l1 * dd, p[1] + v1[1] / l1 * dd)
            b = (p[0] + v2[0] / l2 * dd, p[1] + v2[1] / l2 * dd)
            for j in range(segs + 1):
                t = j / segs
                mt = 1.0 - t
                out.append((mt * mt * a[0] + 2 * mt * t * p[0] + t * t * b[0], mt * mt * a[1] + 2 * mt * t * p[1] + t * t * b[1]))
        return out

    # Shared rounded flared stem for both ♠ and ♣
    _suit_stem = _fill_poly(
        _round_poly(
            _bez((5.9, 12.2), (5.9, 14.7), (5.1, 15.8), (4.1, 16.5), 10)
            + [(4.0, 17.0), (8.0, 17.0)]
            + _bez((7.9, 16.5), (6.9, 15.8), (6.1, 14.7), (6.1, 12.2), 10),
            r=0.45,
            segs=5,
        )
    )
    _suit_stem = _fill_poly(_dedup(_suit_stem[1]))
    # ♠ U+2660 Spade (rounded tip, lobes, and shared rounded stem)
    g["\u2660"] = [
        _fill_poly(
            _bez((6.45, 7.2), (7.6, 8.8), (10.5, 10.9), (9.9, 13.4), 12)
            + _bez((9.9, 13.4), (9.4, 15.3), (7.2, 15.0), (6.0, 13.3), 10)
            + _bez((6.0, 13.3), (4.8, 15.0), (2.6, 15.3), (2.1, 13.4), 10)
            + _bez((2.1, 13.4), (1.5, 10.9), (4.4, 8.8), (5.55, 7.2), 12)
            + _bez((5.55, 7.2), (5.8, 6.8), (6.2, 6.8), (6.45, 7.2), 6)
        ),
        _suit_stem,
    ]
    # ♣ U+2663 Club (3 round lobes + center bridge + exact same shared rounded stem)
    g["\u2663"] = [
        _fill_circle(6.0, 8.8, 2.05, 18),
        _fill_circle(3.6, 12.1, 2.05, 18),
        _fill_circle(8.4, 12.1, 2.05, 18),
        _fill_circle(6.0, 11.6, 1.35, 14),
        _suit_stem,
    ]
    # ♥ U+2665 Heart (full symmetric lobes + soft rounded bottom tip)
    g["\u2665"] = [
        _fill_poly(
            _bez((5.45, 16.5), (4.5, 15.5), (1.3, 12.9), (1.3, 9.8), 16)
            + _bez((1.3, 9.8), (1.3, 7.6), (3.1, 6.8), (4.6, 7.5), 12)
            + _bez((4.6, 7.5), (5.4, 7.9), (5.8, 8.6), (6.0, 9.2), 8)
            + _bez((6.0, 9.2), (6.2, 8.6), (6.6, 7.9), (7.4, 7.5), 8)
            + _bez((7.4, 7.5), (8.9, 6.8), (10.7, 7.6), (10.7, 9.8), 12)
            + _bez((10.7, 9.8), (10.7, 12.9), (7.5, 15.5), (6.55, 16.5), 16)
            + _bez((6.55, 16.5), (6.2, 16.9), (5.8, 16.9), (5.45, 16.5), 6)
        ),
    ]
    # ♦ U+2666 Diamond (all 4 corners softly rounded)
    g["\u2666"] = [_fill_poly(_round_poly([(6.0, 6.6), (10.3, 12.0), (6.0, 17.4), (1.7, 12.0)], r=1.0, segs=8))]
    # ♪ U+266A Eighth note
    g["\u266a"] = [
        _fill_circle(4.2, 15.8, 1.9, 14),
        [(5.9, 15.8), (5.9, 7.0)],
        _bez((5.9, 7.0), (7.8, 7.6), (9.6, 8.8), (9.2, 11.4), 10),
    ]
    # ♫ U+266B Beamed eighth notes
    g["\u266b"] = [
        _fill_circle(3.0, 16.0, 1.7, 14),
        _fill_circle(8.4, 14.8, 1.7, 14),
        [(4.5, 16.0), (4.5, 8.2), (9.9, 6.8), (9.9, 14.8)],
        [(4.5, 10.6), (9.9, 9.2)],
    ]
    # ⚠ U+26A0 Warning sign
    g["\u26a0"] = [
        [(6.0, 7.0), (10.8, 16.8), (1.2, 16.8), (6.0, 7.0)],
        [(6.0, 10.4), (6.0, 13.6)],
        [(6.0, 15.2)],
    ]
    # ⚡ U+26A1 High voltage
    g["\u26a1"] = [
        _fill_poly([(7.4, 6.0), (2.4, 12.8), (5.8, 12.8), (4.6, 18.4), (9.6, 11.4), (6.2, 11.4)]),
    ]
    # ⚙ U+2699 Gear
    _gear_pts = []
    for i in range(8):
        a = i * 45.0
        for da, rr in [(-14, 3.95), (-8, 5.25), (8, 5.25), (14, 3.95)]:
            rad = math.radians(a + da)
            _gear_pts.append((cx + rr * math.cos(rad), ym + rr * math.sin(rad)))
    _gear_pts.append(_gear_pts[0])
    g["\u2699"] = [_gear_pts, _arc(cx, ym, 2.15, 0, 360, 22)]

    # =========================================================================
    # 2. MATH & LOGIC (20 glyphs)
    # =========================================================================
    # ∝ U+221D Proportional to
    g["\u221d"] = [
        _bez((10.0, 9.8), (7.6, 9.8), (6.2, 11.8), (4.2, 13.8), 12)
        + _bez((4.2, 13.8), (2.6, 15.2), (1.4, 14.0), (1.4, ym), 10)
        + _bez((1.4, ym), (1.4, 10.4), (2.6, 9.2), (4.2, 10.6), 10)
        + _bez((4.2, 10.6), (6.2, 12.6), (7.6, 14.6), (10.0, 14.6), 12),
    ]
    # ∠ U+2220 Angle
    g["\u2220"] = [
        [(10.0, 7.8), (1.8, 16.4), (10.2, 16.4)],
        _arc(1.8, 16.4, 3.4, -46, 0, 10),
    ]
    # ∥ U+2225 Parallel to
    g["\u2225"] = [[(4.2, 5.4), (4.2, 19.0)], [(7.8, 5.4), (7.8, 19.0)]]
    # ⊥ U+22A5 Up tack / perpendicular
    g["\u22a5"] = [[(1.8, 17.0), (10.2, 17.0)], [(6.0, 7.2), (6.0, 17.0)]]
    # ⊤ U+22A4 Down tack / top
    g["\u22a4"] = [[(1.8, 7.4), (10.2, 7.4)], [(6.0, 7.4), (6.0, 17.2)]]
    # ∼ U+223C Tilde operator
    _tilde_pl = _bez((1.6, 12.6), (3.4, 9.2), (5.0, 11.2), (6.0, ym), 10) + _bez((6.0, ym), (7.0, 13.2), (8.6, 15.2), (10.4, 11.8), 10)
    g["\u223c"] = [_tilde_pl]
    # ≃ U+2243 Asymptotically equal to
    g["\u2243"] = [
        [(x, y - 2.0) for (x, y) in _tilde_pl],
        [(1.8, 15.6), (10.2, 15.6)],
    ]
    # ≅ U+2245 Approximately equal to
    g["\u2245"] = [
        [(x, y - 3.0) for (x, y) in _tilde_pl],
        [(1.8, 13.2), (10.2, 13.2)],
        [(1.8, 16.4), (10.2, 16.4)],
    ]
    # ≢ U+2262 Not identical to
    g["\u2262"] = [
        [(1.8, 9.0), (10.2, 9.0)],
        [(1.8, ym), (10.2, ym)],
        [(1.8, 15.4), (10.2, 15.4)],
        [(8.2, 6.2), (3.8, 18.2)],
    ]
    # ⟨ U+27E8 Mathematical left angle bracket
    g["\u27e8"] = [[(8.2, 4.6), (3.6, ym), (8.2, 19.8)]]
    # ⟩ U+27E9 Mathematical right angle bracket
    g["\u27e9"] = [[(3.8, 4.6), (8.4, ym), (3.8, 19.8)]]
    # ⌈ ⌉ ⌊ ⌋ Ceiling & floor
    g["\u2308"] = [[(9.2, 4.8), (4.4, 4.8), (4.4, 19.6)]]
    g["\u2309"] = [[(2.8, 4.8), (7.6, 4.8), (7.6, 19.6)]]
    g["\u230a"] = [[(4.4, 4.8), (4.4, 19.6), (9.2, 19.6)]]
    g["\u230b"] = [[(7.6, 4.8), (7.6, 19.6), (2.8, 19.6)]]
    # ⊢ U+22A2 Right tack / proves
    g["\u22a2"] = [[(2.6, 6.8), (2.6, 17.6)], [(2.6, ym), (9.6, ym)]]
    # ⊨ U+22A8 True / models
    g["\u22a8"] = [[(2.4, 6.8), (2.4, 17.6)], [(2.4, 10.4), (9.6, 10.4)], [(2.4, 14.0), (9.6, 14.0)]]
    # ⋯ U+22EF Midline horizontal ellipsis
    g["\u22ef"] = [[(2.2, ym)], [(6.0, ym)], [(9.8, ym)]]
    # ⋮ U+22EE Vertical ellipsis
    g["\u22ee"] = [[(cx, 7.6)], [(cx, ym)], [(cx, 16.8)]]
    # ⋱ U+22F1 Down right diagonal ellipsis
    g["\u22f1"] = [[(2.4, 7.6)], [(cx, ym)], [(9.6, 16.8)]]

    # =========================================================================
    # 3. FRACTIONS & MISC PUNCTUATION (16 glyphs)
    # =========================================================================
    def _frac(num_ch, den_ch):
        return (
            _scale_glyph(base_glyphs[num_ch], 0.44, 0.44, target_cx=3.1, target_yc=7.6)
            + [[(9.2, 5.4), (2.8, 18.8)]]
            + _scale_glyph(base_glyphs[den_ch], 0.44, 0.44, target_cx=8.9, target_yc=16.2)
        )

    g["\u00bc"] = _frac("1", "4")  # ¼
    g["\u00bd"] = _frac("1", "2")  # ½
    g["\u00be"] = _frac("3", "4")  # ¾
    # ‰ U+2030 Per mille
    g["\u2030"] = [
        _arc(2.6, 8.2, 1.5, 0, 360, 16),
        [(8.4, 6.2), (2.6, 18.2)],
        _arc(5.4, 16.4, 1.4, 0, 360, 16),
        _arc(9.4, 16.4, 1.4, 0, 360, 16),
    ]
    # ‱ U+2031 Per ten thousand
    g["\u2031"] = [
        _arc(2.2, 8.0, 1.25, 0, 360, 14),
        [(7.4, 6.0), (1.8, 17.8)],
        _arc(3.8, 16.6, 1.0, 0, 360, 14),
        _arc(7.0, 16.6, 1.0, 0, 360, 14),
        _arc(10.2, 16.6, 1.0, 0, 360, 14),
    ]
    # † U+2020 Dagger
    g["\u2020"] = [[(cx, 5.4), (cx, 19.2)], [(2.8, 9.6), (9.2, 9.6)]]
    # ‡ U+2021 Double dagger
    g["\u2021"] = [[(cx, 5.4), (cx, 19.2)], [(2.8, 9.0), (9.2, 9.0)], [(2.8, 15.2), (9.2, 15.2)]]
    # № U+2116 Numero sign
    g["\u2116"] = [
        [(1.4, 17.8), (1.4, 6.6), (6.0, 17.8), (6.0, 6.6)],
        _arc(9.0, 10.6, 1.8, 0, 360, 16),
        [(7.4, 14.4), (10.6, 14.4)],
    ]
    # ¦ U+00A6 Broken bar
    g["\u00a6"] = [[(cx, 4.6), (cx, 10.2)], [(cx, 14.2), (cx, 19.8)]]
    # ¤ U+00A4 Currency sign
    g["\u00a4"] = [
        _arc(cx, ym, 3.0, 0, 360, 22),
        [(2.4, 8.6), (3.8, 10.0)],
        [(9.6, 8.6), (8.2, 10.0)],
        [(2.4, 15.8), (3.8, 14.4)],
        [(9.6, 15.8), (8.2, 14.4)],
    ]
    # ª U+00AA Feminine ordinal indicator
    g["\u00aa"] = _scale_glyph(base_glyphs["a"], 0.46, 0.46, target_cx=6.0, target_yc=6.4) + [[(3.6, 12.2), (8.4, 12.2)]]
    # º U+00BA Masculine ordinal indicator
    g["\u00ba"] = _scale_glyph(base_glyphs["o"], 0.46, 0.46, target_cx=6.0, target_yc=6.4) + [[(3.6, 12.2), (8.4, 12.2)]]
    # ¯ U+00AF Macron
    g["\u00af"] = [[(2.4, 5.2), (9.6, 5.2)]]
    # ´ U+00B4 Acute accent
    g["\u00b4"] = [[(7.8, 4.8), (4.6, 8.2)]]
    # ¨ U+00A8 Diaeresis
    g["\u00a8"] = [[(3.8, 6.2)], [(8.2, 6.2)]]
    # ¸ U+00B8 Cedilla
    g["\u00b8"] = [[(6.0, 17.6), (6.0, 19.2)] + _arc(5.8, 20.6, 1.4, -80, 120, 10)]

    # =========================================================================
    # 4. REMAINING BOX DRAWING (70 glyphs -> U+2500..U+257F 128/128 complete)
    # Exact match to symbols_ext.py (light=stroke) and console_ui.py (heavy h=2.0)
    # =========================================================================
    h = 2.0
    bx, by = 6.0, 12.0

    def _arms(left=None, right=None, up=None, down=None):
        """Each arg is None | 'L' (light stroke) | 'H' (heavy fill rect h=2.0)."""
        items = []
        # Heavy segments first
        if left == "H":
            items.append(_fill_rect(0.0, by - h, bx + (h if (up == "H" or down == "H") else 0.0), by + h))
        if right == "H":
            items.append(_fill_rect(bx - (h if (up == "H" or down == "H") else 0.0), by - h, 12.0, by + h))
        if up == "H":
            items.append(_fill_rect(bx - h, 0.0, bx + h, by + (h if (left == "H" or right == "H") else 0.0)))
        if down == "H":
            items.append(_fill_rect(bx - h, by - (h if (left == "H" or right == "H") else 0.0), bx + h, 24.0))
        # Light segments
        if left == "L":
            items.append([(0.0, by), (bx, by)])
        if right == "L":
            items.append([(bx, by), (12.0, by)])
        if up == "L":
            items.append([(bx, 0.0), (bx, by)])
        if down == "L":
            items.append([(bx, by), (bx, 24.0)])
        return items

    def _h_dash(n, heavy=False):
        span = 12.0 / n
        gap = span * 0.34
        out = []
        for i in range(n):
            x0 = i * span + gap * 0.5
            x1 = (i + 1) * span - gap * 0.5
            out.append(_fill_rect(x0, by - h, x1, by + h) if heavy else [(x0, by), (x1, by)])
        return out

    def _v_dash(n, heavy=False):
        span = 24.0 / n
        gap = span * 0.34
        out = []
        for i in range(n):
            y0 = i * span + gap * 0.5
            y1 = (i + 1) * span - gap * 0.5
            out.append(_fill_rect(bx - h, y0, bx + h, y1) if heavy else [(bx, y0), (bx, y1)])
        return out

    # Dashed lines (triple, quad, double)
    g["\u2504"] = _h_dash(3, False)  # ┄
    g["\u2505"] = _h_dash(3, True)   # ┅
    g["\u2506"] = _v_dash(3, False)  # ┆
    g["\u2507"] = _v_dash(3, True)   # ┇
    g["\u2508"] = _h_dash(4, False)  # ┈
    g["\u2509"] = _h_dash(4, True)   # ┉
    g["\u250a"] = _v_dash(4, False)  # ┊
    g["\u250b"] = _v_dash(4, True)   # ┋
    g["\u254c"] = _h_dash(2, False)  # ╌
    g["\u254d"] = _h_dash(2, True)   # ╍
    g["\u254e"] = _v_dash(2, False)  # ╎
    g["\u254f"] = _v_dash(2, True)   # ╏

    # Mixed light/heavy corners, tees, crosses, and half-arms
    box_spec = {
        0x250D: dict(right="H", down="L"),   # ┍
        0x250E: dict(right="L", down="H"),   # ┎
        0x2511: dict(left="H", down="L"),    # ┑
        0x2512: dict(left="L", down="H"),    # ┒
        0x2515: dict(right="H", up="L"),     # ┕
        0x2516: dict(right="L", up="H"),     # ┖
        0x2519: dict(left="H", up="L"),      # ┙
        0x251A: dict(left="L", up="H"),      # ┚
        0x251D: dict(up="L", down="L", right="H"),  # ┝
        0x251E: dict(up="H", down="L", right="L"),  # ┞
        0x251F: dict(up="L", down="H", right="L"),  # ┟
        0x2520: dict(up="H", down="H", right="L"),  # ┠
        0x2521: dict(up="H", down="L", right="H"),  # ┡
        0x2522: dict(up="L", down="H", right="H"),  # ┢
        0x2525: dict(up="L", down="L", left="H"),   # ┥
        0x2526: dict(up="H", down="L", left="L"),   # ┦
        0x2527: dict(up="L", down="H", left="L"),   # ┧
        0x2528: dict(up="H", down="H", left="L"),   # ┨
        0x2529: dict(up="H", down="L", left="H"),   # ┩
        0x252A: dict(up="L", down="H", left="H"),   # ┪
        0x252D: dict(left="H", right="L", down="L"),  # ┭
        0x252E: dict(left="L", right="H", down="L"),  # ┮
        0x252F: dict(left="H", right="H", down="L"),  # ┯
        0x2530: dict(left="L", right="L", down="H"),  # ┰
        0x2531: dict(left="H", right="L", down="H"),  # ┱
        0x2532: dict(left="L", right="H", down="H"),  # ┲
        0x2535: dict(left="H", right="L", up="L"),    # ┵
        0x2536: dict(left="L", right="H", up="L"),    # ┶
        0x2537: dict(left="H", right="H", up="L"),    # ┷
        0x2538: dict(left="L", right="L", up="H"),    # ┸
        0x2539: dict(left="H", right="L", up="H"),    # ┹
        0x253A: dict(left="L", right="H", up="H"),    # ┺
        0x253D: dict(left="H", right="L", up="L", down="L"),  # ┽
        0x253E: dict(left="L", right="H", up="L", down="L"),  # ┾
        0x253F: dict(left="H", right="H", up="L", down="L"),  # ┿
        0x2540: dict(left="L", right="L", up="H", down="L"),  # ╀
        0x2541: dict(left="L", right="L", up="L", down="H"),  # ╁
        0x2542: dict(left="L", right="L", up="H", down="H"),  # ╂
        0x2543: dict(left="H", right="L", up="H", down="L"),  # ╃
        0x2544: dict(left="L", right="H", up="H", down="L"),  # ╄
        0x2545: dict(left="H", right="L", up="L", down="H"),  # ╅
        0x2546: dict(left="L", right="H", up="L", down="H"),  # ╆
        0x2547: dict(left="H", right="H", up="H", down="L"),  # ╇
        0x2548: dict(left="H", right="H", up="L", down="H"),  # ╈
        0x2549: dict(left="H", right="L", up="H", down="H"),  # ╉
        0x254A: dict(left="L", right="H", up="H", down="H"),  # ╊
        0x2574: dict(left="L"),    # ╴
        0x2575: dict(up="L"),      # ╵
        0x2576: dict(right="L"),   # ╶
        0x2577: dict(down="L"),    # ╷
        0x2578: dict(left="H"),    # ╸
        0x2579: dict(up="H"),      # ╹
        0x257A: dict(right="H"),   # ╺
        0x257B: dict(down="H"),    # ╻
        0x257C: dict(left="L", right="H"),  # ╼
        0x257D: dict(up="L", down="H"),     # ╽
        0x257E: dict(left="H", right="L"),  # ╾
        0x257F: dict(up="H", down="L"),     # ╿
    }
    for cp, kwargs in box_spec.items():
        g[chr(cp)] = _arms(**kwargs)

    return g
