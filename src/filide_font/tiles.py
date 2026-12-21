"""109 infinite-chaining connecting tiles for OpenType contextual substitution."""

import math
from .constants import YC
from .geometry import carc
from .ligatures.helpers import wave_clean, arrow_head, rail_hit


def _smooth_tilde_h(cl, cr, amp=2.0, steps=48):
    """Smooth transition between flat horizontal hyphen rail (YC) and sine wave."""
    x0 = 0.0 if cl else 1.8
    x1 = 12.0 if cr else 10.2
    pts = []
    for i in range(steps + 1):
        t = i / steps
        x = x0 + (x1 - x0) * t
        if cl and cr:
            # Flat -> wave -> flat (smooth bell envelope, zero slope at both ends)
            env = math.sin(t * math.pi) ** 1.6
        elif cl:
            # Flat on left -> full wave on right (zero slope at x=0)
            s = min(1.0, t / 0.55)
            env = s * s * (3.0 - 2.0 * s)
        else:
            # Full wave on left -> flat on right (zero slope at x=12)
            s = min(1.0, (1.0 - t) / 0.55)
            env = s * s * (3.0 - 2.0 * s)
        y = YC - amp * env * math.sin(t * 2.0 * math.pi)
        pts.append((x, y))
    return pts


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
    # Exact 0.75-cycle trough-tangent connectors matching HTML specimen's '~@' / '@~'
    tiles["tilde_to_at"] = [[
        (12.0 * (i / 36), YC - 2.0 * math.sin((i / 36) * 0.75 * 2.0 * math.pi))
        for i in range(37)
    ]]
    tiles["tilde_from_at"] = [[
        (12.0 * (i / 36), YC - 2.0 * math.sin((0.75 + (i / 36) * 0.75) * 2.0 * math.pi))
        for i in range(37)
    ]]
    # Exact 0.0 -> 12.0 wave-to-flat transition for multi-tilde '~~-' / '~~~-'
    tiles["tilde_h_from_wave"] = [_smooth_tilde_h(False, True, amp=2.0, steps=48)]
    tiles["tilde_h_from_wave"][0][0] = (0.0, YC)
    # Recompute strictly from x=0.0..12.0 so phase matches tilde_tile at x=0.0
    # Exact 0.0 -> 12.0 flat-to-wave transition for multi-tilde '-~~', '-~~-', '-~~~-'
    tiles["tilde_h_to_wave"] = [[
        (
            12.0 * (i / 48),
            YC - 2.0 * (
                (lambda s: s * s * (3.0 - 2.0 * s))(min(1.0, (i / 48) / 0.55))
            ) * math.sin((i / 48) * 2.0 * math.pi),
        )
        for i in range(49)
    ]]
    tiles["tilde_h_from_wave"] = [[
        (
            12.0 * (i / 48),
            YC - 2.0 * (
                (lambda s: s * s * (3.0 - 2.0 * s))(min(1.0, (1.0 - i / 48) / 0.55))
            ) * math.sin((i / 48) * 2.0 * math.pi),
        )
        for i in range(49)
    ]]

    # Combinative single-cell tiles for arbitrary-long Hyphen chains (-, <, >, |, +, /)
    RY = 2.2
    for ch_name, pls_fn in [
        ("less_h", lambda cl, cr: [arrow_head(4.6 if cr else 3.2, YC, "left", 5.2, 4.8)]),
        ("greater_h", lambda cl, cr: [arrow_head(7.4 if cl else 8.8, YC, "right", 5.2, 4.8)]),
        ("bar_h", lambda cl, cr: [[(6.0, YC - 7.0), (6.0, YC + 7.0)]]),
        ("plus_h", lambda cl, cr: [[(6.0, YC - 4.4), (6.0, YC + 4.4)]]),
        ("slash_h", lambda cl, cr: [[(8.2, YC - 5.4), (3.8, YC + 5.4)]]),
        ("bslash_h", lambda cl, cr: [[(3.8, YC - 5.4), (8.2, YC + 5.4)]]),
        ("tilde_h", lambda cl, cr: [_smooth_tilde_h(cl, cr)]),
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
                seg.append([(0.0 if cl else 6.0, YC), (12.0 if cr else 6.0, YC)])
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
                elif pos == "mid":
                    # Middle of '=' chain (e.g. =<=, ==<==): unbroken double rails across full cell (matches HTML)
                    seg.append([(0.0, YC - RY), (12.0, YC - RY)])
                    seg.append([(0.0, YC + RY), (12.0, YC + RY)])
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
                elif pos == "mid":
                    # Middle of '=' chain (e.g. =>=, ==>==): unbroken double rails across full cell (matches HTML)
                    seg.append([(0.0, YC - RY), (12.0, YC - RY)])
                    seg.append([(0.0, YC + RY), (12.0, YC + RY)])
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
            elif ch_name in ("slash_e", "bslash_e"):
                dx_hit = (2.2 / 5.6) * RY
                x_top_hit = 6.0 + dx_hit if ch_name == "slash_e" else 6.0 - dx_hit
                x_bot_hit = 6.0 - dx_hit if ch_name == "slash_e" else 6.0 + dx_hit
                seg.append([(0.0 if cl else x_top_hit, YC - RY), (12.0 if cr else x_top_hit, YC - RY)])
                seg.append([(0.0 if cl else x_bot_hit, YC + RY), (12.0 if cr else x_bot_hit, YC + RY)])
            else:
                xl = 0.0 if cl else 6.0
                xr = 12.0 if cr else 6.0
                seg.append([(xl, YC - RY), (xr, YC - RY)])
                seg.append([(xl, YC + RY), (xr, YC + RY)])
            tiles[tname] = seg

    # C1-continuous smooth glide wave halves for '~' tiles:
    # Matches tilde_tile (wave_clean 0..12, amp=2.0, cycles=1) at x=0 and x=12,
    # while easing smoothly to zero slope at the character junction (x_join, YC).
    def _wave_into(x0, x1, amp=2.0, steps=32):
        # Scale amplitude on narrow spans so slope never pinches into a sharp kink
        span = x1 - x0
        local_amp = min(amp, amp * (span / 6.0))
        pts = []
        for i in range(steps + 1):
            t = i / steps
            x = x0 + span * t
            # Smooth cosine ease-out to horizontal tangent at x1 (matches ~> feel)
            env = math.cos(t * 0.5 * math.pi) ** 1.15
            y = YC - local_amp * env * math.sin(t * math.pi)
            pts.append((x, y))
        return pts

    def _wave_out(x0, x1, amp=2.0, steps=32):
        # Scale amplitude on narrow spans (e.g. x=7.4..12.0 right of '>')
        # so the wave leaves the tip smoothly and matches tilde_tile slope at x=12.0
        span = x1 - x0
        local_amp = min(amp, amp * (span / 6.0))
        pts = []
        for i in range(steps + 1):
            t = i / steps
            x = x0 + span * t
            # Smooth sine ease-in from horizontal tangent at x0
            env = math.sin(t * 0.5 * math.pi) ** 1.15
            y = YC + local_amp * env * math.sin(t * math.pi)
            pts.append((x, y))
        return pts

    # Smooth wave-adapted single-cell tiles for ALL ~ chains (<, >, |, +, /, \)
    for ch_name, pls_fn, x_join in [
        ("less_t", lambda: arrow_head(4.6, YC, "left", 5.2, 4.8), 4.6),
        ("greater_t", lambda: arrow_head(7.4, YC, "right", 5.2, 4.8), 7.4),
        ("bar_t", lambda: [(6.0, YC - 7.0), (6.0, YC + 7.0)], 6.0),
        ("slash_t", lambda: [(8.2, YC - 5.4), (3.8, YC + 5.4)], 6.0),
        ("bslash_t", lambda: [(3.8, YC - 5.4), (8.2, YC + 5.4)], 6.0),
    ]:
        for pos, cl, cr in [("start", False, True), ("mid", True, True), ("end", True, False)]:
            tname = f"{ch_name}_{pos}"
            seg = [pls_fn()]
            if cl:
                seg.append(_wave_into(0.0, x_join))
            if cr:
                seg.append(_wave_out(x_join, 12.0))
            tiles[tname] = seg

    # Dedicated plus_t: true '+' cross (vertical + horizontal bar 3.0..9.0)
    # with smooth wave <-> horizontal crossbar transitions on connected sides
    for pos, cl, cr in [("start", False, True), ("mid", True, True), ("end", True, False)]:
        hx0 = 3.0 if cl else 1.6
        hx1 = 9.0 if cr else 10.4
        rail = []
        if cl:
            rail.extend(_wave_into(0.0, hx0, amp=1.8, steps=24))
        else:
            rail.append((hx0, YC))
        rail.append((hx1, YC))
        if cr:
            rail.extend(_wave_out(hx1, 12.0, amp=1.8, steps=24)[1:])
        tiles[f"plus_t_{pos}"] = [[(6.0, YC - 4.4), (6.0, YC + 4.4)], rail]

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

    # Combinative single-cell tiles for underscore chains (_, |, /, \)
    YB = 19.6
    for ch_name, bar_seg, x_join in [
        ("bar_u", [(6.0, 2.8), (6.0, YB)], 6.0),
        ("slash_u", [(8.8, 3.6), (3.2, YB)], 3.2),
        ("bslash_u", [(3.2, 3.6), (8.8, YB)], 8.8),
    ]:
        for pos, cl, cr in [("start", False, True), ("mid", True, True), ("end", True, False)]:
            seg = [bar_seg]
            if cl:
                seg.append([(0.0, YB), (x_join, YB)])
            if cr:
                seg.append([(x_join, YB), (12.0, YB)])
            tiles[f"{ch_name}_{pos}"] = seg


    def _cubic_pts(p0, p1, p2, p3, steps=20):
        pts = []
        for s in range(steps + 1):
            t = s / steps
            u = 1.0 - t
            x = u*u*u*p0[0] + 3*u*u*t*p1[0] + 3*u*t*t*p2[0] + t*t*t*p3[0]
            y = u*u*u*p0[1] + 3*u*u*t*p1[1] + 3*u*t*t*p2[1] + t*t*t*p3[1]
            pts.append((x, y))
        return pts

    def _half_at_tile(cl, cr, y_rail, double_eq=False):
        xc, cy, r_in, r_out, cy_arc = 6.0, 11.2, 2.0, 4.4, 9.8
        xl, xr = xc - r_out, xc + r_out
        pls = []
        # Inner 'a' circle
        circle = [(xc + r_in * math.cos(s / 28 * 2 * math.pi), cy + r_in * math.sin(s / 28 * 2 * math.pi)) for s in range(29)]
        pls.append(circle)
        # Right stem of inner 'a'
        pls.append([(xc + r_in, cy - r_in), (xc + r_in, cy + r_in if (cl and cr) else cy + 1.2)])
        # Top arc
        top_arc = [(xc + r_out * math.cos(math.pi + s / 24 * math.pi), cy_arc + r_out * math.sin(math.pi + s / 24 * math.pi)) for s in range(25)]
        y_entry = (YC - RY) if double_eq else y_rail
        if cl and not cr:
            pls.append(
                _cubic_pts((0.0, y_entry), (1.5, y_entry), (xl, cy_arc + 2.6), (xl, cy_arc), 18)
                + top_arc[1:]
                + _cubic_pts((xr, cy_arc), (xr, cy + 2.6), (xc + r_in, cy + 2.6), (xc + r_in, cy + 1.2), 14)[1:]
            )
        elif cr and not cl:
            pls.append(
                top_arc
                + _cubic_pts((xr, cy_arc), (xr, cy_arc + 2.6), (10.5, y_entry), (12.0, y_entry), 18)[1:]
            )
        else:
            pls.append(
                _cubic_pts((0.0, y_entry), (1.5, y_entry), (xl, cy_arc + 2.6), (xl, cy_arc), 18)
                + top_arc[1:]
                + _cubic_pts((xr, cy_arc), (xr, cy_arc + 2.6), (10.5, y_entry), (12.0, y_entry), 18)[1:]
            )
        if double_eq:
            if cl:
                pls.append([(0.0, YC + RY), (xl, YC + RY)])
            if cr:
                pls.append([(xr, YC + RY), (12.0, YC + RY)])
        return pls

    def _smooth_at_t(cl, cr):
        # Exact HTML-specimen '@' for '~' chains: tangent horizontal entry/exit at y = YC + 2.0
        # matching tilde_to_at (phase 0.75) and tilde_from_at (phase 0.75) with zero kink!
        return _half_at_tile(cl, cr, YC + 2.0, False)

    # '@' combinative tiles across '-', '=', '~', '_'
    for pos, cl, cr in [("start", False, True), ("mid", True, True), ("end", True, False)]:
        tiles[f"at_h_{pos}"] = _half_at_tile(cl, cr, YC, False)
        tiles[f"at_e_{pos}"] = _half_at_tile(cl, cr, YC, True)
        tiles[f"at_t_{pos}"] = _smooth_at_t(cl, cr)
        tiles[f"at_u_{pos}"] = _half_at_tile(cl, cr, YB, False)

    # '#' combinative tiles for underscore chains (_#_, __#__, #__, __#)
    for pos, cl, cr in [("start", False, True), ("mid", True, True), ("end", True, False)]:
        hl1, hr1 = 2.0, 10.2
        hl2, hr2 = 1.6, 9.8
        seg = [[(hl1, 9.2), (hr1, 9.2)], [(hl2, 13.6), (hr2, 13.6)]]
        if cl:
            seg.append([(4.5, 4.8), (3.34, YB), (0.0, YB)])
        else:
            seg.append([(4.5, 4.8), (3.5, 17.6)])
        if cr:
            seg.append([(8.5, 4.8), (7.34, YB), (12.0, YB)])
        else:
            seg.append([(8.5, 4.8), (7.5, 17.6)])
        tiles[f"hash_u_{pos}"] = seg

    return tiles

