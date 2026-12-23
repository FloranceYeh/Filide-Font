#!/usr/bin/env python3
"""Horizontal + vertical bottom U-stub trimmer for Resource Han Rounded glyphs.

Trims dangling rounded bottom feet flush with horizontal bottom bars while keeping
intentional long legs (門/巾/内/円/月/冊/用) and diagonal strokes (厶/私/公/去/会/云)
completely untouched:
  1. Paired downward U-stubs flanking a horizontal bottom bar
     (口, 日, 目, 国, 田, 西, 白, 回, 四, 品, 言, 話, 語, ロ, 由, ...).
  2. Single downward U-stub on left or right end of a horizontal bottom bar when
     the opposite end is a clean rounded corner going up (高 inner 口, 明/時 left 日, ...)
     or a long vertical stem going down (甲, 申, ...).

Syncs hmtx lsb = g.xMin on modified glyphs so horizontal placement never drifts.
"""
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.ttGlyphPen import TTGlyphPen


def _extract_primitives(glyph):
    pen = RecordingPen()
    glyph.draw(pen)
    contours = []
    cur = []
    for op, args in pen.value:
        if op == "moveTo":
            cur = [("moveTo", args)]
        elif op in ("lineTo", "qCurveTo", "curveTo"):
            cur.append((op, args))
        elif op == "closePath":
            if cur:
                contours.append(cur)
            cur = []
    return contours


def _contour_to_segments(contour):
    segs = []
    start = contour[0][1][0]
    p = start
    for op, args in contour[1:]:
        if op == "lineTo":
            p2 = args[0]
            if (p2[0] - p[0]) ** 2 + (p2[1] - p[1]) ** 2 > 0.01:
                segs.append(("L", p, None, p2))
            p = p2
        elif op == "qCurveTo":
            pts = list(args)
            if pts[-1] is None:
                continue
            end = pts[-1]
            offs = pts[:-1]
            if len(offs) == 1:
                segs.append(("Q", p, offs[0], end))
            else:
                cur_p = p
                for i, off in enumerate(offs):
                    if i < len(offs) - 1:
                        nxt_off = offs[i + 1]
                        mid = ((off[0] + nxt_off[0]) / 2.0, (off[1] + nxt_off[1]) / 2.0)
                        segs.append(("Q", cur_p, off, mid))
                        cur_p = mid
                    else:
                        segs.append(("Q", cur_p, off, end))
            p = end
    if (start[0] - p[0]) ** 2 + (start[1] - p[1]) ** 2 > 0.01:
        segs.append(("L", p, None, start))
    return segs


def _signed_area(segs):
    a = 0.0
    for _, p0, _, p1 in segs:
        a += p0[0] * p1[1] - p1[0] * p0[1]
    return a * 0.5


def _seg_is_small_corner_q(seg, max_span=25.0):
    t, p0, _, p1 = seg
    return t == "Q" and abs(p1[0] - p0[0]) <= max_span and abs(p1[1] - p0[1]) <= max_span


def _point_at_y(p_start, p_end, y_target):
    dy = p_end[1] - p_start[1]
    if abs(dy) < 1e-6:
        return (p_start[0], y_target)
    t = (y_target - p_start[1]) / dy
    return (p_start[0] + t * (p_end[0] - p_start[0]), y_target)


