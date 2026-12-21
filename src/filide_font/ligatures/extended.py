"""Extended connected operators, semantic colon/hash, wave, and bracket ligatures."""

import math
from ..constants import BASELINE_Y, YC
from ..geometry import carc, shift_pl
from .helpers import (
    compact_seq, compact_sym_colon, eq_tri_pipe, arrow_head,
    wave_clean, connected_hashes, rail_hit, hash_connected, scaled_glyph_centered,
)


def build_extended_ligatures(glyphs, ligs):
    YB = 19.6
    # ══════════════════════════════════════════════════════════════════
    # GEOMETRIC POLISH PASS: Exact rail-chevron intersections,
    # connected <> / <$> / <*> / <+> / <|>, and rail-connected # combos
    # ══════════════════════════════════════════════════════════════════

    # 1. Exact analytical rail-to-chevron intersections (<=, >=, <=>, <=<, =<=, =>=, >=>, =<<, =>>, <<=, >>=, =!=)
    RY = 2.2
    DX, DY = 5.6, 5.2

    # <=>
    x_l = rail_hit(3.8, "left", DX, DY, RY)
    x_r = rail_hit(32.2, "right", DX, DY, RY)
    ligs["<=>"] = [
        [(x_l, YC - RY), (x_r, YC - RY)],
        [(x_l, YC + RY), (x_r, YC + RY)],
        arrow_head(3.8, YC, "left", DX, DY),
        arrow_head(32.2, YC, "right", DX, DY),
    ]

    # <=< (double rail inside left chevron, meeting right-side left-chevron cleanly!)
    x_l = rail_hit(3.8, "left", DX, DY, RY)
    x_r_open = rail_hit(25.2, "left", DX, DY, RY)
    ligs["<=<"] = [
        [(x_l, YC - RY), (x_r_open, YC - RY)],
        [(x_l, YC + RY), (x_r_open, YC + RY)],
        arrow_head(3.8, YC, "left", DX, DY),
        arrow_head(25.2, YC, "left", DX, DY),
    ]

    # =<= (left rail enters right-facing back? No: = into < into =: left rail stops cleanly on < diagonal, right rail starts inside <!)
    x_c_tip = 13.8
    x_l_end = rail_hit(x_c_tip, "left", 5.2, DY, RY)
    x_r_start = rail_hit(x_c_tip, "left", 5.2, DY, RY)
    ligs["=<="] = [
        arrow_head(x_c_tip, YC, "left", 5.2, DY),
        [(3.2, YC - RY), (x_l_end - 2.6, YC - RY)],
        [(3.2, YC + RY), (x_l_end - 2.6, YC + RY)],
        [(x_r_start, YC - RY), (32.8, YC - RY)],
        [(x_r_start, YC + RY), (32.8, YC + RY)],
    ]
    # Actually cleaner: left rail connects to <'s outer apex (13.8, YC) on single-ish/clean flush gap
    ligs["=<="] = [
        [(3.2, YC - RY), (12.0, YC - RY)],
        [(3.2, YC + RY), (12.0, YC + RY)],
        arrow_head(16.6, YC, "left", 5.2, DY),
        [(rail_hit(16.6, "left", 5.2, DY, RY), YC - RY), (32.8, YC - RY)],
        [(rail_hit(16.6, "left", 5.2, DY, RY), YC + RY), (32.8, YC + RY)],
    ]

    # =>= (mirror of =<=)
    ligs["=>="] = [
        [(3.2, YC - RY), (rail_hit(19.4, "right", 5.2, DY, RY), YC - RY)],
        [(3.2, YC + RY), (rail_hit(19.4, "right", 5.2, DY, RY), YC + RY)],
        arrow_head(19.4, YC, "right", 5.2, DY),
        [(24.0, YC - RY), (32.8, YC - RY)],
        [(24.0, YC + RY), (32.8, YC + RY)],
    ]

    # >=> (fish operator: > tail, double rails clipped inside both chevrons!)
    ligs[">=>"] = [
        arrow_head(10.8, YC, "right", DX, DY),
        [(rail_hit(10.8, "right", DX, DY, RY), YC - RY), (rail_hit(32.2, "right", DX, DY, RY), YC - RY)],
        [(rail_hit(10.8, "right", DX, DY, RY), YC + RY), (rail_hit(32.2, "right", DX, DY, RY), YC + RY)],
        arrow_head(32.2, YC, "right", DX, DY),
    ]

    # =<< (double chevron left, rails stop analytically inside inner chevron)
    ligs["=<<"] = [
        arrow_head(4.0, YC, "left", DX, DY),
        arrow_head(11.4, YC, "left", DX, DY),
        [(rail_hit(11.4, "left", DX, DY, RY), YC - RY), (32.4, YC - RY)],
        [(rail_hit(11.4, "left", DX, DY, RY), YC + RY), (32.4, YC + RY)],
    ]

    # =>> (double chevron right, rails stop analytically inside inner chevron)
    ligs["=>>"] = [
        [(3.6, YC - RY), (rail_hit(24.6, "right", DX, DY, RY), YC - RY)],
        [(3.6, YC + RY), (rail_hit(24.6, "right", DX, DY, RY), YC + RY)],
        arrow_head(24.6, YC, "right", DX, DY),
        arrow_head(32.0, YC, "right", DX, DY),
    ]

    # <<= (double chevron left, rails start cleanly outside right chevron arms)
    ligs["<<="] = [
        arrow_head(4.0, YC, "left", DX, DY),
        arrow_head(11.2, YC, "left", DX, DY),
        [(rail_hit(11.2, "left", DX, DY, RY) + 4.4, YC - RY), (32.2, YC - RY)],
        [(rail_hit(11.2, "left", DX, DY, RY) + 4.4, YC + RY), (32.2, YC + RY)],
    ]
    # Better: connect rails straight into the inner chevron just like =<< with crisp visual rhythm
    ligs["<<="] = [
        arrow_head(4.0, YC, "left", DX, DY),
        arrow_head(11.4, YC, "left", DX, DY),
        [(18.4, YC - RY), (32.2, YC - RY)],
        [(18.4, YC + RY), (32.2, YC + RY)],
    ]
    ligs[">>="] = [
        [(3.8, YC - RY), (17.6, YC - RY)],
        [(3.8, YC + RY), (17.6, YC + RY)],
        arrow_head(24.6, YC, "right", DX, DY),
        arrow_head(32.0, YC, "right", DX, DY),
    ]

    # =!= (clean split rails flanking a sharp centered exclamation mark)
    ligs["=!="] = [
        [(3.2, YC - RY), (13.4, YC - RY)],
        [(3.2, YC + RY), (13.4, YC + RY)],
        [(18.0, 7.0), (18.0, 12.6)],
        [(18.0, 16.8), (18.0, 16.81)],
        [(22.6, YC - RY), (32.8, YC - RY)],
        [(22.6, YC + RY), (32.8, YC + RY)],
    ]

    # 2. Connected <>, <$>, <*>, <+>, <|>, <$, $>, <*, *>, <+, +>
    ligs["<>"] = [[(12.0, YC - 5.8), (20.2, YC), (12.0, YC + 5.8), (3.8, YC), (12.0, YC - 5.8)]]

    # <$> — cohesive connected diamond cradle meeting $'s vertical stem top/bottom!
    dollar_inner = scaled_glyph_centered(glyphs, "$", 18.0, YC, sy=0.66, sx=0.72)
    ligs["<$>"] = [
        [(14.4, 5.8), (3.6, YC), (14.4, 18.6)],
        [(21.6, 5.8), (32.4, YC), (21.6, 18.6)],
        [(14.4, 5.8), (21.6, 5.8)],
        [(14.4, 18.6), (21.6, 18.6)],
    ] + dollar_inner

    # <*> — symmetric chevrons with continuous horizontal axis bridging cleanly through *
    star_inner = scaled_glyph_centered(glyphs, "*", 18.0, YC, sy=0.88, sx=0.88)
    ligs["<*>"] = [
        [(3.4, YC), (12.4, YC)],
        [(23.6, YC), (32.6, YC)],
        arrow_head(3.4, YC, "left", 5.6, 5.4),
        arrow_head(32.6, YC, "right", 5.6, 5.4),
    ] + star_inner

    # <+> — crisp connected spine through +
    ligs["<+>"] = [
        [(3.4, YC), (32.6, YC)],
        arrow_head(3.4, YC, "left", 5.6, 5.4),
        [(18.0, YC - 4.6), (18.0, YC + 4.6)],
        arrow_head(32.6, YC, "right", 5.6, 5.4),
    ]

    # <|> — clean connected vertical pipe flanked by balanced angled wings
    ligs["<|>"] = [
        [(10.6, YC - 5.4), (3.6, YC), (10.6, YC + 5.4)],
        [(10.6, YC - 5.4), (18.0, YC - 5.4)],
        [(10.6, YC + 5.4), (18.0, YC + 5.4)],
        [(18.0, YC - 5.4), (18.0, YC + 5.4)],
        [(18.0, YC - 5.4), (25.4, YC - 5.4)],
        [(18.0, YC + 5.4), (25.4, YC + 5.4)],
        [(25.4, YC - 5.4), (32.4, YC), (25.4, YC + 5.4)],
    ]

    # Helper: smooth C1 cubic Bezier connecting $'s S head/tail into compact < / > chevrons
    def _cbez(p0, p1, p2, p3, steps=18):
        pts = []
        for i in range(steps + 1):
            t = i / steps
            u = 1.0 - t
            x = u*u*u*p0[0] + 3*u*u*t*p1[0] + 3*u*t*t*p2[0] + t*t*t*p3[0]
            y = u*u*u*p0[1] + 3*u*u*t*p1[1] + 3*u*t*t*p2[1] + t*t*t*p3[1]
            pts.append((x, y))
        return pts

    def _dollar_chevrons(xd, left=False, right=False):
        sr = 3.25            # larger, fuller S (height 13.0, y: 5.7..18.7)
        sy_top = YC - sr     # 8.95
        sy_bot = YC + sr     # 15.45
        y_top = YC - 2 * sr  # 5.70
        y_bot = YC + 2 * sr  # 18.70
        dy = DY              # unified repo chevron half-height (5.2)
        dx = DX              # unified repo chevron width (5.6)
        join_dx = 5.2        # chevron open arm hugs S cleanly with crisp gap
        tip_dx = join_dx + dx  # 10.8

        upper_arc = carc(xd, sy_top, sr, 270, 90, 20)
        lower_arc = carc(xd, sy_bot, sr, -90, 90, 20)

        s_path = []
        if left:
            # Smooth sweeping arc straight from '<' tip into S bottom belly
            tip_l = (xd - tip_dx, YC)
            p1 = (tip_l[0] + 4.8, tip_l[1] + 4.45)  # matches open arm angle (~43 deg)
            p2 = (xd - 2.6, y_bot)                  # C1 horizontal tangent into S bottom
            p3 = (xd, y_bot)
            curve_l = _cbez(tip_l, p1, p2, p3, 20)
            s_path.append((xd - join_dx, YC - dy))
            s_path.extend(curve_l)
            s_path.extend(reversed(lower_arc[:-1]))
        else:
            tail_l = carc(xd, sy_bot, sr, 150, 90, 12)
            s_path.extend(tail_l)
            s_path.extend(reversed(lower_arc[:-1]))

        s_path.extend(reversed(upper_arc[:-1]))

        if right:
            # Smooth sweeping arc straight from S top belly into '>' tip
            q0 = (xd, y_top)
            q1 = (xd + 2.6, y_top)                  # C1 horizontal tangent from S top
            tip_r = (xd + tip_dx, YC)
            q2 = (tip_r[0] - 4.8, tip_r[1] - 4.45)  # matches open arm angle (~43 deg)
            curve_r = _cbez(q0, q1, q2, tip_r, 20)
            s_path.extend(curve_r[1:])
            s_path.append((xd + join_dx, YC + dy))
        else:
            tail_r = carc(xd, sy_top, sr, 270, 330, 12)
            s_path.extend(tail_r[1:])

        return [
            [(xd, y_top - 2.1), (xd, y_bot + 2.1)],
            s_path,
        ]

    # <$ and $>: same smooth curved S-to-chevron connection as <$>
    ligs["<$"] = _dollar_chevrons(15.8, left=True, right=False)
    ligs["$>"] = _dollar_chevrons(8.2, left=False, right=True)

    # <* and *> — connected horizontal axis into *
    ligs["<*"] = [
        arrow_head(3.4, YC, "left", 5.4, 5.2),
        [(3.4, YC), (11.6, YC)],
    ] + scaled_glyph_centered(glyphs, "*", 16.8, YC, sy=0.88, sx=0.88)
    ligs["*>"] = scaled_glyph_centered(glyphs, "*", 7.2, YC, sy=0.88, sx=0.88) + [
        [(12.4, YC), (20.6, YC)],
        arrow_head(20.6, YC, "right", 5.4, 5.2),
    ]

    # 3. Rail-connected # combinations (#=, #[, ]#, #{, #{}, #(, (#, #), #_, #_(, #:, #!, #?)
    # Use consistent hash rail heights y_top = 9.2, y_bot = 13.6
    # #= : unbroken double horizontal rails straight through!
    ligs["#="] = hash_connected(2.4, 21.6, [6.2, 10.6], rail_left=2.4, rail_right=21.6, y_top=YC - RY, y_bot=YC + RY, y_vtop=YC - 6.6, y_vbot=YC + 6.6)

    # #[ : # rails extend straight into [ vertical spine at x=15.0
    ligs["#["] = hash_connected(2.4, 15.0, [6.2, 10.4], rail_left=2.4, rail_right=15.0) + [
        [(19.4, 4.4), (15.0, 4.4), (15.0, 18.4), (19.4, 18.4)]
    ]
    # ]# : ] vertical spine at x=9.0 connects directly into # rails extending to 21.6
    ligs["]#"] = [
        [(4.6, 4.4), (9.0, 4.4), (9.0, 18.4), (4.6, 18.4)]
    ] + hash_connected(9.0, 21.6, [13.6, 17.8], rail_left=9.0, rail_right=21.6)

    # #{ : # rails connect cleanly to { left tip at x=14.6 (centered on y=11.4)
    br_l = [
        (19.6, 4.4), (17.2, 4.4), (16.4, 5.2), (16.4, 10.0),
        (14.6, 11.4), (16.4, 12.8), (16.4, 17.6), (17.2, 18.4), (19.6, 18.4)
    ]
    ligs["#{"] = hash_connected(2.4, 16.4, [6.2, 10.4], rail_left=2.4, rail_right=16.4) + [br_l]

    # #{} : # rails connect cleanly into { } pair
    br_l3 = [
        (20.6, 4.6), (18.4, 4.6), (17.6, 5.4), (17.6, 10.0),
        (15.8, 11.4), (17.6, 12.8), (17.6, 17.4), (18.4, 18.2), (20.6, 18.2)
    ]
    br_r3 = [
        (25.4, 4.6), (27.6, 4.6), (28.4, 5.4), (28.4, 10.0),
        (30.2, 11.4), (28.4, 12.8), (28.4, 17.4), (27.6, 18.2), (25.4, 18.2)
    ]
    ligs["#{}"] = hash_connected(3.6, 17.6, [7.4, 11.6], rail_left=3.6, rail_right=17.6) + [br_l3, br_r3]

    # #( and (# and #) : # rails connect straight to outer curve of ( / )
    paren_l = carc(21.4, 11.4, 6.8, -118, 118, 28)
    paren_l = carc(21.8, 11.4, 6.8, 238, 122, 28)  # opens right, belly at x=15.0
    ligs["#("] = hash_connected(2.4, 15.2, [6.2, 10.4], rail_left=2.4, rail_right=15.3) + [paren_l]

    paren_l_front = carc(10.0, 11.4, 6.8, 238, 122, 28)  # wait: belly left at x=3.2
    # Clean symmetric ( opening right at x=4.6..9.0 and ) opening left at x=15.0..19.4
    p_open = carc(10.4, 11.4, 6.2, 132, 228, 24)
    p_open_r = carc(19.6, 11.4, 6.2, 132, 228, 24)
    p_close_r = carc(13.6, 11.4, 6.2, -48, 48, 24)
    # Better: use crisp tall smooth curves centered on # midline y=11.4
    # Keep standalone # and standalone ( / ) shapes unchanged; extend # horizontal rails straight to the arc
    dx_top = (11.2**2 - (9.2 - 11.7)**2) ** 0.5
    dx_bot = (11.2**2 - (13.6 - 11.7)**2) ** 0.5
    paren_l_c2 = carc(27.4, 11.7, 11.2, 132.2, 227.8, 32)
    paren_l_c1 = carc(15.4, 11.7, 11.2, 132.2, 227.8, 32)
    paren_r_c2 = carc(8.6, 11.7, 11.2, -47.8, 47.8, 32)
    # Unify # width with #[ / ]# / #{ / #: / #! (hash_connected), keeping enlarged standalone ( / ) arcs
    ligs["#("] = hash_connected(2.4, 16.4, [6.2, 10.4], rail_left=2.4, rail_right=round(27.4 - dx_top, 2)) + [paren_l_c2]
    ligs["#("][1] = [(2.4, 13.6), (round(27.4 - dx_bot, 2), 13.6)]
    ligs["(#"] = [paren_l_c1] + hash_connected(round(15.4 - dx_top, 2), 21.6, [13.6, 17.8], rail_left=round(15.4 - dx_top, 2), rail_right=21.6)
    ligs["(#"][2] = [(round(15.4 - dx_bot, 2), 13.6), (21.6, 13.6)]
    ligs["#)"] = hash_connected(2.4, round(8.6 + dx_top, 2), [6.2, 10.4], rail_left=2.4, rail_right=round(8.6 + dx_top, 2)) + [paren_r_c2]
    ligs["#)"][1] = [(2.4, 13.6), (round(8.6 + dx_bot, 2), 13.6)]

    # #_ and #_( : # right vertical bar bottom bends continuously rightward to form _!
    ligs["#_"] = [
        [(2.4, 9.2), (13.6, 9.2)],
        [(2.4, 13.6), (13.6, 13.6)],
        [(7.2, 5.2), (4.8, 17.6)],
        [(11.4, 5.2), (9.0, 17.6), (21.6, 17.6)],
    ]
    arc_lp = carc(39.4, 11.7, 11.2, 132.2, 227.8, 32)
    ligs["#_("] = [
        [(3.2, 9.2), (14.2, 9.2)],
        [(3.2, 13.6), (14.2, 13.6)],
        [(8.0, 5.2), (5.6, 17.6)],
        [(12.2, 5.2), (9.34, arc_lp[0][1]), arc_lp[0]] + arc_lp[1:],
    ]

    # #: , #! , #? : crisp vertical centering on # midline y=11.4
    ligs["#:"] = hash_connected(2.6, 14.6, [6.4, 10.6], rail_left=2.6, rail_right=14.6) + [
        [(18.6, 9.2), (18.6, 9.21)],
        [(18.6, 13.6), (18.6, 13.61)],
    ]
    ligs["#!"] = hash_connected(2.6, 14.6, [6.4, 10.6], rail_left=2.6, rail_right=14.6) + [
        [(18.6, 5.4), (18.6, 12.6)],
        [(18.6, 17.2), (18.6, 17.21)],
    ]
    ligs["#?"] = hash_connected(2.0, 13.0, [5.6, 9.4], rail_left=2.0, rail_right=13.0) + scaled_glyph_centered(glyphs, "?", 18.2, 11.4, sy=0.92, sx=0.92)

    # ══════════════════════════════════════════════════════════════════
    # USER POLISH PASS: ==>>, crossing </>, S-connected <$>, separated <|>
    # ══════════════════════════════════════════════════════════════════

    # ==>> (4-char, double rails analytically meeting inner right chevron)
    ligs["==>>"] = [
        [(3.6, YC - RY), (rail_hit(36.0, "right", DX, DY, RY), YC - RY)],
        [(3.6, YC + RY), (rail_hit(36.0, "right", DX, DY, RY), YC + RY)],
        arrow_head(36.0, YC, "right", DX, DY),
        arrow_head(43.4, YC, "right", DX, DY),
    ]

    # </> restored to clean standard compact glyphs
    ligs["</>"] = compact_seq(glyphs, "</>", gap=9.0)

    # <$> — morph S head/tail with smooth C1 curves into compact < and >
    ligs["<$>"] = _dollar_chevrons(18.0, left=True, right=True)

    # <|> (cleanly separated, NO hexagon, shorter centered vertical pipe)
    ligs["<|>"] = [
        [(11.2, YC - 4.8), (5.0, YC), (11.2, YC + 4.8)],
        [(18.0, YC - 3.6), (18.0, YC + 3.6)],
        [(24.8, YC - 4.8), (31.0, YC), (24.8, YC + 4.8)],
    ]

    # ══════════════════════════════════════════════════════════════════
    # SYMMETRIC ARROW & EQUALITY FAMILY FIX
    # - =>= and =<= : unbroken long '=' rails running straight through '>' / '<'
    # - >>=, <<=, =>>, =<< : STRICT left-to-right character order + exact rail_hit()
    # - >==, ==<, <==, <<== : complete symmetric mirrors of ==>, ==>>, etc.
    # ══════════════════════════════════════════════════════════════════

    # Unbroken long '=' passing cleanly through '>' (=>=) and '<' (=<=)
    ligs["=>="] = [
        [(3.2, YC - RY), (32.8, YC - RY)],
        [(3.2, YC + RY), (32.8, YC + RY)],
        arrow_head(20.8, YC, "right", DX, DY),
    ]
    ligs["=<="] = [
        [(3.2, YC - RY), (32.8, YC - RY)],
        [(3.2, YC + RY), (32.8, YC + RY)],
        arrow_head(15.2, YC, "left", DX, DY),
    ]

    # Strict character-order double-chevron + equals:
    # =>> : '=' LEFT, '>>' RIGHT (rails meet inner '>' analytically)
    ligs["=>>"] = [
        [(3.6, YC - RY), (rail_hit(24.6, "right", DX, DY, RY), YC - RY)],
        [(3.6, YC + RY), (rail_hit(24.6, "right", DX, DY, RY), YC + RY)],
        arrow_head(24.6, YC, "right", DX, DY),
        arrow_head(32.0, YC, "right", DX, DY),
    ]
    # >>= : '>>' LEFT, '=' RIGHT (rails start cleanly after inner '>')
    ligs[">>="] = [
        arrow_head(10.8, YC, "right", DX, DY),
        arrow_head(18.0, YC, "right", DX, DY),
        [(18.6, YC - RY), (32.4, YC - RY)],
        [(18.6, YC + RY), (32.4, YC + RY)],
    ]
    # <<= : '<<' LEFT, '=' RIGHT (rails meet inner '<' analytically)
    ligs["<<="] = [
        arrow_head(4.0, YC, "left", DX, DY),
        arrow_head(11.4, YC, "left", DX, DY),
        [(rail_hit(11.4, "left", DX, DY, RY), YC - RY), (32.4, YC - RY)],
        [(rail_hit(11.4, "left", DX, DY, RY), YC + RY), (32.4, YC + RY)],
    ]
    # =<< : '=' LEFT, '<<' RIGHT (rails end cleanly before inner '<')
    ligs["=<<"] = [
        [(3.6, YC - RY), (17.4, YC - RY)],
        [(3.6, YC + RY), (17.4, YC + RY)],
        arrow_head(18.0, YC, "left", DX, DY),
        arrow_head(25.2, YC, "left", DX, DY),
    ]

    # >== : '>' tail LEFT + long '=' rails RIGHT
    ligs[">=="] = [
        arrow_head(11.2, YC, "right", DX, DY),
        [(rail_hit(11.2, "right", DX, DY, RY), YC - RY), (32.6, YC - RY)],
        [(rail_hit(11.2, "right", DX, DY, RY), YC + RY), (32.6, YC + RY)],
    ]
    # ==< : long '=' rails LEFT + '<' tail RIGHT
    ligs["==<"] = [
        [(3.4, YC - RY), (rail_hit(24.8, "left", DX, DY, RY), YC - RY)],
        [(3.4, YC + RY), (rail_hit(24.8, "left", DX, DY, RY), YC + RY)],
        arrow_head(24.8, YC, "left", DX, DY),
    ]
    # <== : '<' head LEFT + long '=' rails RIGHT (mirror of ==>)
    ligs["<=="] = [
        arrow_head(4.0, YC, "left", DX, DY),
        [(rail_hit(4.0, "left", DX, DY, RY), YC - RY), (32.6, YC - RY)],
        [(rail_hit(4.0, "left", DX, DY, RY), YC + RY), (32.6, YC + RY)],
    ]
    # <<== : 4-char mirror of ==>>
    ligs["<<=="] = [
        arrow_head(4.6, YC, "left", DX, DY),
        arrow_head(12.0, YC, "left", DX, DY),
        [(rail_hit(12.0, "left", DX, DY, RY), YC - RY), (44.4, YC - RY)],
        [(rail_hit(12.0, "left", DX, DY, RY), YC + RY), (44.4, YC + RY)],
    ]

    # ══════════════════════════════════════════════════════════════════
    # F# PIPE TRIANGLES (<|, |>, <||, ||>, <|||, |||>)
    # The first '|' CLOSES the equilateral triangle (NO extra bar!):
    #   <| = ◁, |> = ▷
    #   <|| = ◁|, ||> = |▷
    #   <||| = ◁||, |||> = ||▷
    # ══════════════════════════════════════════════════════════════════
    _side = 10.4
    _alt = _side * (3 ** 0.5) / 2.0   # 9.007
    _yt, _yb = YC - _side / 2.0, YC + _side / 2.0
    _gap = 5.0

    # 2-char (center at x = 12.0): single closed equilateral triangle
    ligs["<|"] = [[(12.0 + _alt / 2.0, _yt), (12.0 - _alt / 2.0, YC), (12.0 + _alt / 2.0, _yb), (12.0 + _alt / 2.0, _yt)]]
    ligs["|>"] = [[(12.0 - _alt / 2.0, _yt), (12.0 + _alt / 2.0, YC), (12.0 - _alt / 2.0, _yb), (12.0 - _alt / 2.0, _yt)]]

    # 3-char (center at x = 18.0): closed equilateral triangle + 1 pipe
    _w3 = _alt + _gap
    _x3l = 18.0 - _w3 / 2.0
    _x3r = 18.0 + _w3 / 2.0
    ligs["<||"] = [
        [(_x3l + _alt, _yt), (_x3l, YC), (_x3l + _alt, _yb), (_x3l + _alt, _yt)],
        [(_x3r, _yt), (_x3r, _yb)],
    ]
    ligs["||>"] = [
        [(_x3l, _yt), (_x3l, _yb)],
        [(_x3r - _alt, _yt), (_x3r, YC), (_x3r - _alt, _yb), (_x3r - _alt, _yt)],
    ]

    # 4-char (center at x = 24.0): closed equilateral triangle + 2 pipes
    _w4 = _alt + 2 * _gap
    _x4l = 24.0 - _w4 / 2.0
    _x4r = 24.0 + _w4 / 2.0
    ligs["<|||"] = [
        [(_x4l + _alt, _yt), (_x4l, YC), (_x4l + _alt, _yb), (_x4l + _alt, _yt)],
        [(_x4l + _alt + _gap, _yt), (_x4l + _alt + _gap, _yb)],
        [(_x4r, _yt), (_x4r, _yb)],
    ]
    ligs["|||>"] = [
        [(_x4l, _yt), (_x4l, _yb)],
        [(_x4l + _gap, _yt), (_x4l + _gap, _yb)],
        [(_x4r - _alt, _yt), (_x4r, YC), (_x4r - _alt, _yb), (_x4r - _alt, _yt)],
    ]

    return ligs
