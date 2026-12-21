"""Shared geometric builders for multi-character programming ligatures."""

import math
from ..constants import YC
from ..geometry import carc, shift_pl


def compact_seq(glyphs, seq, gap=8.4):
    total_w = len(seq) * 12.0
    span = (len(seq) - 1) * gap
    start_cx = (total_w - span) / 2.0
    out = []
    for i, ch in enumerate(seq):
        target_cx = start_cx + i * gap
        out.extend(shift_pl(glyphs[ch], target_cx - 6.0, 0.0))
    return out


def compact_sym_colon(glyphs, seq, gap=8.0):
    """冒号与尖括号组合时，将冒号双点平移至 YC=12.2 上下对称（8.9 / 15.5），与 < / > 中轴严格重合。"""
    total_w = len(seq) * 12.0
    span = (len(seq) - 1) * gap
    start_cx = (total_w - span) / 2.0
    out = []
    for i, ch in enumerate(seq):
        target_cx = start_cx + i * gap
        dy = (YC - 13.5) if ch == ":" else 0.0
        out.extend(shift_pl(glyphs[ch], target_cx - 6.0, dy))
    return out


def eq_tri_pipe(yc, facing="right"):
    """Equilateral triangle (side 10.4) + exact same-length vertical bar."""
    s = 10.4
    half = s / 2.0
    alt = s * math.sqrt(3) / 2.0
    gap = 4.4
    m = (24.0 - (gap + alt)) / 2.0
    if facing == "right":
        return [
            [(m, yc - half), (m, yc + half)],
            [(m + gap, yc - half), (m + gap + alt, yc), (m + gap, yc + half), (m + gap, yc - half)],
        ]
    return [
        [(24.0 - m, yc - half), (24.0 - m, yc + half)],
        [(24.0 - m - gap, yc - half), (24.0 - m - gap - alt, yc), (24.0 - m - gap, yc + half), (24.0 - m - gap, yc - half)],
    ]


def arrow_head(x_tip, yc, dir_="right", dx=5.6, dy=5.0):
    if dir_ == "right":
        return [(x_tip - dx, yc - dy), (x_tip, yc), (x_tip - dx, yc + dy)]
    return [(x_tip + dx, yc - dy), (x_tip, yc), (x_tip + dx, yc + dy)]


def wave_clean(x0, x1, yc, amp=1.9, cycles=2, taper_end=None):
    """
    Pure continuous sinusoidal wave. When taper_end='right' or 'left',
    applies a smooth continuous glide envelope (1 - u^2.8) so the wave stays fluid
    all the way into the arrowhead tip with ZERO flat stub and ZERO arm overlap!
    """
    pts = []
    steps = max(48, int(cycles * 36))
    span = x1 - x0
    for i in range(steps + 1):
        t = i / steps
        x = x0 + span * t
        if taper_end == "right":
            env = 1.0 - (t ** 2.8)
        elif taper_end == "left":
            env = 1.0 - ((1.0 - t) ** 2.8)
        elif taper_end == "both":
            env = (1.0 - (t ** 2.8)) * (1.0 - ((1.0 - t) ** 2.8))
        else:
            env = 1.0
        y = yc - amp * env * math.sin(t * cycles * 2 * math.pi)
        pts.append((x, y))
    return pts


def connected_hashes(n):
    """Fira Code-style connected ###: 2 unbroken horizontal rails + n slanted bars."""
    w = n * 12.0
    y_top = 9.2
    y_bot = 13.6
    x_left = 2.6
    x_right = w - 2.6
    pls = [
        [(x_left, y_top), (x_right, y_top)],
        [(x_left, y_bot), (x_right, y_bot)],
    ]
    # Evenly spaced slanted vertical bars across the connected rails
    bar_span = (x_right - x_left) - 4.4
    start_x = x_left + 2.2 + (0.0 if n == 1 else 0.0)
    step = bar_span / max(1, (n - 1)) if n > 1 else 0.0
    for i in range(n):
        cx = start_x + i * step
        pls.append([(cx + 0.5, 4.8), (cx - 0.5, 17.6)])
    return pls



def rail_hit(x_tip, dir_, dx, dy, ry):
    """Exact X coordinate where horizontal rail y = YC ± ry meets arrowhead arm."""
    return x_tip + (dx / dy) * ry if dir_ == "left" else x_tip - (dx / dy) * ry


def hash_connected(x0, x1, bar_xs, rail_left=None, rail_right=None, y_top=9.2, y_bot=13.6, y_vtop=5.2, y_vbot=17.6, slant=1.2):
    """# glyph whose two horizontal rails can extend seamlessly to connect adjacent symbols."""
    rl = x0 if rail_left is None else rail_left
    rr = x1 if rail_right is None else rail_right
    pls = [
        [(rl, y_top), (rr, y_top)],
        [(rl, y_bot), (rr, y_bot)],
    ]
    for bx in bar_xs:
        pls.append([(bx + slant, y_vtop), (bx - slant, y_vbot)])
    return pls


def scaled_glyph_centered(glyphs, ch, cx, cy, sy=0.72, sx=None):
    """Scale and recenter a single base glyph around (cx, cy)."""
    if sx is None:
        sx = sy
    orig = glyphs[ch]
    xs = [p[0] for pl in orig for p in pl]
    ys = [p[1] for pl in orig for p in pl]
    ocx = (min(xs) + max(xs)) / 2.0
    ocy = (min(ys) + max(ys)) / 2.0
    out = []
    for pl in orig:
        out.append([((x - ocx) * sx + cx, (y - ocy) * sy + cy) for x, y in pl])
    return out