def _trim_single_pass(
    segs,
    max_overhang=115.0,
    min_overhang=10.0,
    min_stroke=28.0,
    max_stroke=115.0,
    default_radius=46.0,
):
    n = len(segs)
    if n < 6 or _signed_area(segs) >= 0:
        return segs, 0

    def idx(k):
        return k % n

    def trace_right_stub(bar_i):
        bar_y = (segs[bar_i][1][1] + segs[bar_i][3][1]) / 2.0
        k = bar_i - 1
        if _seg_is_small_corner_q(segs[idx(k)]):
            k -= 1
        if (
            segs[idx(k)][0] == "L"
            and abs(segs[idx(k)][1][0] - segs[idx(k)][3][0]) <= 3.0
            and segs[idx(k)][3][1] >= segs[idx(k)][1][1]
        ):
            k -= 1
        q_in = segs[idx(k)]
        if q_in[0] != "Q":
            return None
        tip_y = min(q_in[1][1], q_in[2][1], q_in[3][1])
        inner_x = q_in[3][0]
        k -= 1
        q_out = segs[idx(k)]
        if q_out[0] != "Q":
            return None
        tip_y = min(tip_y, q_out[1][1], q_out[2][1], q_out[3][1])
        outer_x = q_out[1][0]
        k -= 1
        outer_edge = segs[idx(k)]
        if outer_edge[0] != "L" or outer_edge[1][1] <= outer_edge[3][1] + 5:
            return None
        if abs(outer_edge[1][0] - outer_edge[3][0]) > 20.0:
            return None
        stroke_w = outer_x - inner_x
        overhang = bar_y - tip_y
        if not (min_stroke <= stroke_w <= max_stroke):
            return None
        if not (min_overhang <= overhang <= max_overhang):
            return None
        if outer_edge[1][1] <= bar_y + 15:
            return None
        return (idx(k), outer_x, inner_x, tip_y, bar_y, outer_edge[1])

    def trace_left_stub(bar_i):
        bar_y = (segs[bar_i][1][1] + segs[bar_i][3][1]) / 2.0
        k = bar_i + 1
        if _seg_is_small_corner_q(segs[idx(k)]):
            k += 1
        if (
            segs[idx(k)][0] == "L"
            and abs(segs[idx(k)][1][0] - segs[idx(k)][3][0]) <= 3.0
            and segs[idx(k)][3][1] <= segs[idx(k)][1][1]
        ):
            k += 1
        q_in = segs[idx(k)]
        if q_in[0] != "Q":
            return None
        tip_y = min(q_in[1][1], q_in[2][1], q_in[3][1])
        inner_x = q_in[1][0]
        k += 1
        q_out = segs[idx(k)]
        if q_out[0] != "Q":
            return None
        tip_y = min(tip_y, q_out[1][1], q_out[2][1], q_out[3][1])
        outer_x = q_out[3][0]
        k += 1
        outer_edge = segs[idx(k)]
        if outer_edge[0] != "L" or outer_edge[3][1] <= outer_edge[1][1] + 5:
            return None
        if abs(outer_edge[1][0] - outer_edge[3][0]) > 20.0:
            return None
        stroke_w = inner_x - outer_x
        overhang = bar_y - tip_y
        if not (min_stroke <= stroke_w <= max_stroke):
            return None
        if not (min_overhang <= overhang <= max_overhang):
            return None
        if outer_edge[3][1] <= bar_y + 15:
            return None
        return (idx(k), outer_x, inner_x, tip_y, bar_y, outer_edge[3])

    def has_valid_opposite_right(bar_i):
        bar_y = (segs[bar_i][1][1] + segs[bar_i][3][1]) / 2.0
        prev_s = segs[idx(bar_i - 1)]
        if prev_s[0] == "Q" and prev_s[1][1] >= bar_y + 15 and prev_s[3][0] <= prev_s[1][0]:
            return True
        k = bar_i - 1
        if _seg_is_small_corner_q(segs[idx(k)]):
            k -= 1
        s_down = segs[idx(k)]
        return s_down[0] == "L" and s_down[1][1] + 60 < s_down[3][1]

    def has_valid_opposite_left(bar_i):
        bar_y = (segs[bar_i][1][1] + segs[bar_i][3][1]) / 2.0
        next_s = segs[idx(bar_i + 1)]
        if next_s[0] == "Q" and next_s[3][1] >= bar_y + 15 and next_s[3][0] <= next_s[1][0]:
            return True
        k = bar_i + 1
        if _seg_is_small_corner_q(segs[idx(k)]):
            k += 1
        s_down = segs[idx(k)]
        return s_down[0] == "L" and s_down[3][1] + 60 < s_down[1][1]

    def build_kept(start_after_idx, end_before_idx):
        kept = []
        cur = start_after_idx % n
        stop = end_before_idx % n
        safety = 0
        while cur != stop and safety < n + 5:
            kept.append(segs[cur])
            cur = (cur + 1) % n
            safety += 1
        return None if safety >= n + 5 else kept

    for i in range(n):
        s = segs[i]
        if not (s[0] == "L" and abs(s[1][1] - s[3][1]) <= 3.0 and (s[1][0] - s[3][0]) >= 40.0):
            continue
        r = trace_right_stub(i)
        l = trace_left_stub(i)

        if r and l:
            r_edge_i, r_out_x, _, _, bar_y, r_top_pt = r
            l_edge_i, l_out_x, _, _, _, l_top_pt = l
            r_avail = max(
                12.0,
                min(
                    default_radius,
                    (r_top_pt[1] - bar_y) * 0.9,
                    (l_top_pt[1] - bar_y) * 0.9,
                    (r_out_x - l_out_x) * 0.35,
                ),
            )
            p_r_in = _point_at_y(r_top_pt, segs[r_edge_i][3], bar_y + r_avail)
            p_r_ctrl = _point_at_y(r_top_pt, segs[r_edge_i][3], bar_y)
            p_r_bot = (p_r_ctrl[0] - r_avail, bar_y)
            p_l_ctrl = _point_at_y(segs[l_edge_i][1], l_top_pt, bar_y)
            p_l_out = _point_at_y(segs[l_edge_i][1], l_top_pt, bar_y + r_avail)
            p_l_bot = (p_l_ctrl[0] + r_avail, bar_y)
            replacement = [
                ("L", r_top_pt, None, p_r_in),
                ("Q", p_r_in, p_r_ctrl, p_r_bot),
                ("L", p_r_bot, None, p_l_bot),
                ("Q", p_l_bot, p_l_ctrl, p_l_out),
                ("L", p_l_out, None, l_top_pt),
            ]
            kept = build_kept(l_edge_i + 1, r_edge_i)
            if kept is not None:
                return replacement + kept, 1

        elif l and has_valid_opposite_right(i):
            l_edge_i, l_out_x, _, _, bar_y, l_top_pt = l
            bar_start = s[1]
            r_avail = max(
                12.0,
                min(
                    default_radius,
                    (l_top_pt[1] - bar_y) * 0.9,
                    (bar_start[0] - l_out_x) * 0.45,
                ),
            )
            p_l_ctrl = _point_at_y(segs[l_edge_i][1], l_top_pt, bar_y)
            p_l_out = _point_at_y(segs[l_edge_i][1], l_top_pt, bar_y + r_avail)
            p_l_bot = (p_l_ctrl[0] + r_avail, bar_y)
            replacement = [
                ("L", bar_start, None, p_l_bot),
                ("Q", p_l_bot, p_l_ctrl, p_l_out),
                ("L", p_l_out, None, l_top_pt),
            ]
            kept = build_kept(l_edge_i + 1, i)
            if kept is not None:
                return replacement + kept, 1

        elif r and has_valid_opposite_left(i):
            r_edge_i, r_out_x, _, _, bar_y, r_top_pt = r
            bar_end = s[3]
            r_avail = max(
                12.0,
                min(
                    default_radius,
                    (r_top_pt[1] - bar_y) * 0.9,
                    (r_out_x - bar_end[0]) * 0.45,
                ),
            )
            p_r_in = _point_at_y(r_top_pt, segs[r_edge_i][3], bar_y + r_avail)
            p_r_ctrl = _point_at_y(r_top_pt, segs[r_edge_i][3], bar_y)
            p_r_bot = (p_r_ctrl[0] - r_avail, bar_y)
            replacement = [
                ("L", r_top_pt, None, p_r_in),
                ("Q", p_r_in, p_r_ctrl, p_r_bot),
                ("L", p_r_bot, None, bar_end),
            ]
            kept = build_kept(i + 1, r_edge_i)
            if kept is not None:
                return replacement + kept, 1

    return segs, 0


