"""Handwriting / cursive-style typographic ligatures for Italic builds.

Strict construction rule:
- Every preceding letter's body is copied VERBATIM from its standalone glyph
  (zero shifting, zero shrinking).
- Every second letter 'l' sits verbatim at exact ox = 12.0 (entering at
  (13.5, 15.2) with gentle tangent (+4.0, -2.4)).
- Only the preceding letter's rightmost baseline hook is extended smoothly
  rightward along y = 18.0 into 'l'.
"""

import math
from ..constants import BASELINE_Y, CAP_TOP, CX
from ..geometry import carc
from ..glyphs.italic_cursive import build_italic_cursive
from ..glyphs import letters_lower, letters_upper


def _quad(p0, p1, p2, steps=16):
    pts = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        pts.append((
            mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0],
            mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1],
        ))
    return pts


def _cubic(p0, p1, p2, p3, steps=20):
    pts = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        pts.append((
            mt**3 * p0[0] + 3 * mt**2 * t * p1[0] + 3 * mt * t**2 * p2[0] + t**3 * p3[0],
            mt**3 * p0[1] + 3 * mt**2 * t * p1[1] + 3 * mt * t**2 * p2[1] + t**3 * p3[1],
        ))
    return pts


def _f_stem(ox):
    """Cursive descender 'f' stem shifted by ox (descender grounded at y=22.0)."""
    return (
        carc(ox + 7.5, 6.2, 2.2, 330, 180, 16)
        + [(ox + 5.3, 19.8)]
        + carc(ox + 3.1, 19.8, 2.2, 0, 155, 16)
    )


def _l_core_loop(ox):
    """Top loop and downstroke of cursive 'l' shifted by ox (enters low at (ox+1.5, 16.9))."""
    return (
        _cubic((ox + 1.5, 16.9), (ox + 5.7, 14.7), (ox + 8.6, 8.6), (ox + 8.2, 4.9), 20)
        + _cubic((ox + 8.2, 4.9), (ox + 8.0, 3.4), (ox + 5.4, 3.4), (ox + 4.9, 5.4), 14)
        + _cubic((ox + 4.9, 5.4), (ox + 4.3, 8.0), (ox + 4.2, 12.2), (ox + 4.3, 15.4), 16)
    )


def _l_full(ox):
    """Full standalone cursive 'l' shifted by ox (baseline-grounded exit)."""
    return (
        _l_core_loop(ox)
        + _cubic((ox + 4.3, 15.4), (ox + 4.4, 18.83), (ox + 7.6, 18.83), (ox + 10.0, 15.4), 14)
    )


def _extend_from_baseline(x_start, ox=12.0, steps=20):
    """Smooth rightward extension from exact (x_start, 18.0) into 'l' at ox=12.0.

    - Leaves (x_start, 18.0) purely horizontal right (+1, 0).
    - Enters _l_core_loop(ox) at (ox+1.5, 15.2) along tangent (+4.0, -2.4).
    - Short incoming handle avoids any upward bulge/hump.
    """
    B = BASELINE_Y
    p_start = (x_start, B)
    p_join = (ox + 1.5, 16.9)
    span = p_join[0] - x_start
    if span <= 0.6:
        return [p_start, p_join]
    p_ctrl1 = (x_start + span * 0.46, B)
    tlen = math.hypot(4.2, 2.2)
    ux, uy = 4.2 / tlen, -2.2 / tlen
    k = min(span * 0.30, 2.2)
    p_ctrl2 = (p_join[0] - ux * k, p_join[1] - uy * k)
    return _cubic(p_start, p_ctrl1, p_ctrl2, p_join, steps)


def _t_stem(ox):
    """Cursive 't' stem with baseline-grounded exit curve."""
    return (
        [(ox + 5.0, 5.1), (ox + 5.0, 15.6)]
        + _cubic((ox + 5.0, 15.6), (ox + 5.0, 18.45), (ox + 6.9, 18.45), (ox + 8.8, 16.8), 14)
    )


def _join_verbatim_hook(first_strokes, stroke_idx, cut_y_or_count, x_base_end, ox=12.0):
    """Copy a standalone glyph verbatim, trim ONLY its final exit hook, and extend to 'l'."""
    out = [list(s) for s in first_strokes]
    s = out[stroke_idx]
    kept = s[:cut_y_or_count]
    tail = _extend_from_baseline(x_base_end, ox=ox)
    if kept:
        # Smooth tiny tangent join if kept ends slightly above baseline
        lx, ly = kept[-1]
        if abs(ly - BASELINE_Y) > 0.02:
            kept = kept + _quad((lx, ly), (lx, BASELINE_Y), (x_base_end, BASELINE_Y), 10)[1:]
        out[stroke_idx] = kept + tail[1:] + _l_full(ox)[1:]
    return out


