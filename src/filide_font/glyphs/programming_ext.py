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

    return g
