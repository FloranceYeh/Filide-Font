"""Handwriting / cursive-style typographic ligatures for Italic builds.

Every ligature follows natural continuous handwriting stroke order with
baseline-kissing (y = 18.0) G1-smooth joins (zero kinks or elbows) and
strictly horizontal crossbars at y = 9.2.
"""

import math
from ..constants import BASELINE_Y, CAP_TOP, CX
from ..geometry import carc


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
    """Cursive descender 'f' stem shifted by ox."""
    return (
        carc(ox + 7.5, 6.2, 2.2, 330, 180, 16)
        + [(ox + 5.3, 19.6)]
        + carc(ox + 3.1, 19.6, 2.2, 0, 155, 16)
    )


def _l_core_loop(ox):
    """Top loop and downstroke of cursive 'l' shifted by ox (enters low at (ox+1.5, 15.2)).

    Entry tangent vector is (+4.0, -2.4), gentle slope -0.60.
    """
    return (
        _cubic((ox + 1.5, 15.2), (ox + 5.5, 12.8), (ox + 8.5, 8.2), (ox + 8.2, 4.9), 18)
        + _cubic((ox + 8.2, 4.9), (ox + 8.0, 3.4), (ox + 5.4, 3.4), (ox + 4.9, 5.4), 14)
        + _cubic((ox + 4.9, 5.4), (ox + 4.3, 8.0), (ox + 4.2, 12.2), (ox + 4.3, 15.4), 16)
    )


def _l_full(ox):
    """Full single-stroke cursive 'l' with left entry and right baseline exit."""
    return (
        _l_core_loop(ox)
        + _cubic((ox + 4.3, 15.4), (ox + 4.4, BASELINE_Y + 0.1), (ox + 7.6, BASELINE_Y + 0.2), (ox + 10.0, 15.4), 14)
    )


def _stem_to_baseline(x, r=2.0, steps=12):
    """Round a vertical downstroke flush onto baseline y=18.0 pointing purely right."""
    B = BASELINE_Y
    return _quad((x, B - r), (x, B), (x + r, B), steps)


def _baseline_hook_to_l(x_start, ox=12.0, steps=20):
    """Wide-span generous hook anchored flush on baseline y=18.0 into cursive 'l'.

    Used when horizontal room permits exact collinear entry (+4.0, -2.4):
    Cl, cl, el, ll, il, tl.
    """
    B = BASELINE_Y
    p_start = (x_start, B)
    p_join = (ox + 1.5, 15.2)
    span = p_join[0] - x_start
    p_ctrl1 = (x_start + span * 0.52, B)
    tlen = math.hypot(4.0, 2.4)
    ux, uy = 4.0 / tlen, -2.4 / tlen
    k = min(span * 0.30, 2.2)
    p_ctrl2 = (p_join[0] - ux * k, p_join[1] - uy * k)
    return _cubic(p_start, p_ctrl1, p_ctrl2, p_join, steps)


def _smooth_to_l(p_start, p_dir, ox=12.0, steps=22):
    """Single concave-up U-turn from stem/diagonal kissing exact baseline y=18.0 into 'l'.

    Used for tight-span right-stem/diagonal letters (al, dl, hl, kl, ml, nl, ul, xl)
    to eliminate the S-bend elbow caused by forcing a flat horizontal segment in a
    narrow horizontal gap.
    """
    p_join = (ox + 1.5, 15.2)
    span = p_join[0] - p_start[0]
    k = max(1.6, span * 0.45)
    p_ctrl2 = (p_join[0] - 0.72 * k, p_join[1] + 0.69 * k)
    lo, hi = 0.5, 8.0
    for _ in range(30):
        mid = 0.5 * (lo + hi)
        p1 = (p_start[0] + mid * p_dir[0], p_start[1] + mid * p_dir[1])
        pts = _cubic(p_start, p1, p_ctrl2, p_join, 40)
        if max(y for _, y in pts) < BASELINE_Y:
            lo = mid
        else:
            hi = mid
    s = 0.5 * (lo + hi)
    p_ctrl1 = (p_start[0] + s * p_dir[0], p_start[1] + s * p_dir[1])
    return _cubic(p_start, p_ctrl1, p_ctrl2, p_join, steps)


def _t_stem(ox):
    """Cursive 't' stem with soft baseline exit curve."""
    return (
        [(ox + 5.0, 5.1), (ox + 5.0, 15.6)]
        + _quad((ox + 5.0, 15.6), (ox + 5.0, BASELINE_Y), (ox + 8.7, 16.9), 12)
    )


def _bowl(cx, top_y=12.6, bot_y=14.8, r=3.2):
    return (
        carc(cx, top_y, r, 180, 360, 20)
        + carc(cx, bot_y, r, 0, 180, 20)
        + [(cx - r, top_y)]
    )


