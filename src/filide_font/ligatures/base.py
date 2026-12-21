"""Core programming ligatures (arrows, equality, comparisons, comments, hash rails)."""

import math
from ..constants import BASELINE_Y, YC
from ..geometry import carc, shift_pl
from .helpers import (
    compact_seq, compact_sym_colon, eq_tri_pipe, arrow_head,
    wave_clean, connected_hashes, rail_hit, hash_connected, scaled_glyph_centered,
)


def build_base_ligatures(glyphs):
    """84 Fira Code-style rounded-stroke ligatures + clean zero-overlap waves + connected # rails."""
    ligs = {}

    # --- 1. ARROWS & SHIFTS (24) ---
    ligs["->"] = [[(3.2, YC), (20.2, YC)], arrow_head(20.2, YC, "right", 5.8, 5.0)]
    ligs["<-"] = [[(3.8, YC), (20.8, YC)], arrow_head(3.8, YC, "left", 5.8, 5.0)]
    ligs["=>"] = [
        [(3.0, YC - 2.3), (17.2, YC - 2.3)],
        [(3.0, YC + 2.3), (17.2, YC + 2.3)],
        arrow_head(20.6, YC, "right", 6.4, 5.6),
    ]
    ligs["-->"] = [[(3.2, YC), (32.2, YC)], arrow_head(32.2, YC, "right", 6.2, 5.0)]
    ligs["<--"] = [[(3.8, YC), (32.8, YC)], arrow_head(3.8, YC, "left", 6.2, 5.0)]
    ligs["==>"] = [
        [(3.0, YC - 2.3), (29.2, YC - 2.3)],
        [(3.0, YC + 2.3), (29.2, YC + 2.3)],
        arrow_head(32.6, YC, "right", 6.4, 5.6),
    ]
    ligs["<->"] = [
        [(4.2, YC), (31.8, YC)],
        arrow_head(4.2, YC, "left", 5.6, 5.0),
        arrow_head(31.8, YC, "right", 5.6, 5.0),
    ]
    ligs["<=>"] = [
        [(7.0, YC - 2.3), (29.0, YC - 2.3)],
        [(7.0, YC + 2.3), (29.0, YC + 2.3)],
        arrow_head(3.6, YC, "left", 6.4, 5.6),
        arrow_head(32.4, YC, "right", 6.4, 5.6),
    ]
    ligs["<<"] = [arrow_head(5.8, YC, "left", 5.8, 5.0), arrow_head(12.4, YC, "left", 5.8, 5.0)]
    ligs[">>"] = [arrow_head(11.6, YC, "right", 5.8, 5.0), arrow_head(18.2, YC, "right", 5.8, 5.0)]
    ligs["<<<"] = [
        arrow_head(8.0, YC, "left", 5.6, 4.8),
        arrow_head(15.2, YC, "left", 5.6, 4.8),
        arrow_head(22.4, YC, "left", 5.6, 4.8),
    ]
    ligs[">>>"] = [
        arrow_head(13.6, YC, "right", 5.6, 4.8),
        arrow_head(20.8, YC, "right", 5.6, 4.8),
        arrow_head(28.0, YC, "right", 5.6, 4.8),
    ]
    ligs["<<="] = [
        arrow_head(5.2, YC, "left", 5.2, 4.8),
        arrow_head(11.2, YC, "left", 5.2, 4.8),
        [(18.6, YC - 2.2), (31.6, YC - 2.2)],
        [(18.6, YC + 2.2), (31.6, YC + 2.2)],
    ]
    ligs[">>="] = [
        [(4.4, YC - 2.2), (17.4, YC - 2.2)],
        [(4.4, YC + 2.2), (17.4, YC + 2.2)],
        arrow_head(24.8, YC, "right", 5.2, 4.8),
        arrow_head(30.8, YC, "right", 5.2, 4.8),
    ]
    ligs["=>>"] = [
        [(3.2, YC - 2.3), (24.0, YC - 2.3)],
        [(3.2, YC + 2.3), (24.0, YC + 2.3)],
        arrow_head(26.6, YC, "right", 5.8, 5.2),
        arrow_head(32.6, YC, "right", 5.8, 5.2),
    ]
    ligs["<<-"] = [
        [(9.6, YC), (32.6, YC)],
        arrow_head(3.6, YC, "left", 5.6, 5.0),
        arrow_head(9.6, YC, "left", 5.6, 5.0),
    ]
    ligs["->>"] = [
        [(3.4, YC), (26.4, YC)],
        arrow_head(26.4, YC, "right", 5.6, 5.0),
        arrow_head(32.4, YC, "right", 5.6, 5.0),
    ]
    # Smooth continuous glide wave arrows (Option B: fluid wave all the way to tip, zero overlap!)
    ligs["~>"] = [
        wave_clean(2.8, 20.6, YC, amp=1.9, cycles=1.5, taper_end="right"),
        arrow_head(20.6, YC, "right", 5.4, 5.4),
    ]
    ligs["<~"] = [
        wave_clean(3.4, 21.2, YC, amp=1.9, cycles=1.5, taper_end="left"),
        arrow_head(3.4, YC, "left", 5.4, 5.4),
    ]
    ligs["~~>"] = [
        wave_clean(3.0, 32.4, YC, amp=1.9, cycles=2.5, taper_end="right"),
        arrow_head(32.4, YC, "right", 5.6, 5.6),
    ]
    ligs["-|"] = [[(4.2, YC), (18.8, YC)], [(18.8, YC - 5.4), (18.8, YC + 5.4)]]
    ligs["|-"] = [[(5.2, YC), (19.8, YC)], [(5.2, YC - 5.4), (5.2, YC + 5.4)]]
    ligs["-|>"] = [
        [(3.6, YC), (18.0, YC)],
        [(18.0, YC - 5.2), (18.0, YC + 5.2)],
        [(22.4, YC - 5.2), (31.4, YC), (22.4, YC + 5.2), (22.4, YC - 5.2)],
    ]
    ligs["<|-"] = [
        [(18.0, YC), (32.4, YC)],
        [(18.0, YC - 5.2), (18.0, YC + 5.2)],
        [(13.6, YC - 5.2), (4.6, YC), (13.6, YC + 5.2), (13.6, YC - 5.2)],
    ]

    # --- 2. COMPARISONS, EQUALITY & ASSIGNMENT (17) ---
    ligs["=="] = [[(3.2, YC - 2.2), (20.8, YC - 2.2)], [(3.2, YC + 2.2), (20.8, YC + 2.2)]]
    ligs["==="] = [
        [(3.2, YC - 3.6), (32.8, YC - 3.6)],
        [(3.2, YC), (32.8, YC)],
        [(3.2, YC + 3.6), (32.8, YC + 3.6)],
    ]
    ligs["!="] = [
        [(3.6, YC - 2.2), (20.4, YC - 2.2)],
        [(3.6, YC + 2.2), (20.4, YC + 2.2)],
        [(15.0, YC - 6.0), (9.0, YC + 6.0)],
    ]
    ligs["!=="] = [
        [(4.0, YC - 3.6), (32.0, YC - 3.6)],
        [(4.0, YC), (32.0, YC)],
        [(4.0, YC + 3.6), (32.0, YC + 3.6)],
        [(21.2, YC - 6.2), (14.8, YC + 6.2)],
    ]
    ligs["<="] = [
        [(18.6, YC - 6.4), (5.4, YC - 1.6), (18.6, YC + 3.2)],
        [(5.4, YC + 1.6), (18.6, YC + 6.4)],
    ]
    ligs[">="] = [
        [(5.4, YC - 6.4), (18.6, YC - 1.6), (5.4, YC + 3.2)],
        [(18.6, YC + 1.6), (5.4, YC + 6.4)],
    ]
    ligs["<>"] = [[(12.0, YC - 5.6), (19.6, YC), (12.0, YC + 5.6), (4.4, YC), (12.0, YC - 5.6)]]
    ligs[":="] = [
        [(5.8, YC - 3.2), (5.8, YC - 3.19)],
        [(5.8, YC + 3.2), (5.8, YC + 3.21)],
        [(10.6, YC - 2.2), (20.2, YC - 2.2)],
        [(10.6, YC + 2.2), (20.2, YC + 2.2)],
    ]
    ligs["::="] = [
        [(6.0, YC - 3.2), (6.0, YC - 3.19)],
        [(6.0, YC + 3.2), (6.0, YC + 3.21)],
        [(12.4, YC - 3.2), (12.4, YC - 3.19)],
        [(12.4, YC + 3.2), (12.4, YC + 3.21)],
        [(17.8, YC - 2.2), (31.6, YC - 2.2)],
        [(17.8, YC + 2.2), (31.6, YC + 2.2)],
    ]
    ligs["=:="] = [
        [(3.6, YC - 2.2), (12.6, YC - 2.2)],
        [(3.6, YC + 2.2), (12.6, YC + 2.2)],
        [(18.0, YC - 3.2), (18.0, YC - 3.19)],
        [(18.0, YC + 3.2), (18.0, YC + 3.21)],
        [(23.4, YC - 2.2), (32.4, YC - 2.2)],
        [(23.4, YC + 2.2), (32.4, YC + 2.2)],
    ]
    ligs["=/="] = [
        [(4.2, YC - 2.2), (31.8, YC - 2.2)],
        [(4.2, YC + 2.2), (31.8, YC + 2.2)],
        [(21.2, YC - 6.0), (14.8, YC + 6.0)],
    ]
    ligs["=~"] = [
        [(3.0, YC - 2.2), (10.4, YC - 2.2)],
        [(3.0, YC + 2.2), (10.4, YC + 2.2)],
        wave_clean(13.2, 21.4, YC, amp=1.9, cycles=1),
    ]
    ligs["!~"] = [
        [(5.8, 5.2), (5.8, 13.0)],
        [(5.8, 17.2), (5.8, 17.21)],
        wave_clean(10.6, 20.6, YC, amp=2.0, cycles=1),
    ]
    ligs["+="] = [
        [(6.8, YC - 4.2), (6.8, YC + 4.2)],
        [(2.6, YC), (11.0, YC)],
        [(13.8, YC - 2.2), (21.6, YC - 2.2)],
        [(13.8, YC + 2.2), (21.6, YC + 2.2)],
    ]
    ligs["-="] = [
        [(2.6, YC), (10.6, YC)],
        [(13.4, YC - 2.2), (21.6, YC - 2.2)],
        [(13.4, YC + 2.2), (21.6, YC + 2.2)],
    ]
    ligs["*="] = [
        [(6.6, YC - 4.0), (6.6, YC + 4.0)],
        [(3.1, YC - 2.0), (10.1, YC + 2.0)],
        [(10.1, YC - 2.0), (3.1, YC + 2.0)],
        [(13.6, YC - 2.2), (21.6, YC - 2.2)],
        [(13.6, YC + 2.2), (21.6, YC + 2.2)],
    ]
    ligs["/="] = [
        [(9.8, 4.6), (4.0, 18.8)],
        [(12.8, YC - 2.2), (21.6, YC - 2.2)],
        [(12.8, YC + 2.2), (21.6, YC + 2.2)],
    ]

    # --- 3. PIPES, LOGIC & BRACKETS (16) ---
    ligs["|>"] = eq_tri_pipe(YC, "right")
    ligs["<|"] = eq_tri_pipe(YC, "left")
    ligs["||>"] = [
        [(8.6, YC - 5.2), (8.6, YC + 5.2)],
        [(13.4, YC - 5.2), (13.4, YC + 5.2)],
        [(18.4, YC - 5.2), (27.4, YC), (18.4, YC + 5.2), (18.4, YC - 5.2)],
    ]
    ligs["<||"] = [
        [(27.4, YC - 5.2), (27.4, YC + 5.2)],
        [(22.6, YC - 5.2), (22.6, YC + 5.2)],
        [(17.6, YC - 5.2), (8.6, YC), (17.6, YC + 5.2), (17.6, YC - 5.2)],
    ]
    ligs["&&"] = compact_seq(glyphs, "&&", gap=10.2)
    ligs["&&&"] = compact_seq(glyphs, "&&&", gap=10.0)
    ligs["||"] = [[(9.2, 4.2), (9.2, 20.2)], [(14.8, 4.2), (14.8, 20.2)]]
    ligs["|||"] = [
        [(12.4, 4.2), (12.4, 20.2)],
        [(18.0, 4.2), (18.0, 20.2)],
        [(23.6, 4.2), (23.6, 20.2)],
    ]
    # [| and |] with crisp whitespace gap between bracket tips and pipe bar
    ligs["[|"] = [
        [(12.2, 3.6), (6.6, 3.6), (6.6, 20.4), (12.2, 20.4)],
        [(15.8, 3.6), (15.8, 20.4)],
    ]
    ligs["|]"] = [
        [(8.2, 3.6), (8.2, 20.4)],
        [(11.8, 3.6), (17.4, 3.6), (17.4, 20.4), (11.8, 20.4)],
    ]
    ligs["{|"] = compact_seq(glyphs, "{|", gap=6.8)
    ligs["|}"] = compact_seq(glyphs, "|}", gap=6.8)
    ligs["(#"] = compact_seq(glyphs, "(#", gap=7.8)
    ligs["#)"] = compact_seq(glyphs, "#)", gap=7.8)
    ligs["({"] = compact_seq(glyphs, "({", gap=7.2)
    ligs["})"] = compact_seq(glyphs, "})", gap=7.2)

    # --- 4. COMMENTS, DOCS, RANGES, PUNCTUATION & MISC (27) ---
    ligs["::"] = [
        [(8.4, 10.0), (8.4, 10.01)],
        [(8.4, 16.4), (8.4, 16.41)],
        [(15.6, 10.0), (15.6, 10.01)],
        [(15.6, 16.4), (15.6, 16.41)],
    ]
    ligs[":::"] = [
        [(10.8, 10.0), (10.8, 10.01)],
        [(10.8, 16.4), (10.8, 16.41)],
        [(18.0, 10.0), (18.0, 10.01)],
        [(18.0, 16.4), (18.0, 16.41)],
        [(25.2, 10.0), (25.2, 10.01)],
        [(25.2, 16.4), (25.2, 16.41)],
    ]
    ligs[".."] = [[(8.4, 17.6), (8.4, 17.61)], [(15.6, 17.6), (15.6, 17.61)]]
    ligs["..."] = [
        [(10.0, 17.6), (10.0, 17.61)],
        [(18.0, 17.6), (18.0, 17.61)],
        [(26.0, 17.6), (26.0, 17.61)],
    ]
    ligs["..<"] = [
        [(7.0, 17.6), (7.0, 17.61)],
        [(14.4, 17.6), (14.4, 17.61)],
        [(28.8, 7.6), (21.6, YC), (28.8, 16.8)],
    ]
    ligs["..="] = [
        [(7.0, 17.6), (7.0, 17.61)],
        [(14.4, 17.6), (14.4, 17.61)],
        [(20.8, YC - 2.2), (30.4, YC - 2.2)],
        [(20.8, YC + 2.2), (30.4, YC + 2.2)],
    ]
    ligs[".="] = [
        [(5.8, 17.6), (5.8, 17.61)],
        [(11.0, YC - 2.2), (20.2, YC - 2.2)],
        [(11.0, YC + 2.2), (20.2, YC + 2.2)],
    ]
    ligs[";;"] = compact_seq(glyphs, ";;", gap=7.2)
    ligs["++"] = [
        [(2.4, YC), (21.6, YC)],
        [(7.6, YC - 4.6), (7.6, YC + 4.6)],
        [(16.4, YC - 4.6), (16.4, YC + 4.6)],
    ]
    ligs["--"] = [[(2.8, YC), (21.2, YC)]]
    ligs["---"] = [[(2.8, YC), (33.2, YC)]]
    ligs["___"] = [[(2.0, 19.6), (34.0, 19.6)]]
    ligs["//"] = [[(12.2, 4.0), (6.4, 19.2)], [(17.6, 4.0), (11.8, 19.2)]]
    ligs["///"] = [
        [(13.2, 4.0), (7.4, 19.2)],
        [(20.8, 4.0), (15.0, 19.2)],
        [(28.4, 4.0), (22.6, 19.2)],
    ]
    ligs["/*"] = compact_seq(glyphs, "/*", gap=8.6)
    ligs["*/"] = compact_seq(glyphs, "*/", gap=8.6)
    ligs["<!--"] = [
        arrow_head(4.2, YC, "left", 5.2, 5.0),
        [(4.2, YC), (43.8, YC)],
        [(12.4, 6.2), (12.4, 12.2)],
        [(12.4, 16.4), (12.4, 16.41)],
    ]
    ligs["??"] = compact_seq(glyphs, "??", gap=9.4)
    ligs["?."] = compact_seq(glyphs, "?.", gap=8.0)
    # True connected Fira-Code-style hash rails!
    ligs["##"] = connected_hashes(2)
    ligs["###"] = connected_hashes(3)
    ligs["####"] = connected_hashes(4)
    ligs["**"] = compact_seq(glyphs, "**", gap=8.6)
    ligs["***"] = compact_seq(glyphs, "***", gap=9.2)
    ligs["/>"] = compact_seq(glyphs, "/>", gap=8.2)
    ligs["</"] = compact_seq(glyphs, "</", gap=8.2)
    ligs["www"] = [
        [
            (2.4, 9.0),
            (5.0, 18.0),
            (7.6, 12.0),
            (10.2, 18.0),
            (12.8, 10.4),
            (15.4, 18.0),
            (18.0, 12.0),
            (20.6, 18.0),
            (23.2, 10.4),
            (25.8, 18.0),
            (28.4, 12.0),
            (31.0, 18.0),
            (33.6, 9.0),
        ]
    ]

    return ligs
