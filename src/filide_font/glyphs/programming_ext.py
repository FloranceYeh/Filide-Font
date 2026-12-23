"""Programming font v2.2 extensions: Braille (256), Shades (3), Mixed Box (18), Super/Subscripts (32)."""

import math


def _fill_rect(x0, y0, x1, y1):
    return ("FILL", [(x0, y0), (x1, y0), (x1, y1), (x0, y1)])


def _fill_circle(cx, cy, r, steps=10):
    return (
        "FILL",
        [
            (
                cx + r * math.cos(2.0 * math.pi * i / steps),
                cy + r * math.sin(2.0 * math.pi * i / steps),
            )
            for i in range(steps)
        ],
    )


def _scale_glyph(polylines, sx, sy, target_cx=6.0, target_yc=12.0, src_cx=6.0, src_yc=11.1):
    out = []
    for pl in polylines:
        if isinstance(pl, tuple) and len(pl) == 2 and pl[0] == "FILL":
            pts = [
                (target_cx + (x - src_cx) * sx, target_yc + (y - src_yc) * sy)
                for (x, y) in pl[1]
            ]
            out.append(("FILL", pts))
        else:
            pts = [
                (target_cx + (x - src_cx) * sx, target_yc + (y - src_yc) * sy)
                for (x, y) in pl
            ]
            out.append(pts)
    return out


