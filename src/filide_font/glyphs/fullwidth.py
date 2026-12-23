"""Fullwidth characters (U+3000..U+303F CJK punctuation + U+FF01..U+FF5E ASCII + currency).

All glyphs in this module live in a 2-cell (24.0 x 24.0) logical grid
and advance by 2 * ADVANCE_UNITS (1200 font units), keeping stroke width
identical to halfwidth ASCII glyphs.
"""

from ..constants import BASELINE_Y, CAP_TOP, CX
from ..geometry import carc

FW_CX = 12.0
FW_W = 24.0


def _scale_x(pls, factor=1.45, target_cx=FW_CX):
    """Expand glyph strokes horizontally around CX -> target_cx, preserving dots."""
    out = []
    for pl in pls:
        if isinstance(pl, tuple) and pl[0] == "FILL":
            pts = [(target_cx + (x - CX) * factor, y) for x, y in pl[1]]
            out.append(("FILL", pts))
        elif len(pl) == 1:
            x, y = pl[0]
            out.append([(target_cx + (x - CX) * factor, y)])
        elif len(pl) == 2 and abs(pl[0][0] - pl[1][0]) < 0.02 and abs(pl[0][1] - pl[1][1]) < 0.05:
            # Dot (keep circular — no stretching)
            x, y = pl[0]
            nx = target_cx + (x - CX) * factor
            out.append([(nx, y), (nx, pl[1][1])])
        else:
            out.append([(target_cx + (x - CX) * factor, y) for x, y in pl])
    return out


def _shift(pls, dx=0.0, dy=0.0):
    out = []
    for pl in pls:
        if isinstance(pl, tuple) and pl[0] == "FILL":
            out.append(("FILL", [(x + dx, y + dy) for x, y in pl[1]]))
        else:
            out.append([(x + dx, y + dy) for x, y in pl])
    return out


def _line_fw(y, x0=3.0, x1=21.0):
    return [[(x0, y), (x1, y)]]


def _quad(p0, p1, p2, steps=12):
    pts = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        pts.append((
            mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0],
            mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1],
        ))
    return pts


