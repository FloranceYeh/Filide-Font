"""75 infinite-chaining connecting tiles for OpenType contextual substitution."""

import math
from .constants import YC
from .geometry import carc
from .ligatures.helpers import wave_clean, arrow_head, rail_hit


def build_connecting_tiles():
    """
    Modular Fira Code-style single-cell (12w, advance=600) connecting tiles
    used by OpenType `calt` contextual chaining so sequences of ANY length
    (-----, =====, _____, #####, ~~~~~, ----->, =====>) connect seamlessly!
    """
    tiles = {}

    # Hyphen '-' (connects horizontally across x=0..12 at y=12.2)
    tiles["hyphen_start"] = [[(2.4, YC), (12.0, YC)]]
    tiles["hyphen_mid"]   = [[(0.0, YC), (12.0, YC)]]
    tiles["hyphen_end"]   = [[(0.0, YC), (9.6, YC)]]

    # Equals '=' (two unbroken parallel rails at YC±2.2)
    tiles["equal_start"] = [[(2.4, YC - 2.2), (12.0, YC - 2.2)], [(2.4, YC + 2.2), (12.0, YC + 2.2)]]
    tiles["equal_mid"]   = [[(0.0, YC - 2.2), (12.0, YC - 2.2)], [(0.0, YC + 2.2), (12.0, YC + 2.2)]]
    tiles["equal_end"]   = [[(0.0, YC - 2.2), (9.6, YC - 2.2)], [(0.0, YC + 2.2), (9.6, YC + 2.2)]]

    # Underscore '_' (unbroken baseline rail at y=19.6)
    tiles["under_start"] = [[(1.8, 19.6), (12.0, 19.6)]]
    tiles["under_mid"]   = [[(0.0, 19.6), (12.0, 19.6)]]
    tiles["under_end"]   = [[(0.0, 19.6), (10.2, 19.6)]]

    # Hash '#' (2 unbroken rails at y=9.2, 13.6 + 1 slanted bar per cell!)
    tiles["hash_start"] = [[(2.2, 9.2), (12.0, 9.2)], [(2.2, 13.6), (12.0, 13.6)], [(6.5, 4.8), (5.5, 17.6)]]
    tiles["hash_mid"]   = [[(0.0, 9.2), (12.0, 9.2)], [(0.0, 13.6), (12.0, 13.6)], [(6.5, 4.8), (5.5, 17.6)]]
    tiles["hash_end"]   = [[(0.0, 9.2), (9.8, 9.2)],  [(0.0, 13.6), (9.8, 13.6)],  [(6.5, 4.8), (5.5, 17.6)]]

    # Tilde '~' (seamless repeating sine wave per cell!)
    tiles["tilde_tile"] = [wave_clean(0.0, 12.0, YC, amp=2.0, cycles=1)]

    # Combinative single-cell tiles for arbitrary-long Hyphen chains (-, <, >, |, +, /)
    RY = 2.2
    for ch_name, pls_fn in [
        ("less_h", lambda cl, cr: [arrow_head(4.6 if cr else 3.2, YC, "left", 5.2, 4.8)]),
        ("greater_h", lambda cl, cr: [arrow_head(7.4 if cl else 8.8, YC, "right", 5.2, 4.8)]),
        ("bar_h", lambda cl, cr: [[(6.0, YC - 7.0), (6.0, YC + 7.0)]]),
        ("plus_h", lambda cl, cr: [[(6.0, YC - 4.4), (6.0, YC + 4.4)]]),
        ("slash_h", lambda cl, cr: [[(8.2, YC - 5.4), (3.8, YC + 5.4)]]),
        ("bslash_h", lambda cl, cr: [[(3.8, YC - 5.4), (8.2, YC + 5.4)]]),
        ("tilde_h", lambda cl, cr: [wave_clean(0.0 if cl else 1.8, 12.0 if cr else 10.2, YC, amp=2.0, cycles=1)]),
    ]:
        for pos, cl, cr in [("start", False, True), ("mid", True, True), ("end", True, False)]:
            tname = f"{ch_name}_{pos}"
            seg = pls_fn(cl, cr)
            xl = 0.0 if cl else (6.0 if ch_name in ("bar_h", "plus_h") else (4.6 if ch_name == "less_h" else 3.0))
            xr = 12.0 if cr else (6.0 if ch_name in ("bar_h", "plus_h") else (7.4 if ch_name == "greater_h" else 9.0))
            if ch_name == "tilde_h":
                tiles[tname] = seg
                continue
            if ch_name in ("slash_h", "bslash_h"):
                seg.append([(0.0 if cl else 2.2, YC), (12.0 if cr else 9.8, YC)])
            else:
                seg.append([(xl, YC), (xr, YC)])
            tiles[tname] = seg

    # Combinative single-cell tiles for arbitrary-long Equality chains (=, <, >, |, /, :, !, +)
    for ch_name, pls_fn in [
        ("less_e", lambda cl, cr: [arrow_head(4.6 if cr else 3.2, YC, "left", 5.2, 4.8)]),
        ("greater_e", lambda cl, cr: [arrow_head(7.4 if cl else 8.8, YC, "right", 5.2, 4.8)]),
        ("bar_e", lambda cl, cr: [[(6.0, YC - 7.0), (6.0, YC + 7.0)]]),
        ("plus_e", lambda cl, cr: [[(6.0, YC - 4.4), (6.0, YC + 4.4)]]),
        ("slash_e", lambda cl, cr: [[(8.2, YC - 5.6), (3.8, YC + 5.6)]]),
        ("bslash_e", lambda cl, cr: [[(3.8, YC - 5.6), (8.2, YC + 5.6)]]),
        ("colon_e", lambda cl, cr: [[(6.0, YC - 3.6), (6.0, YC - 3.59)], [(6.0, YC + 3.6), (6.0, YC + 3.61)]]),
        ("exclam_e", lambda cl, cr: [[(6.0, YC - 5.2), (6.0, YC + 0.6)], [(6.0, YC + 4.8), (6.0, YC + 4.81)]]),
        ("hash_e", lambda cl, cr: [[(5.1, YC - 6.6), (3.1, YC + 6.6)], [(8.9, YC - 6.6), (6.9, YC + 6.6)]]),
    ]:
        for pos, cl, cr in [("start", False, True), ("mid", True, True), ("end", True, False)]:
            tname = f"{ch_name}_{pos}"
            seg = pls_fn(cl, cr)
            if ch_name in ("colon_e", "exclam_e"):
                if cl:
                    seg.append([(0.0, YC - RY), (3.0, YC - RY)])
                    seg.append([(0.0, YC + RY), (3.0, YC + RY)])
                if cr:
                    seg.append([(9.0, YC - RY), (12.0, YC - RY)])
                    seg.append([(9.0, YC + RY), (12.0, YC + RY)])
            elif ch_name == "less_e":
                if pos == "end":
                    # Flared double-rail opening replacing '<' at right end of '=' segment
                    xf_tip = 3.6
                    xf_end = xf_tip + 5.2
                    xf_bend = rail_hit(xf_tip, "left", 5.2, 4.8, RY)
                    seg = [
                        [(0.0, YC - RY), (xf_bend, YC - RY), (xf_end, YC - 4.8)],
                        [(0.0, YC + RY), (xf_bend, YC + RY), (xf_end, YC + 4.8)],
                    ]
                else:
                    if cr:
                        x_hit = rail_hit(4.6, "left", 5.2, 4.8, RY)
                        seg.append([(x_hit, YC - RY), (12.0, YC - RY)])
                        seg.append([(x_hit, YC + RY), (12.0, YC + RY)])
                    if cl:
                        seg.append([(0.0, YC - RY), (4.6, YC - RY)])
                        seg.append([(0.0, YC + RY), (4.6, YC + RY)])
            elif ch_name == "greater_e":
                if pos == "start":
                    # Flared double-rail opening replacing '>' at left end of '=' segment
                    xf_tip = 8.4
                    xf_end = xf_tip - 5.2
                    xf_bend = rail_hit(xf_tip, "right", 5.2, 4.8, RY)
                    seg = [
                        [(xf_end, YC - 4.8), (xf_bend, YC - RY), (12.0, YC - RY)],
                        [(xf_end, YC + 4.8), (xf_bend, YC + RY), (12.0, YC + RY)],
                    ]
                else:
                    if cl:
                        x_hit = rail_hit(7.4, "right", 5.2, 4.8, RY)
                        seg.append([(0.0, YC - RY), (x_hit, YC - RY)])
                        seg.append([(0.0, YC + RY), (x_hit, YC + RY)])
                    if cr:
                        seg.append([(7.4, YC - RY), (12.0, YC - RY)])
                        seg.append([(7.4, YC + RY), (12.0, YC + RY)])
            elif ch_name == "hash_e":
                xl = 0.0 if cl else 1.8
                xr = 12.0 if cr else 10.2
                seg.append([(xl, YC - RY), (xr, YC - RY)])
                seg.append([(xl, YC + RY), (xr, YC + RY)])
                tiles[tname] = seg
                continue
            else:
                xl = 0.0 if cl else 6.0
                xr = 12.0 if cr else 6.0
                seg.append([(xl, YC - RY), (xr, YC - RY)])
                seg.append([(xl, YC + RY), (xr, YC + RY)])
            tiles[tname] = seg

    # Pure wave-backed single-cell tiles for ~ chains (NO flat horizontal line!)
    for ch_name, pls_fn in [
        ("bar_t", lambda: [(6.0, YC - 7.0), (6.0, YC + 7.0)]),
        ("plus_t", lambda: [[(6.0, YC - 4.4), (6.0, YC + 4.4)], [(1.6, YC), (10.4, YC)]]),
        ("slash_t", lambda: [(8.2, YC - 5.4), (3.8, YC + 5.4)]),
        ("bslash_t", lambda: [(3.8, YC - 5.4), (8.2, YC + 5.4)]),
    ]:
        for pos, cl, cr in [("start", False, True), ("mid", True, True), ("end", True, False)]:
            tname = f"{ch_name}_{pos}"
            if ch_name == "plus_t":
                xl = 0.0 if cl else 1.6
                xr = 12.0 if cr else 10.4
                tiles[tname] = [[(6.0, YC - 4.4), (6.0, YC + 4.4)], [(xl, YC), (xr, YC)]]
            else:
                wx0 = 0.0 if cl else 1.8
                wx1 = 12.0 if cr else 10.2
                tiles[tname] = [wave_clean(wx0, wx1, YC, amp=2.0, cycles=1), pls_fn()]

    # Paired flared openings for ===<<== and ==>>=== (tight spacing toward outer chevron)
    xf_bend_l = rail_hit(5.8, "left", 5.2, 4.8, RY)
    tiles["less_e_flare_next"] = [
        [(0.0, YC - RY), (xf_bend_l, YC - RY), (5.8 + 5.2, YC - 4.8)],
        [(0.0, YC + RY), (xf_bend_l, YC + RY), (5.8 + 5.2, YC + 4.8)],
    ]
    xf_bend_r = rail_hit(6.2, "right", 5.2, 4.8, RY)
    tiles["greater_e_flare_prev"] = [
        [(6.2 - 5.2, YC - 4.8), (xf_bend_r, YC - RY), (12.0, YC - RY)],
        [(6.2 - 5.2, YC + 4.8), (xf_bend_r, YC + RY), (12.0, YC + RY)],
    ]
    return tiles