def build_italic_cursive_ligatures():
    """Return dict mapping sequence -> polylines in 12*len x 24 logical grid."""
    ligs = {}
    B = BASELINE_Y  # 18.0
    C = CAP_TOP     # 4.0

    # --- Crossbar & arch ligatures ---

    # ff: two cursive 'f' stems tied by one continuous flat crossbar (y=9.2)
    ligs["ff"] = [
        _f_stem(0.0),
        _f_stem(12.0),
        [(2.6, 9.2), (20.8, 9.2)],
    ]

    # fi: 'f' top arch sweeps cleanly over into dotless 'i'
    ligs["fi"] = [
        carc(7.5, 6.2, 2.2, 265, 180, 12)
        + [(5.3, 19.6)]
        + carc(3.1, 19.6, 2.2, 0, 155, 16),
        _cubic((7.0, 4.0), (12.8, 3.2), (17.5, 5.0), (17.5, 9.6), 18)
        + [(17.5, 16.0)]
        + _quad((17.5, 16.0), (17.5, B), (20.6, 16.9), 12),
        [(2.6, 9.2), (9.2, 9.2)],
    ]

    # fl: cursive 'f' + looped cursive 'l'
    ligs["fl"] = [
        _f_stem(0.0),
        _l_full(12.0),
        [(2.6, 9.2), (9.0, 9.2)],
    ]

    # ffi: double 'f' sharing a continuous flat crossbar + arched 'fi' ending
    ligs["ffi"] = [
        _f_stem(0.0),
        carc(19.5, 6.2, 2.2, 265, 180, 12)
        + [(17.3, 19.6)]
        + carc(15.1, 19.6, 2.2, 0, 155, 16),
        _cubic((19.0, 4.0), (24.8, 3.2), (29.5, 5.0), (29.5, 9.6), 18)
        + [(29.5, 16.0)]
        + _quad((29.5, 16.0), (29.5, B), (32.6, 16.9), 12),
        [(2.6, 9.2), (21.2, 9.2)],
    ]

    # ffl: double 'f' sharing a continuous flat crossbar + looped cursive 'l'
    ligs["ffl"] = [
        _f_stem(0.0),
        _f_stem(12.0),
        _l_full(24.0),
        [(2.6, 9.2), (21.0, 9.2)],
    ]

    # ft: cursive 'f' and 't' linked by one continuous flat crossbar (y=9.2)
    ligs["ft"] = [
        _f_stem(0.0),
        _t_stem(12.0),
        [(2.6, 9.2), (20.8, 9.2)],
    ]

    # tt: two cursive 't' stems linked by one continuous flat crossbar (y=9.2)
    ligs["tt"] = [
        _t_stem(0.0),
        _t_stem(12.0),
        [(2.7, 9.2), (20.8, 9.2)],
    ]

    # --- Wide-span baseline-anchored hooks -> cursive 'l' ---

    # ll: ONE continuous pen stroke grounded flush on baseline y=18.0
    ligs["ll"] = [
        _l_core_loop(0.0)
        + _stem_to_baseline(4.3, r=2.0)
        + _baseline_hook_to_l(6.3, ox=12.0)[1:]
        + _l_full(12.0)[1:],
    ]

    # Cl: capital 'C' grounded at exact (6.0, 18.0) -> generous hook into 'l'
    ligs["Cl"] = [
        carc(6.0, 7.6, 3.6, 325, 180, 20)
        + carc(6.0, 14.4, 3.6, 180, 90, 14)
        + _baseline_hook_to_l(6.0, ox=12.0)[1:]
        + _l_full(12.0)[1:],
    ]

    # cl: open 'c' grounded at exact (6.0, 18.0) -> generous hook into 'l'
    ligs["cl"] = [
        carc(CX, 12.5, 3.5, 330, 180, 20)
        + carc(CX, 14.5, 3.5, 180, 90, 14)
        + _baseline_hook_to_l(CX, ox=12.0)[1:]
        + _l_full(12.0)[1:],
    ]

    # el: single-stroke 'e' grounded at exact (6.0, 18.0) -> generous hook into 'l'
    ligs["el"] = [
        [(CX - 3.5, 13.1), (CX + 3.5, 13.1)]
        + carc(CX, 12.5, 3.5, 0, -180, 22)
        + carc(CX, 14.5, 3.5, 180, 90, 14)
        + _baseline_hook_to_l(CX, ox=12.0)[1:]
        + _l_full(12.0)[1:],
    ]

    # il: cursive 'i' dot + stem grounded on y=18.0 -> generous hook into 'l'
    ligs["il"] = [
        [(6.0, 5.1), (6.0, 5.11)],
        [(3.7, 10.1), (5.5, 9.4)]
        + _stem_to_baseline(5.5, r=2.0)
        + _baseline_hook_to_l(7.5, ox=12.0)[1:]
        + _l_full(12.0)[1:],
    ]

    # tl: cursive 't' stem grounded on y=18.0 -> generous hook into 'l' + flat crossbar
    ligs["tl"] = [
        [(5.0, 5.1)]
        + _stem_to_baseline(5.0, r=2.0)
        + _baseline_hook_to_l(7.0, ox=12.0)[1:]
        + _l_full(12.0)[1:],
        [(2.7, 9.2), (8.8, 9.2)],
    ]

    # --- Elongated ll-style baseline-anchored hooks -> cursive 'l' ---
    # Reuses the exact same _stem_to_baseline + _baseline_hook_to_l language
    # as 'll' (which flows effortlessly along y=18.0). Slightly compacting
    # the preceding letter and placing 'l' at ox=13.0 (still cleanly inside
    # the 24.0 cell) opens a long 4.1..5.4 span for a graceful ll-like sweep.
    OX = 13.0

    # al: cursive 'a' bowl + ll-style elongated baseline hook into 'l'
    ligs["al"] = [
        _bowl(4.8, r=2.9),
        [(7.7, 10.6)]
        + _stem_to_baseline(7.7, r=1.8)
        + _baseline_hook_to_l(9.5, ox=OX)[1:]
        + _l_full(OX)[1:],
    ]

    # dl: cursive 'd' bowl + ascender + ll-style elongated baseline hook into 'l'
    ligs["dl"] = [
        _bowl(4.8, r=2.9),
        [(7.7, C + 0.3)]
        + _stem_to_baseline(7.7, r=1.8)
        + _baseline_hook_to_l(9.5, ox=OX)[1:]
        + _l_full(OX)[1:],
    ]

    # hl: cursive 'h' ascender + arch + ll-style elongated baseline hook into 'l'
    ligs["hl"] = [
        _quad((1.8, 4.9), (2.8, 4.0), (2.6, 6.2), 10) + [(2.5, B)],
        [(2.5, 13.0)]
        + carc(5.2, 12.4, 2.7, 190, 360, 22)
        + _stem_to_baseline(7.9, r=1.8)
        + _baseline_hook_to_l(9.7, ox=OX)[1:]
        + _l_full(OX)[1:],
    ]

    # kl: cursive 'k' ascender + upper loop + ll-style elongated kick hook into 'l'
    ligs["kl"] = [
        _quad((1.8, 4.9), (2.7, 4.0), (2.5, 6.2), 10) + [(2.5, B)],
        _cubic((2.5, 13.2), (6.1, 8.0), (8.9, 9.3), (7.2, 12.4), 18) + [(3.9, 13.4)],
        [(4.5, 13.2), (6.9, 15.8)]
        + _quad((6.9, 15.8), (8.0, B), (9.1, B), 12)
        + _baseline_hook_to_l(9.1, ox=OX)[1:]
        + _l_full(OX)[1:],
    ]

    # ml: cursive 'm' double arch + ll-style elongated baseline hook into 'l'
    rm = 1.7
    ligs["ml"] = [
        [(1.1, 10.0), (2.0, 9.3), (2.0, B)],
        [(2.0, 12.2)] + carc(3.7, 11.4, rm, 190, 360, 16) + [(5.4, B)],
        [(5.4, 12.2)] + carc(7.1, 11.4, rm, 190, 360, 16)
        + _stem_to_baseline(8.8, r=1.6)
        + _baseline_hook_to_l(10.4, ox=OX)[1:]
        + _l_full(OX)[1:],
    ]

    # nl: cursive 'n' arch + ll-style elongated baseline hook into 'l'
    ligs["nl"] = [
        [(1.5, 10.0), (2.4, 9.3), (2.4, B)],
        [(2.4, 12.5)] + carc(5.15, 12.3, 2.75, 190, 360, 20)
        + _stem_to_baseline(7.9, r=1.8)
        + _baseline_hook_to_l(9.7, ox=OX)[1:]
        + _l_full(OX)[1:],
    ]

    # ul: cursive 'u' valley + right stem + ll-style elongated baseline hook into 'l'
    ligs["ul"] = [
        [(1.5, 10.0), (2.4, 9.3), (2.4, 15.25)]
        + carc(5.15, 15.25, 2.75, 180, 0, 20)
        + [(7.9, 9.3)]
        + _stem_to_baseline(7.9, r=1.8)
        + _baseline_hook_to_l(9.7, ox=OX)[1:]
        + _l_full(OX)[1:],
    ]

    # xl: cursive 'x' diagonal + ll-style elongated baseline hook into 'l'
    ligs["xl"] = [
        _quad((1.4, 10.3), (2.1, 9.0), (3.0, 9.4), 8)
        + _cubic((3.0, 9.4), (4.8, 11.6), (6.1, 14.4), (7.1, 16.0), 14)
        + _quad((7.1, 16.0), (8.1, B), (9.1, B), 12)
        + _baseline_hook_to_l(9.1, ox=OX)[1:]
        + _l_full(OX)[1:],
        _quad((9.1, 9.6), (8.3, 9.0), (7.5, 9.8), 8)
        + [(3.3, 17.2)]
        + _quad((3.3, 17.2), (2.5, B), (1.5, B), 8),
    ]

    return ligs