def build_italic_cursive_ligatures():
    """Return dict mapping sequence -> polylines in 12*len x 24 logical grid."""
    ligs = {}
    B = BASELINE_Y  # 18.0
    C = CAP_TOP     # 4.0

    cur = build_italic_cursive()
    low = letters_lower.build()
    upp = letters_upper.build()

    # --- Crossbar & arch ligatures (unchanged) ---

    ligs["ff"] = [
        _f_stem(0.0),
        _f_stem(12.0),
        [(2.6, 9.2), (20.8, 9.2)],
    ]

    ligs["fi"] = [
        carc(7.5, 6.2, 2.2, 265, 180, 12)
        + [(5.3, 19.8)]
        + carc(3.1, 19.8, 2.2, 0, 155, 16),
        _cubic((7.0, 4.0), (12.8, 3.2), (17.5, 5.0), (17.5, 9.6), 18)
        + [(17.5, 15.6)]
        + _cubic((17.5, 15.6), (17.5, 18.45), (19.1, 18.45), (20.8, 16.8), 14),
        [(2.6, 9.2), (9.2, 9.2)],
    ]

    ligs["ffi"] = [
        _f_stem(0.0),
        carc(19.5, 6.2, 2.2, 265, 180, 12)
        + [(17.3, 19.8)]
        + carc(15.1, 19.8, 2.2, 0, 155, 16),
        _cubic((19.0, 4.0), (24.8, 3.2), (29.5, 5.0), (29.5, 9.6), 18)
        + [(29.5, 15.6)]
        + _cubic((29.5, 15.6), (29.5, 18.45), (31.1, 18.45), (32.8, 16.8), 14),
        [(2.6, 9.2), (21.2, 9.2)],
    ]

    ligs["ft"] = [
        _f_stem(0.0),
        _t_stem(12.0),
        [(2.6, 9.2), (20.8, 9.2)],
    ]

    ligs["tt"] = [
        _t_stem(0.0),
        _t_stem(12.0),
        [(2.7, 9.2), (20.8, 9.2)],
    ]

    # --- Verbatim-body + extended-rightmost-hook *l ligatures ---
    # Every first letter keeps its exact standalone strokes untouched; only
    # its rightmost baseline exit hook extends smoothly rightward to l (ox=12.0).

    # C, c, e: exact standalone bottom arc stops at (6.0, 18.0) -> extend rightward
    ligs["Cl"] = [
        carc(6.0, 7.6, 3.6, 325, 180, 20)
        + carc(6.0, 14.4, 3.6, 180, 90, 14)
        + _extend_from_baseline(6.0, ox=12.0)[1:]
        + _l_full(12.0)[1:],
    ]

    ligs["cl"] = [
        carc(CX, 12.5, 3.5, 330, 180, 20)
        + carc(CX, 14.5, 3.5, 180, 90, 14)
        + _extend_from_baseline(CX, ox=12.0)[1:]
        + _l_full(12.0)[1:],
    ]

    ligs["el"] = [
        [(CX - 3.5, 13.1), (CX + 3.5, 13.1)]
        + carc(CX, 12.5, 3.5, 0, -180, 22)
        + carc(CX, 14.5, 3.5, 180, 90, 14)
        + _extend_from_baseline(CX, ox=12.0)[1:]
        + _l_full(12.0)[1:],
    ]

    # a, d, h, m, n, u: keep exact standalone body + exact standalone hook ending
    # at y=18.0, then extend horizontally rightward directly into 'l' (ox=12.0)
    ligs["al"] = [
        list(cur["a"][0]),
        list(cur["a"][1]) + _extend_from_baseline(cur["a"][1][-1][0], ox=12.0)[1:] + _l_full(12.0)[1:],
    ]

    ligs["dl"] = [
        list(cur["d"][0]),
        list(cur["d"][1]) + _extend_from_baseline(cur["d"][1][-1][0], ox=12.0)[1:] + _l_full(12.0)[1:],
    ]

    ligs["hl"] = [
        list(cur["h"][0]),
        list(cur["h"][1]) + _extend_from_baseline(cur["h"][1][-1][0], ox=12.0)[1:] + _l_full(12.0)[1:],
    ]

    ligs["ml"] = [
        list(cur["m"][0]),
        list(cur["m"][1]),
        list(cur["m"][2]) + _extend_from_baseline(cur["m"][2][-1][0], ox=12.0)[1:] + _l_full(12.0)[1:],
    ]

    ligs["nl"] = [
        list(cur["n"][0]),
        list(cur["n"][1]) + _extend_from_baseline(cur["n"][1][-1][0], ox=12.0)[1:] + _l_full(12.0)[1:],
    ]

    ligs["ul"] = [
        list(cur["u"][0]) + _extend_from_baseline(cur["u"][0][-1][0], ox=12.0)[1:] + _l_full(12.0)[1:],
    ]

    # i, t, l: keep exact body through baseline y=18.0 bottom (replace upward tail flick)
    def _cut_at_lowest(stroke):
        idx = max(range(len(stroke)), key=lambda i: stroke[i][1])
        return list(stroke[: idx + 1])

    i_kept = _cut_at_lowest(cur["i"][1])
    ligs["il"] = [
        list(cur["i"][0]),
        i_kept + _extend_from_baseline(i_kept[-1][0], ox=12.0)[1:] + _l_full(12.0)[1:],
    ]

    t_kept = _cut_at_lowest(cur["t"][0])
    ligs["tl"] = [
        t_kept + _extend_from_baseline(t_kept[-1][0], ox=12.0)[1:] + _l_full(12.0)[1:],
        list(cur["t"][1]),
    ]

    l_kept = _cut_at_lowest(cur["l"][0])
    ligs["ll"] = [
        l_kept + _extend_from_baseline(l_kept[-1][0], ox=12.0)[1:] + _l_full(12.0)[1:],
    ]

    # k: keep exact ascender, upper bow, and kick through baseline y=18.0
    k_kept = _cut_at_lowest(cur["k"][2])
    ligs["kl"] = [
        list(cur["k"][0]),
        list(cur["k"][1]),
        k_kept + _extend_from_baseline(k_kept[-1][0], ox=12.0)[1:] + _l_full(12.0)[1:],
    ]

    # x: keep exact main diagonal through baseline hook (ends exact y=18.0) + exact cross stroke
    ligs["xl"] = [
        list(cur["x"][0]) + _extend_from_baseline(cur["x"][0][-1][0], ox=12.0)[1:] + _l_full(12.0)[1:],
        list(cur["x"][1]),
    ]

    return ligs
