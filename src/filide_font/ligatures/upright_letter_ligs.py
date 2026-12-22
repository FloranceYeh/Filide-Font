"""Upright (non-cursive) letter ligatures and infinite t/f crossbar tiles.

Used by Regular builds (and by Italic builds when ss03 switches cursive
letters back to upright-oblique style while letter ligatures remain enabled).
All stems are copied verbatim from letters_lower.build().
"""

from ..glyphs import letters_lower


def _cubic(p0, p1, p2, p3, steps=18):
    pts = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        pts.append((
            mt**3 * p0[0] + 3 * mt**2 * t * p1[0] + 3 * mt * t**2 * p2[0] + t**3 * p3[0],
            mt**3 * p0[1] + 3 * mt**2 * t * p1[1] + 3 * mt * t**2 * p2[1] + t**3 * p3[1],
        ))
    return pts


def _shift(stroke, ox):
    return [(x + ox, y) for x, y in stroke]


def build_upright_letter_ligatures():
    """Return dict mapping sequence -> polylines in 12*len x 24 logical grid."""
    low = letters_lower.build()
    f_stem = list(low["f"][0])
    t_stem = list(low["t"][0])
    i_stem = list(low["i"][1])

    # Top arch connecting upright f stem (x=5.2, y=6.2) over to upright i stem (x=16.6, y=9.4)
    # Remove the i dot and keep upright i body verbatim at ox=12.0.
    fi_arch = (
        _cubic((5.2, 6.2), (5.2, 3.6), (16.6, 3.0), (16.6, 9.4), 22)
        + _shift(i_stem[1:], 12.0)
    )
    f_straight_up = [(5.2, 18.0), (5.2, 6.2)]

    return {
        "ff": [
            _shift(f_stem, 0.0),
            _shift(f_stem, 12.0),
            [(2.6, 9.2), (20.8, 9.2)],
        ],
        "ft": [
            _shift(f_stem, 0.0),
            _shift(t_stem, 12.0),
            [(2.6, 9.2), (20.8, 9.2)],
        ],
        "tf": [
            _shift(t_stem, 0.0),
            _shift(f_stem, 12.0),
            [(2.6, 9.2), (20.8, 9.2)],
        ],
        "tt": [
            _shift(t_stem, 0.0),
            _shift(t_stem, 12.0),
            [(2.6, 9.2), (20.8, 9.2)],
        ],
        "fi": [
            f_straight_up + fi_arch[1:],
            [(2.6, 9.2), (8.8, 9.2)],
        ],
        "ffi": [
            _shift(f_stem, 0.0),
            _shift(f_straight_up + fi_arch[1:], 12.0),
            [(2.6, 9.2), (20.8, 9.2)],
        ],
    }


def build_upright_tf_chain_tiles():
    """Return 6 width-1 upright t/f infinite interleaving crossbar tiles."""
    low = letters_lower.build()
    f_stem = list(low["f"][0])
    t_stem = list(low["t"][0])
    y = 9.2
    return {
        "liga_up_t_tf_start": (1, [t_stem, [(2.6, y), (12.0, y)]]),
        "liga_up_f_tf_start": (1, [f_stem, [(2.6, y), (12.0, y)]]),
        "liga_up_t_tf_mid":   (1, [t_stem, [(0.0, y), (12.0, y)]]),
        "liga_up_f_tf_mid":   (1, [f_stem, [(0.0, y), (12.0, y)]]),
        "liga_up_t_tf_end":   (1, [t_stem, [(0.0, y), (8.8, y)]]),
        "liga_up_f_tf_end":   (1, [f_stem, [(0.0, y), (8.8, y)]]),
    }