def _find_and_trim_contour(segs):
    total = 0
    for _ in range(6):
        segs, cnt = _trim_single_pass(segs)
        if cnt == 0:
            break
        total += cnt
    return segs, total


def trim_font_hv_stubs(font) -> int:
    """Trim horizontal/vertical bottom U-stubs in-place on a static glyf TTFont.

    Returns the number of modified glyphs.
    """
    gs = font.getGlyphSet()
    glyf = font["glyf"]
    hmtx = font["hmtx"].metrics
    modified = 0

    for gn in font.getGlyphOrder():
        g = glyf[gn]
        if g.isComposite() or g.numberOfContours <= 0:
            continue
        contours = _extract_primitives(gs[gn])
        new_contours = []
        changed = False
        for c in contours:
            segs = _contour_to_segments(c)
            if not segs:
                continue
            new_segs, cnt = _find_and_trim_contour(segs)
            if cnt > 0:
                changed = True
            new_contours.append(new_segs)
        if changed:
            pen = TTGlyphPen(None)
            for segs in new_contours:
                if not segs:
                    continue
                pen.moveTo((round(segs[0][1][0]), round(segs[0][1][1])))
                for t, _, ctrl, p1 in segs:
                    if t == "L":
                        pen.lineTo((round(p1[0]), round(p1[1])))
                    elif t == "Q":
                        pen.qCurveTo((round(ctrl[0]), round(ctrl[1])), (round(p1[0]), round(p1[1])))
                pen.closePath()
            new_g = pen.glyph()
            glyf[gn] = new_g
            new_g.recalcBounds(glyf)
            if gn in hmtx:
                adv, _ = hmtx[gn]
                hmtx[gn] = (adv, new_g.xMin)
            modified += 1

    return modified