def build(base_glyphs):
    """Return dict mapping v2.2 programming extension chars -> polylines / ('FILL', pts)."""
    g = {}

    # =========================================================================
    # 1. BRAILLE PATTERNS (U+2800..U+28FF, 256 glyphs)
    # Standard 2x4 dot bit positions:
    #   bit 0 (0x01): col 0, row 0    bit 3 (0x08): col 1, row 0
    #   bit 1 (0x02): col 0, row 1    bit 4 (0x10): col 1, row 1
    #   bit 2 (0x04): col 0, row 2    bit 5 (0x20): col 1, row 2
    #   bit 6 (0x40): col 0, row 3    bit 7 (0x80): col 1, row 3
    # =========================================================================
    bx = (3.6, 8.4)
    by = (5.4, 9.8, 14.2, 18.6)
    br = 1.15
    bit_pos = [
        (0, 0),  # bit 0
        (0, 1),  # bit 1
        (0, 2),  # bit 2
        (1, 0),  # bit 3
        (1, 1),  # bit 4
        (1, 2),  # bit 5
        (0, 3),  # bit 6
        (1, 3),  # bit 7
    ]
    for code in range(256):
        ch = chr(0x2800 + code)
        if code == 0:
            g[ch] = []
            continue
        items = []
        for bit, (col, row) in enumerate(bit_pos):
            if code & (1 << bit):
                items.append(_fill_circle(bx[col], by[row], br, steps=10))
        g[ch] = items

    # =========================================================================
    # 2. BLOCK SHADE ELEMENTS (U+2591..U+2593, 3 glyphs)
    # Seamless 4x8 checkerboard / staggered fill inside cell 0..12 x 0..24
    # =========================================================================
    sw, sh = 3.0, 3.0  # 4 cols x 8 rows
    # ░ U+2591 Light shade (25%)
    g["\u2591"] = [
        _fill_rect(c * sw, r * sh, (c + 1) * sw, (r + 1) * sh)
        for r in range(8)
        for c in range(4)
        if (r % 2 == 0 and c % 2 == (r // 2) % 2)
    ]
    # ▒ U+2592 Medium shade (50% checkerboard)
    g["\u2592"] = [
        _fill_rect(c * sw, r * sh, (c + 1) * sw, (r + 1) * sh)
        for r in range(8)
        for c in range(4)
        if (r + c) % 2 == 0
    ]
    # ▓ U+2593 Dark shade (75%, inverse of light shade)
    g["\u2593"] = [
        _fill_rect(c * sw, r * sh, (c + 1) * sw, (r + 1) * sh)
        for r in range(8)
        for c in range(4)
        if not (r % 2 == 0 and c % 2 == (r // 2) % 2)
    ]

    # =========================================================================
    # 3. MIXED SINGLE/DOUBLE BOX DRAWING (U+2552..U+256B, 18 glyphs)
    # Exact match to symbols_ext.py: x in 0..12, y in 0..24, d = 1.6
    # =========================================================================
    d = 1.6
    cx, cy = 6.0, 12.0
    # Corners: single vertical + double horizontal
    g["\u2552"] = [[(cx, 24.0), (cx, cy - d), (12.0, cy - d)], [(cx, cy + d), (12.0, cy + d)]]  # ╒
    g["\u2555"] = [[(cx, 24.0), (cx, cy - d), (0.0, cy - d)], [(cx, cy + d), (0.0, cy + d)]]    # ╕
    g["\u2558"] = [[(cx, 0.0), (cx, cy + d), (12.0, cy + d)], [(cx, cy - d), (12.0, cy - d)]]   # ╘
    g["\u255b"] = [[(cx, 0.0), (cx, cy + d), (0.0, cy + d)], [(cx, cy - d), (0.0, cy - d)]]     # ╛
    # Corners: double vertical + single horizontal
    g["\u2553"] = [[(cx - d, 24.0), (cx - d, cy), (12.0, cy)], [(cx + d, 24.0), (cx + d, cy)]]  # ╓
    g["\u2556"] = [[(cx + d, 24.0), (cx + d, cy), (0.0, cy)], [(cx - d, 24.0), (cx - d, cy)]]    # ╖
    g["\u2559"] = [[(cx - d, 0.0), (cx - d, cy), (12.0, cy)], [(cx + d, 0.0), (cx + d, cy)]]    # ╙
    g["\u255c"] = [[(cx + d, 0.0), (cx + d, cy), (0.0, cy)], [(cx - d, 0.0), (cx - d, cy)]]      # ╜
    # T-junctions: single vertical + double horizontal
    g["\u255e"] = [[(cx, 0.0), (cx, 24.0)], [(cx, cy - d), (12.0, cy - d)], [(cx, cy + d), (12.0, cy + d)]]  # ╞
    g["\u2561"] = [[(cx, 0.0), (cx, 24.0)], [(0.0, cy - d), (cx, cy - d)], [(0.0, cy + d), (cx, cy + d)]]    # ╡
    # T-junctions: double vertical + single horizontal
    g["\u255f"] = [[(cx - d, 0.0), (cx - d, 24.0)], [(cx + d, 0.0), (cx + d, 24.0)], [(cx + d, cy), (12.0, cy)]]  # ╟
    g["\u2562"] = [[(cx - d, 0.0), (cx - d, 24.0)], [(cx + d, 0.0), (cx + d, 24.0)], [(0.0, cy), (cx - d, cy)]]    # ╢
    # T-junctions: double horizontal + single vertical
    g["\u2564"] = [[(0.0, cy - d), (12.0, cy - d)], [(0.0, cy + d), (12.0, cy + d)], [(cx, cy + d), (cx, 24.0)]]  # ╤
    g["\u2567"] = [[(0.0, cy - d), (12.0, cy - d)], [(0.0, cy + d), (12.0, cy + d)], [(cx, 0.0), (cx, cy - d)]]    # ╧
    # T-junctions: single horizontal + double vertical
    g["\u2565"] = [[(0.0, cy), (12.0, cy)], [(cx - d, cy), (cx - d, 24.0)], [(cx + d, cy), (cx + d, 24.0)]]  # ╥
    g["\u2568"] = [[(0.0, cy), (12.0, cy)], [(cx - d, 0.0), (cx - d, cy)], [(cx + d, 0.0), (cx + d, cy)]]    # ╨
    # Crosses
    g["\u256a"] = [[(0.0, cy - d), (12.0, cy - d)], [(0.0, cy + d), (12.0, cy + d)], [(cx, 0.0), (cx, 24.0)]]  # ╪
    g["\u256b"] = [[(0.0, cy), (12.0, cy)], [(cx - d, 0.0), (cx - d, 24.0)], [(cx + d, 0.0), (cx + d, 24.0)]]  # ╫

    # =========================================================================
    # 4. SUPERSCRIPTS (17 glyphs) & SUBSCRIPTS (15 glyphs)
    # Scaled from base Filide glyphs for exact rounded stroke harmony
    # =========================================================================
    sup_map = {
        "\u2070": "0",
        "\u00b9": "1",
        "\u00b2": "2",
        "\u00b3": "3",
        "\u2074": "4",
        "\u2075": "5",
        "\u2076": "6",
        "\u2077": "7",
        "\u2078": "8",
        "\u2079": "9",
        "\u207a": "+",
        "\u207b": "-",
        "\u207c": "=",
        "\u207d": "(",
        "\u207e": ")",
        "\u207f": "n",
        "\u2071": "i",
    }
    sub_map = {
        "\u2080": "0",
        "\u2081": "1",
        "\u2082": "2",
        "\u2083": "3",
        "\u2084": "4",
        "\u2085": "5",
        "\u2086": "6",
        "\u2087": "7",
        "\u2088": "8",
        "\u2089": "9",
        "\u208a": "+",
        "\u208b": "-",
        "\u208c": "=",
        "\u208d": "(",
        "\u208e": ")",
    }
    for sup_ch, base_ch in sup_map.items():
        if base_ch in base_glyphs:
            g[sup_ch] = _scale_glyph(base_glyphs[base_ch], 0.56, 0.56, target_cx=6.0, target_yc=7.6, src_cx=6.0, src_yc=11.1)
    for sub_ch, base_ch in sub_map.items():
        if base_ch in base_glyphs:
            g[sub_ch] = _scale_glyph(base_glyphs[base_ch], 0.56, 0.56, target_cx=6.0, target_yc=17.4, src_cx=6.0, src_yc=11.1)

    # =========================================================================
    # 5. POWERLINE EXTRA SEPARATORS (U+E0B4, E0B6, E0B8, E0BA, E0BC, E0BE, 6)
    # Full cell height y:0..24, x:0..12 matching U+E0B0/E0B2
    # =========================================================================
    def _arc(acx, acy, ar, a0, a1, steps=18):
        return [
            (
                acx + ar * math.cos(math.radians(a0 + (a1 - a0) * i / steps)),
                acy + ar * math.sin(math.radians(a0 + (a1 - a0) * i / steps)),
            )
            for i in range(steps + 1)
        ]

    # U+E0B4  Right half-circle
    g["\ue0b4"] = [("FILL", [(0.0, 0.0)] + _arc(0.0, 12.0, 12.0, -90, 90, 20) + [(0.0, 24.0)])]
    # U+E0B6  Left half-circle
    g["\ue0b6"] = [("FILL", [(12.0, 24.0)] + _arc(12.0, 12.0, 12.0, 90, 270, 20) + [(12.0, 0.0)])]
    # U+E0B8  Lower-left triangle
    g["\ue0b8"] = [("FILL", [(0.0, 0.0), (12.0, 24.0), (0.0, 24.0)])]
    # U+E0BA  Lower-right triangle
    g["\ue0ba"] = [("FILL", [(12.0, 0.0), (12.0, 24.0), (0.0, 24.0)])]
    # U+E0BC  Upper-left triangle
    g["\ue0bc"] = [("FILL", [(0.0, 0.0), (12.0, 0.0), (0.0, 24.0)])]
    # U+E0BE  Upper-right triangle
    g["\ue0be"] = [("FILL", [(0.0, 0.0), (12.0, 0.0), (12.0, 24.0)])]

    # =========================================================================
    # 6. GEOMETRIC SHAPES & UI POINTERS (18 glyphs)
    # Centered on (cx=6.0, ym=12.2)
    # =========================================================================
    ym = 12.2
    _tri_u = [(6.0, 7.2), (10.6, 16.2), (1.4, 16.2)]
    _tri_d = [(1.4, 8.2), (10.6, 8.2), (6.0, 17.2)]
    _dia = [(6.0, 6.8), (10.8, ym), (6.0, 17.6), (1.2, ym)]
    _ptr_r = [(3.4, 8.2), (9.0, ym), (3.4, 16.2)]
    _ptr_l = [(8.6, 8.2), (3.0, ym), (8.6, 16.2)]
    _ptr_d = [(2.4, 9.6), (9.6, 9.6), (6.0, 15.6)]

    g["▲"] = [("FILL", _tri_u)]
    g["△"] = [_tri_u + [_tri_u[0]]]
    g["▼"] = [("FILL", _tri_d)]
    g["▽"] = [_tri_d + [_tri_d[0]]]
    g["◆"] = [("FILL", _dia)]
    g["◇"] = [_dia + [_dia[0]]]
    g["○"] = [_arc(6.0, ym, 4.4, 0, 360, 28)]
    g["●"] = [_fill_circle(6.0, ym, 4.4, steps=24)]
    g["◎"] = [_arc(6.0, ym, 4.4, 0, 360, 28), _arc(6.0, ym, 2.0, 0, 360, 20)]
    g["◉"] = [_arc(6.0, ym, 4.4, 0, 360, 28), _fill_circle(6.0, ym, 2.1, steps=18)]
    g["▪"] = [_fill_rect(3.4, 9.6, 8.6, 14.8)]
    g["▫"] = [[(3.4, 9.6), (8.6, 9.6), (8.6, 14.8), (3.4, 14.8), (3.4, 9.6)]]
    g["▸"] = [("FILL", _ptr_r)]
    g["▹"] = [_ptr_r + [_ptr_r[0]]]
    g["▾"] = [("FILL", _ptr_d)]
    g["▿"] = [_ptr_d + [_ptr_d[0]]]
    g["◂"] = [("FILL", _ptr_l)]
    g["◃"] = [_ptr_l + [_ptr_l[0]]]
    def _round_poly(pts, r=0.95, steps=6):
        import math
        out = []
        n = len(pts)
        for i in range(n):
            p_prev = pts[(i - 1) % n]
            p_cur = pts[i]
            p_next = pts[(i + 1) % n]
            v1 = (p_prev[0] - p_cur[0], p_prev[1] - p_cur[1])
            v2 = (p_next[0] - p_cur[0], p_next[1] - p_cur[1])
            l1 = math.hypot(*v1)
            l2 = math.hypot(*v2)
            d = min(r, l1 * 0.4, l2 * 0.4)
            a = (p_cur[0] + v1[0] / l1 * d, p_cur[1] + v1[1] / l1 * d)
            b = (p_cur[0] + v2[0] / l2 * d, p_cur[1] + v2[1] / l2 * d)
            for s in range(steps + 1):
                t = s / float(steps)
                u = 1.0 - t
                out.append((
                    u * u * a[0] + 2 * u * t * p_cur[0] + t * t * b[0],
                    u * u * a[1] + 2 * u * t * p_cur[1] + t * t * b[1],
                ))
        return out

    _tri_r = [(2.2, 7.2), (10.4, ym), (2.2, 17.2)]
    _tri_l = [(9.8, 7.2), (1.6, ym), (9.8, 17.2)]
    g["▶"] = [("FILL", _round_poly(_tri_r, r=1.05, steps=7))]
    g["▷"] = [_tri_r + [_tri_r[0]]]
    g["◀"] = [("FILL", _round_poly(_tri_l, r=1.05, steps=7))]
    g["◁"] = [_tri_l + [_tri_l[0]]]

    # =========================================================================
    # 7. REMAINING GREEK LETTERS (14 glyphs)
    # Matching Filide rounded x-height (9..18), cap-height (4.2..18), descender (22)
    # =========================================================================
    def _bez(p0, p1, p2, p3, steps=18):
        return [
            (
                (1 - t) ** 3 * p0[0] + 3 * (1 - t) ** 2 * t * p1[0] + 3 * (1 - t) * t ** 2 * p2[0] + t ** 3 * p3[0],
                (1 - t) ** 3 * p0[1] + 3 * (1 - t) ** 2 * t * p1[1] + 3 * (1 - t) * t ** 2 * p2[1] + t ** 3 * p3[1],
            )
            for t in [i / steps for i in range(steps + 1)]
        ]

    # ζ zeta (smooth flowing cubic Bezier curves)
    g["ζ"] = [
        _bez((3.2, 6.2), (3.8, 4.4), (5.8, 6.2), (8.6, 5.2), 16)
        + _bez((8.6, 5.2), (4.6, 8.6), (2.4, 13.6), (4.6, 16.8), 20)
        + _bez((4.6, 16.8), (6.0, 18.6), (9.0, 17.2), (8.6, 20.0), 16)
        + _bez((8.6, 20.0), (8.4, 21.4), (7.2, 22.0), (6.0, 21.8), 10),
    ]
    # η eta (n with right descender)
    g["η"] = [
        [(2.6, 18.0), (2.6, 9.0)],
        [(2.6, 12.2)] + _arc(5.8, 12.2, 3.2, 180, 360, 16) + [(9.0, 22.0)],
    ]
    # ι iota
    g["ι"] = [
        [(5.2, 9.0), (5.2, 16.0)] + _arc(7.2, 16.0, 2.0, 180, 30, 12),
    ]
    # κ kappa
    g["κ"] = [
        [(2.8, 9.0), (2.8, 18.0)],
        [(9.0, 9.0), (2.8, 13.6), (9.2, 18.0)],
    ]
    # ν nu
    g["ν"] = [
        [(2.4, 9.0), (4.8, 18.0), (8.2, 13.4)] + _arc(7.8, 11.2, 1.8, 40, -140, 10),
    ]
    # ξ xi (smooth flowing cubic Bezier curves)
    g["ξ"] = [
        _bez((3.2, 5.6), (4.4, 4.2), (6.8, 5.6), (8.6, 4.8), 14),
        _bez((6.2, 5.2), (3.2, 6.8), (3.6, 10.6), (6.8, 10.6), 16)
        + _bez((6.8, 10.6), (2.6, 11.4), (2.6, 16.8), (6.2, 17.6), 18)
        + _bez((6.2, 17.6), (8.6, 18.0), (9.0, 20.6), (7.2, 21.6), 14)
        + _bez((7.2, 21.6), (6.4, 22.0), (5.8, 22.0), (5.4, 21.8), 8),
    ]
    # ο omicron (copied from 'o')
    g["ο"] = [list(pl) for pl in base_glyphs["o"]]
    # υ upsilon (right terminal gently tucked inward matching ω)
    g["υ"] = [
        [(2.4, 9.2), (2.4, 14.4)]
        + _arc(6.0, 14.4, 3.6, 180, 0, 18)
        + _bez((9.6, 14.4), (9.8, 12.6), (9.4, 10.6), (8.2, 9.2), 14),
    ]
    # χ chi (curved calligraphic terminals on main diagonal)
    g["χ"] = [
        _bez((2.0, 10.6), (2.0, 8.8), (3.8, 8.6), (4.6, 10.4), 12)
        + _bez((4.6, 10.4), (5.8, 13.4), (6.6, 17.6), (7.6, 20.4), 16)
        + _bez((7.6, 20.4), (8.2, 22.0), (10.0, 22.0), (10.0, 20.4), 12),
        [(9.6, 9.2), (2.4, 21.8)],
    ]
    # ψ psi (center stem taller than side arms)
    g["ψ"] = [
        [(6.0, 6.0), (6.0, 22.0)],
        [(2.2, 9.4), (2.2, 13.6)] + _arc(6.0, 13.6, 3.8, 180, 0, 18) + [(9.8, 9.4)],
    ]
    # Γ Gamma
    g["Γ"] = [
        [(2.8, 18.0), (2.8, 4.2), (9.4, 4.2)],
    ]
    # Ξ Xi
    g["Ξ"] = [
        [(2.2, 4.2), (9.8, 4.2)],
        [(3.2, 11.1), (8.8, 11.1)],
        [(2.2, 18.0), (9.8, 18.0)],
    ]
    # Υ Upsilon
    g["Υ"] = [
        [(2.0, 4.2), (2.0, 7.6)] + _arc(6.0, 7.6, 4.0, 180, 0, 18) + [(10.0, 4.2)],
        [(6.0, 11.6), (6.0, 18.0)],
    ]
    # Ψ Psi
    g["Ψ"] = [
        [(6.0, 4.2), (6.0, 18.0)],
        [(1.8, 4.8), (1.8, 9.4)] + _arc(6.0, 9.4, 4.2, 180, 0, 18) + [(10.2, 4.8)],
    ]

    return g
