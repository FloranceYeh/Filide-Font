"""Fira Code v6 completion ligatures."""

import math
from ..constants import BASELINE_Y, YC
from ..geometry import carc, shift_pl
from .helpers import (
    compact_seq, compact_sym_colon, eq_tri_pipe, arrow_head,
    wave_clean, connected_hashes, rail_hit, hash_connected, scaled_glyph_centered,
)


def build_extra_ligatures(glyphs, ligs):
    YB = 19.6
    # ── Fira Code v6 extras/ligatures.png completion (58 ligatures) ──
    # 2-char
    ligs["!!"] = compact_seq(glyphs, "!!", gap=6.8)
    ligs["#!"] = compact_seq(glyphs, "#!", gap=9.0)
    ligs["#("] = compact_seq(glyphs, "#(", gap=9.2)
    ligs["#:"] = compact_seq(glyphs, "#:", gap=8.6)
    ligs["#="] = shift_pl(glyphs["#"], dx=-1.0, dy=0.0) + [
        [(11.8, YC - 2.2), (21.6, YC - 2.2)],
        [(11.8, YC + 2.2), (21.6, YC + 2.2)],
    ]
    ligs["#?"] = compact_seq(glyphs, "#?", gap=9.6)
    ligs["#["] = compact_seq(glyphs, "#[", gap=9.2)
    ligs["#_"] = compact_seq(glyphs, "#_", gap=9.4)
    ligs["#{"] = compact_seq(glyphs, "#{", gap=9.4)
    ligs["$>"] = compact_seq(glyphs, "$>", gap=9.4)
    ligs["%%"] = compact_seq(glyphs, "%%", gap=9.6)
    ligs["*>"] = compact_seq(glyphs, "*>", gap=9.2)
    ligs["+>"] = [
        [(2.4, YC), (20.8, YC)],
        [(6.8, YC - 4.6), (6.8, YC + 4.6)],
        arrow_head(20.8, YC, "right", 5.2, 5.0),
    ]
    ligs[".-"] = [
        [(5.2, 17.6), (5.2, 17.61)],
        [(10.6, YC), (20.6, YC)],
    ]
    ligs["/\\"] = [[(4.2, 17.6), (12.0, 6.8), (19.8, 17.6)]]
    ligs[":<"] = compact_sym_colon(glyphs, ":<", gap=8.0)
    ligs[":>"] = compact_sym_colon(glyphs, ":>", gap=8.0)
    ligs["<$"] = compact_seq(glyphs, "<$", gap=9.4)
    ligs["<*"] = compact_seq(glyphs, "<*", gap=9.2)
    ligs["<+"] = [
        [(3.2, YC), (21.6, YC)],
        arrow_head(3.2, YC, "left", 5.2, 5.0),
        [(17.2, YC - 4.6), (17.2, YC + 4.6)],
    ]
    ligs["<:"] = compact_sym_colon(glyphs, "<:", gap=8.0)
    ligs[">:"] = compact_sym_colon(glyphs, ">:", gap=8.0)
    ligs["\\/"] = [[(4.2, 6.8), (12.0, 17.6), (19.8, 6.8)]]
    ligs["\\\\"] = [[(6.4, 4.0), (12.2, 19.2)], [(11.8, 4.0), (17.6, 19.2)]]
    ligs["]#"] = compact_seq(glyphs, "]#", gap=9.2)
    ligs["^="] = compact_seq(glyphs, "^=", gap=9.2)
    ligs["__"] = [[(2.0, 19.6), (22.0, 19.6)]]
    ligs["|="] = [
        [(5.6, 5.6), (5.6, 18.8)],
        [(5.6, YC - 2.4), (19.2, YC - 2.4)],
        [(5.6, YC + 2.4), (19.2, YC + 2.4)],
    ]
    ligs["~-"] = [
        wave_clean(2.6, 13.0, YC, amp=1.9, cycles=1.5, taper_end="right") + [(21.2, YC)]
    ]
    ligs["~@"] = compact_seq(glyphs, "~@", gap=9.8)
    ligs["~~"] = [wave_clean(2.4, 21.6, YC, amp=1.9, cycles=2)]

    # 3-char
    ligs["#_("] = compact_seq(glyphs, "#_(", gap=9.4)
    ligs["#{}"] = compact_seq(glyphs, "#{}", gap=9.2)
    ligs["+++"] = [
        [(2.4, YC), (33.6, YC)],
        [(8.4, YC - 4.6), (8.4, YC + 4.6)],
        [(18.0, YC - 4.6), (18.0, YC + 4.6)],
        [(27.6, YC - 4.6), (27.6, YC + 4.6)],
    ]
    ligs["::<"] = compact_sym_colon(glyphs, "::<", gap=8.0)
    ligs["::>"] = compact_sym_colon(glyphs, "::>", gap=8.0)
    ligs[":<:"] = compact_sym_colon(glyphs, ":<:", gap=7.8)
    ligs["<$>"] = compact_seq(glyphs, "<$>", gap=9.6)
    ligs["<*>"] = compact_seq(glyphs, "<*>", gap=9.4)
    ligs["<+>"] = [
        [(3.2, YC), (32.8, YC)],
        arrow_head(3.2, YC, "left", 5.2, 5.0),
        [(18.0, YC - 4.6), (18.0, YC + 4.6)],
        arrow_head(32.8, YC, "right", 5.2, 5.0),
    ]
    ligs["</>"] = compact_seq(glyphs, "</>", gap=9.0)
    ligs["<::"] = compact_sym_colon(glyphs, "<::", gap=8.0)
    ligs["<:<"] = compact_sym_colon(glyphs, "<:<", gap=8.4)
    ligs["<=<"] = [
        [(3.8, YC - 2.2), (24.0, YC - 2.2)],
        [(3.8, YC + 2.2), (24.0, YC + 2.2)],
        arrow_head(3.8, YC, "left", 5.2, 5.2),
        [(30.4, YC - 4.6), (24.0, YC), (30.4, YC + 4.6)],
    ]
    ligs["<|>"] = [
        [(9.8, YC - 4.8), (3.4, YC), (9.8, YC + 4.8)],
        [(18.0, 5.8), (18.0, 18.6)],
        [(26.2, YC - 4.8), (32.6, YC), (26.2, YC + 4.8)],
    ]
    w_mid = wave_clean(3.6, 32.4, YC, amp=2.2, cycles=2.5, taper_end="both")
    ligs["<~>"] = [
        arrow_head(3.6, YC, "left", 5.0, 5.2),
        w_mid,
        arrow_head(32.4, YC, "right", 5.0, 5.2),
    ]
    ligs["=!="] = [
        [(3.2, YC - 2.4), (32.8, YC - 2.4)],
        [(3.2, YC + 2.4), (32.8, YC + 2.4)],
        [(18.0, 6.0), (18.0, 12.0)],
        [(18.0, 17.6), (18.0, 17.61)],
    ]
    ligs["=<<"] = [
        arrow_head(4.2, YC, "left", 5.0, 5.2),
        arrow_head(11.6, YC, "left", 5.0, 5.2),
        [(11.6, YC - 2.2), (32.0, YC - 2.2)],
        [(11.6, YC + 2.2), (32.0, YC + 2.2)],
    ]
    ligs["=<="] = [
        [(3.2, YC - 2.2), (16.8, YC - 2.2)],
        [(3.2, YC + 2.2), (16.8, YC + 2.2)],
        [(23.2, YC - 4.8), (16.8, YC), (23.2, YC + 4.8)],
        [(23.2, YC - 2.2), (32.8, YC - 2.2)],
        [(23.2, YC + 2.2), (32.8, YC + 2.2)],
    ]
    ligs["=>="] = [
        [(3.2, YC - 2.2), (12.8, YC - 2.2)],
        [(3.2, YC + 2.2), (12.8, YC + 2.2)],
        [(12.8, YC - 4.8), (19.2, YC), (12.8, YC + 4.8)],
        [(19.2, YC - 2.2), (32.8, YC - 2.2)],
        [(19.2, YC + 2.2), (32.8, YC + 2.2)],
    ]
    ligs[">::"] = compact_sym_colon(glyphs, ">::", gap=8.0)
    ligs[">:>"] = compact_sym_colon(glyphs, ">:>", gap=8.4)
    ligs[">=>"] = [
        [(4.2, YC - 4.6), (10.6, YC), (4.2, YC + 4.6)],
        [(10.6, YC - 2.2), (29.8, YC - 2.2)],
        [(10.6, YC + 2.2), (29.8, YC + 2.2)],
        arrow_head(31.8, YC, "right", 5.2, 5.2),
    ]
    ligs["_|_"] = [
        [(6.0, 18.2), (30.0, 18.2)],
        [(18.0, 6.2), (18.0, 18.2)],
    ]
    ligs["||-"] = [
        [(9.0, 5.6), (9.0, 18.8)],
        [(15.2, 5.6), (15.2, 18.8)],
        [(15.2, YC), (28.8, YC)],
    ]
    ligs["||="] = [
        [(9.0, 5.6), (9.0, 18.8)],
        [(15.2, 5.6), (15.2, 18.8)],
        [(15.2, YC - 2.4), (28.8, YC - 2.4)],
        [(15.2, YC + 2.4), (28.8, YC + 2.4)],
    ]
    # F# triple-pipe triangles (<||| and |||>) with equilateral side=10.4, alt=9.007
    side, alt = 10.4, 10.4 * (3 ** 0.5) / 2
    yt, yb = YC - side / 2, YC + side / 2
    ligs["<|||"] = [
        [(20.6, yt), (20.6 - alt, YC), (20.6, yb), (20.6, yt)],
        [(26.0, yt), (26.0, yb)],
        [(31.2, yt), (31.2, yb)],
        [(36.4, yt), (36.4, yb)],
    ]
    ligs["|||>"] = [
        [(11.6, yt), (11.6, yb)],
        [(16.8, yt), (16.8, yb)],
        [(22.0, yt), (22.0, yb)],
        [(27.4, yt), (27.4 + alt, YC), (27.4, yb), (27.4, yt)],
    ]

    return ligs