def build(base_glyphs):
    """Return dict mapping fullwidth/CJK-punct char -> polylines in 24x24 grid."""
    fw = {}

    # Ideographic Space (U+3000)
    fw["\u3000"] = []

    # CJK Symbols & Punctuation (U+3001..U+3017, U+30FB)
    fw["\u3001"] = [[(4.6, 15.0), (7.6, 18.0)]]  # 、
    fw["\u3002"] = [carc(6.4, 16.5, 2.5, 0, 360, 24)]  # 。

    # Single & Double angle brackets 〈 〉 《 》
    fw["\u3008"] = [[(17.5, 3.8), (10.5, 11.0), (17.5, 18.2)]]
    fw["\u3009"] = [[(6.5, 3.8), (13.5, 11.0), (6.5, 18.2)]]
    fw["\u300A"] = [
        [(16.2, 3.8), (9.4, 11.0), (16.2, 18.2)],
        [(20.8, 3.8), (14.0, 11.0), (20.8, 18.2)],
    ]
    fw["\u300B"] = [
        [(3.2, 3.8), (10.0, 11.0), (3.2, 18.2)],
        [(7.8, 3.8), (14.6, 11.0), (7.8, 18.2)],
    ]

    # Corner brackets 「 」 『 』
    fw["\u300C"] = [[(19.0, 3.6), (11.5, 3.6), (11.5, 18.4)]]
    fw["\u300D"] = [[(5.0, 18.4), (12.5, 18.4), (12.5, 3.6)]]
    fw["\u300E"] = [
        [(19.0, 3.6), (10.0, 3.6), (10.0, 18.4), (14.2, 18.4), (14.2, 7.6), (19.0, 7.6), (19.0, 3.6)],
    ]
    fw["\u300F"] = [
        [(5.0, 18.4), (14.0, 18.4), (14.0, 3.6), (9.8, 3.6), (9.8, 14.4), (5.0, 14.4), (5.0, 18.4)],
    ]

    # Lenticular brackets 【 】 (WenYuan silhouette: rounded outer corners + sharp inner tips + concave inner curve)
    _lr = 1.4
    _l_pts = (
        _quad((15.2, 2.5 + _lr), (15.2, 2.5), (15.2 + _lr, 2.5), 8)
        + [(21.0, 2.5)]
        + _quad((21.0, 2.5), (17.5, 6.2), (17.5, 11.5), 14)[1:]
        + _quad((17.5, 11.5), (17.5, 16.8), (21.0, 20.5), 14)[1:]
        + [(15.2 + _lr, 20.5)]
        + _quad((15.2 + _lr, 20.5), (15.2, 20.5), (15.2, 20.5 - _lr), 8)[1:]
    )
    fw["\u3010"] = [("FILL", _l_pts)]
    fw["\u3011"] = [("FILL", [(24.0 - x, y) for x, y in reversed(_l_pts)])]

    # Tortoise shell brackets 〔 〕
    fw["\u3014"] = [[(17.5, 3.6), (12.2, 5.4), (12.2, 16.6), (17.5, 18.4)]]
    fw["\u3015"] = [[(6.5, 3.6), (11.8, 5.4), (11.8, 16.6), (6.5, 18.4)]]

    # White lenticular brackets 〖 〗 (single-winding top/bottom halves for clean hollow interior matching WenYuan)
    _wt = 0.72  # uniform thin wall matching WenYuan
    _wlr_in = max(0.35, _lr - _wt)
    _wx0, _wx1 = 14.6, 21.2
    _wy0, _wym, _wy1 = 2.5, 11.5, 20.5
    _w_top = (
        [(_wx0, _wym + 0.02)]
        + _quad((_wx0, _wy0 + _lr), (_wx0, _wy0), (_wx0 + _lr, _wy0), 8)
        + [(_wx1, _wy0)]
        + _quad((_wx1, _wy0), (17.4, 6.2), (17.4, _wym + 0.02), 14)[1:]
        + [(16.68, _wym + 0.02)]
        + _quad((16.68, _wym + 0.02), (16.68, 6.45), (19.65, _wy0 + _wt), 14)[1:]
        + list(reversed(_quad((_wx0 + _wt, _wy0 + _wt + _wlr_in), (_wx0 + _wt, _wy0 + _wt), (_wx0 + _wt + _wlr_in, _wy0 + _wt), 8)))
        + [(_wx0 + _wt, _wym + 0.02)]
    )
    _w_bot = [(x, 2.0 * _wym - y) for x, y in reversed(_w_top)]
    _wl_parts = [
        ("FILL", _w_top),
        ("FILL", _w_bot),
    ]
    fw["\u3016"] = _wl_parts
    fw["\u3017"] = [("FILL", [(24.0 - x, y) for x, y in reversed(pts)]) for _, pts in _wl_parts]

    # Katakana middle dot ・ (U+30FB)
    fw["\u30FB"] = [[(12.0, 11.2), (12.0, 11.22)]]

    # Fullwidth ASCII U+FF01..U+FF5E mapped from ASCII 0x21..0x7E
    special = {
        "!": lambda: _scale_x(base_glyphs["!"], 1.0, FW_CX),
        ",": lambda: [[(6.6, 15.8), (6.6, 16.2)], _quad((6.6, 16.2), (6.6, 18.8), (4.2, 20.2), 10)],
        ".": lambda: [[(6.0, 17.2), (6.0, 17.22)]],
        ":": lambda: _scale_x(base_glyphs[":"], 1.0, FW_CX),
        ";": lambda: _scale_x(base_glyphs[";"], 1.0, FW_CX),
        "?": lambda: _scale_x(base_glyphs["?"], 1.28, FW_CX),
        "-": lambda: _line_fw(11.6, 3.0, 21.0),
        "_": lambda: _line_fw(BASELINE_Y, 2.0, 22.0),
        "+": lambda: [[(4.2, 11.6), (19.8, 11.6)], [(12.0, 5.2), (12.0, 18.0)]],
        "=": lambda: [[(3.6, 9.2), (20.4, 9.2)], [(3.6, 14.0), (20.4, 14.0)]],
        "|": lambda: [[(12.0, 2.6), (12.0, 21.4)]],
        "/": lambda: [[(18.6, 3.6), (5.4, 18.6)]],
        "\\": lambda: [[(5.4, 3.6), (18.6, 18.6)]],
        "~": lambda: _scale_x(base_glyphs["~"], 2.1, FW_CX),
        # Paired brackets sit toward inner side of the fullwidth cell
        "(": lambda: _scale_x(base_glyphs["("], 1.15, 16.0),
        ")": lambda: _scale_x(base_glyphs[")"], 1.15, 8.0),
        "[": lambda: _scale_x(base_glyphs["["], 1.15, 16.0),
        "]": lambda: _scale_x(base_glyphs["]"], 1.15, 8.0),
        "{": lambda: _scale_x(base_glyphs["{"], 1.15, 16.0),
        "}": lambda: _scale_x(base_glyphs["}"], 1.15, 8.0),
        "<": lambda: _scale_x(base_glyphs["<"], 1.4, 13.0),
        ">": lambda: _scale_x(base_glyphs[">"], 1.4, 11.0),
        "'": lambda: _scale_x(base_glyphs["'"], 1.0, 8.0),
        '"': lambda: _scale_x(base_glyphs['"'], 1.25, 8.0),
    }

    for ascii_code in range(0x21, 0x7F):
        ascii_ch = chr(ascii_code)
        fw_ch = chr(ascii_code - 0x20 + 0xFF00)
        if ascii_ch in special:
            fw[fw_ch] = special[ascii_ch]()
        elif ascii_ch in base_glyphs:
            fw[fw_ch] = _scale_x(base_glyphs[ascii_ch], 1.48, FW_CX)

    # Fullwidth currency / macron symbols (U+FFE0, U+FFE1, U+FFE3, U+FFE5)
    currency_map = [
        ("\uFFE0", "\u00A2"),  # ￠
        ("\uFFE1", "\u00A3"),  # ￡
        ("\uFFE3", "\u00AF"),  # ￣
        ("\uFFE5", "\u00A5"),  # ￥
    ]
    for fw_ch, src_ch in currency_map:
        if src_ch in base_glyphs:
            factor = 2.0 if fw_ch == "\uFFE3" else 1.45
            fw[fw_ch] = _scale_x(base_glyphs[src_ch], factor, FW_CX)

    return fw
