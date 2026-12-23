#!/usr/bin/env python3
"""Render 4 crisp 2x Retina README preview images directly from compiled Filide Font TTFs."""
import math
import os
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.path import Path as MplPath
from matplotlib.patches import PathPatch
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "images"
OUT_DIR.mkdir(parents=True, exist_ok=True)

VERSION = (ROOT / "VERSION").read_text(encoding="utf-8").strip() if (ROOT / "VERSION").exists() else "3.3.0"
REG_TTF = ROOT / "dist" / "FilideFont-Regular.ttf"
IT_TTF = ROOT / "dist" / "FilideFont-Italic.ttf"

if not REG_TTF.exists() or not IT_TTF.exists():
    raise FileNotFoundError("Compiled TTFs missing in dist/. Run `python3 scripts/build.py` first.")

REG_FONT = TTFont(str(REG_TTF))
IT_FONT = TTFont(str(IT_TTF))
REG_CMAP = REG_FONT.getBestCmap()
CHAR_COUNT = len(REG_CMAP)
IT_CMAP = IT_FONT.getBestCmap()
REG_GS = REG_FONT.getGlyphSet()
IT_GS = IT_FONT.getGlyphSet()
REG_HMTX = REG_FONT["hmtx"]
IT_HMTX = IT_FONT["hmtx"]
UPM = REG_FONT["head"].unitsPerEm  # 1000

_WIN_FONTS = Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts"
SANS_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    str(_WIN_FONTS / "segoeui.ttf"),
    str(_WIN_FONTS / "arial.ttf"),
    "/System/Library/Fonts/Supplemental/Arial.ttf",
]
SANS_BOLD_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    str(_WIN_FONTS / "segoeuib.ttf"),
    str(_WIN_FONTS / "arialbd.ttf"),
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
]
MONO_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf",
    str(_WIN_FONTS / "consola.ttf"),
    str(_WIN_FONTS / "cour.ttf"),
    "/System/Library/Fonts/Menlo.ttc",
]


def find_font(candidates, size):
    for p in candidates:
        if Path(p).exists():
            return ImageFont.truetype(p, int(round(size)))
    return ImageFont.load_default()


def hex_rgba(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def hex_rgb01(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16) / 255.0, int(h[2:4], 16) / 255.0, int(h[4:6], 16) / 255.0)


def build_glyph_mpl_path(font_gs, gname, dx=0.0, dy=0.0):
    """Convert a TrueType glyph (including quadratic Beziers) into a matplotlib Path."""
    pen = DecomposingRecordingPen(font_gs)
    font_gs[gname].draw(pen)
    verts = []
    codes = []
    cur = None
    for op, pts in pen.value:
        if op == "moveTo":
            p = (pts[0][0] + dx, pts[0][1] + dy)
            verts.append(p)
            codes.append(MplPath.MOVETO)
            cur = p
        elif op == "lineTo":
            p = (pts[0][0] + dx, pts[0][1] + dy)
            verts.append(p)
            codes.append(MplPath.LINETO)
            cur = p
        elif op == "qCurveTo":
            off = [(x + dx, y + dy) for x, y in pts[:-1]]
            end = (pts[-1][0] + dx, pts[-1][1] + dy) if pts[-1] is not None else None
            if end is None and off:
                start = ((off[-1][0] + off[0][0]) / 2.0, (off[-1][1] + off[0][1]) / 2.0)
                verts.append(start)
                codes.append(MplPath.MOVETO)
                for i in range(len(off)):
                    nxt = off[(i + 1) % len(off)]
                    mid = ((off[i][0] + nxt[0]) / 2.0, (off[i][1] + nxt[1]) / 2.0)
                    verts.extend([off[i], mid])
                    codes.extend([MplPath.CURVE3, MplPath.CURVE3])
                verts.append(start)
                codes.append(MplPath.CLOSEPOLY)
                cur = start
            else:
                for i, c in enumerate(off):
                    if i < len(off) - 1:
                        nxt = off[i + 1]
                        mid = ((c[0] + nxt[0]) / 2.0, (c[1] + nxt[1]) / 2.0)
                        verts.extend([c, mid])
                        codes.extend([MplPath.CURVE3, MplPath.CURVE3])
                    else:
                        verts.extend([c, end])
                        codes.extend([MplPath.CURVE3, MplPath.CURVE3])
                cur = end
        elif op == "curveTo":
            for p in pts:
                verts.append((p[0] + dx, p[1] + dy))
                codes.append(MplPath.CURVE4)
            cur = (pts[-1][0] + dx, pts[-1][1] + dy)
        elif op == "closePath":
            verts.append(cur if cur else (0, 0))
            codes.append(MplPath.CLOSEPOLY)
        elif op == "endPath":
            pass
    if not verts:
        return None
    return MplPath(verts, codes)


def advance_width(hmtx, gname):
    return hmtx[gname][0]


def measure_glyph_run(glyphs, italic=False):
    hmtx = IT_HMTX if italic else REG_HMTX
    return sum(advance_width(hmtx, g) for g in glyphs)


def render_glyph_run_to_pil(glyphs, px_per_em, color="#f8fafc", italic=False, pad_px=8, y_min=-280, y_max=920):
    gs = IT_GS if italic else REG_GS
    hmtx = IT_HMTX if italic else REG_HMTX
    scale = px_per_em / float(UPM)

    total_w = 0.0
    paths = []
    for g in glyphs:
        if g not in gs:
            raise KeyError(f"Glyph {g!r} missing in {'Italic' if italic else 'Regular'} TTF!")
        p = build_glyph_mpl_path(gs, g, dx=total_w, dy=0.0)
        if p is not None:
            paths.append(p)
        total_w += advance_width(hmtx, g)

    x_min = -180.0
    x_max = total_w + 260.0
    fig_w_px = max(8, int(math.ceil((x_max - x_min) * scale)) + pad_px * 2)
    fig_h_px = max(8, int(math.ceil((y_max - y_min) * scale)) + pad_px * 2)

    dpi = 100.0
    fig = plt.figure(figsize=(fig_w_px / dpi, fig_h_px / dpi), dpi=dpi)
    fig.patch.set_alpha(0.0)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_axis_off()
    ax.patch.set_alpha(0.0)
    ax.set_xlim(x_min - pad_px / scale, x_max + pad_px / scale)
    ax.set_ylim(y_min - pad_px / scale, y_max + pad_px / scale)
    ax.set_aspect("equal")

    rgb = hex_rgb01(color)
    for p in paths:
        ax.add_patch(PathPatch(p, facecolor=rgb, edgecolor="none", antialiased=True, linewidth=0))

    fig.canvas.draw()
    buf = np.asarray(fig.canvas.buffer_rgba(), dtype=np.uint8)
    plt.close(fig)
    im = Image.fromarray(buf, mode="RGBA")
    origin_x_px = (0.0 - (x_min - pad_px / scale)) * scale
    baseline_y_px = ((y_max + pad_px / scale) - 0.0) * scale
    return im, origin_x_px, baseline_y_px, total_w * scale


def paste_glyph_run(canvas, glyphs, x, baseline_y, px_per_em, color="#f8fafc", italic=False, align="left"):
    im, ox, by, adv_px = render_glyph_run_to_pil(glyphs, px_per_em, color=color, italic=italic)
    if align == "center":
        dest_x = int(round(x - ox - adv_px / 2.0))
    elif align == "right":
        dest_x = int(round(x - ox - adv_px))
    else:
        dest_x = int(round(x - ox))
    dest_y = int(round(baseline_y - by))
    canvas.alpha_composite(im, (dest_x, dest_y))
    return adv_px


# Exact verified calt tile sequences (checked directly against FilideFont-Regular.ttf)
CHAIN_TOKENS = {
    "------>": ["hyphen_start", "hyphen_mid", "hyphen_mid", "hyphen_mid", "hyphen_mid", "hyphen_mid", "greater_h_end"],
    "<------": ["less_h_start", "hyphen_mid", "hyphen_mid", "hyphen_mid", "hyphen_mid", "hyphen_mid", "hyphen_end"],
    "<----->": ["less_h_start", "hyphen_mid", "hyphen_mid", "hyphen_mid", "hyphen_mid", "hyphen_mid", "greater_h_end"],
    "----->": ["hyphen_start", "hyphen_mid", "hyphen_mid", "hyphen_mid", "hyphen_mid", "greater_h_end"],
    "======>": ["equal_start", "equal_mid", "equal_mid", "equal_mid", "equal_mid", "equal_mid", "greater_e_end"],
    "=====>": ["equal_start", "equal_mid", "equal_mid", "equal_mid", "equal_mid", "greater_e_end"],
    "<=====>": ["less_e_start", "equal_mid", "equal_mid", "equal_mid", "equal_mid", "equal_mid", "greater_e_end"],
    "~~~~~~>": ["tilde_tile", "tilde_tile", "tilde_tile", "tilde_tile", "tilde_tile", "tilde_tile", "greater_t_end"],
    "~~~~>": ["tilde_tile", "tilde_tile", "tilde_tile", "tilde_tile", "greater_t_end"],
    "______": ["under_start", "under_mid", "under_mid", "under_mid", "under_mid", "under_end"],
    "-||-": ["hyphen_start", "bar_h_mid", "bar_h_mid", "hyphen_end"],
    "~|~": ["tilde_tile", "bar_t_mid", "tilde_tile"],
    "=||=": ["equal_start", "bar_e_mid", "bar_e_mid", "equal_end"],
    "~@~": ["tilde_to_at", "at_t_mid", "tilde_from_at"],
    "~~@~~": ["tilde_tile", "tilde_to_at", "at_t_mid", "tilde_from_at", "tilde_tile"],
    "-@-": ["hyphen_start", "at_h_mid", "hyphen_end"],
    "=@=": ["equal_start", "at_e_mid", "equal_end"],
    "=/-": ["equal_start", "slash_e_mid", "hyphen_end"],
    "-|=": ["hyphen_start", "bar_h_mid", "equal_end"],
    "_/-": ["under_start", "slash_u_mid", "hyphen_end"],
}

# Build exact hex-named base ligature dictionary from Regular TTF
ALL_REG_GLYPHS = set(REG_FONT.getGlyphOrder())
HEX_LIGAS = {}
for g in ALL_REG_GLYPHS:
    if g.startswith("liga_") and not g.startswith("liga_it_") and not g.startswith("liga_up_"):
        parts = g[5:].split("_")
        if all(len(p) == 4 for p in parts):
            try:
                key = "".join(chr(int(p, 16)) for p in parts)
                HEX_LIGAS[key] = [g]
            except ValueError:
                pass


def text_to_glyphs(text, italic=False, ss03=False, letter_ligs=True):
    """Shape a snippet strictly using real compiled TTF ligatures, chains, and cursive alternates."""
    cmap = IT_CMAP if italic else REG_CMAP
    gs = IT_GS if italic else REG_GS

    def char_glyph(ch):
        gn = cmap.get(ord(ch))
        if gn is None:
            return None
        if italic and ss03 and f"{gn}.ss03" in gs:
            return f"{gn}.ss03"
        return gn

    out = []
    i = 0
    n = len(text)
    l_open_bases = set("Cacdehiklmnutx")

    while i < n:
        # 1. Exact infinite-chain token match (longest first)
        matched = False
        for L in (7, 6, 5, 4, 3):
            if i + L <= n:
                seg = text[i:i + L]
                if seg in CHAIN_TOKENS:
                    out.extend(CHAIN_TOKENS[seg])
                    i += L
                    matched = True
                    break
        if matched:
            continue

        # 2. Exact base hex-named programming ligatures (longest first)
        for L in (4, 3, 2):
            if i + L <= n:
                seg = text[i:i + L]
                if seg in HEX_LIGAS:
                    out.extend(HEX_LIGAS[seg])
                    i += L
                    matched = True
                    break
        if matched:
            continue

        # 3. Letter ligatures & infinite chains
        if letter_ligs:
            use_up = (not italic) or ss03
            prefix = "liga_up_" if use_up else "liga_it_"

            if text[i] in "tf":
                j = i
                while j < n and text[j] in "tf":
                    j += 1
                run_len = j - i
                if run_len == 2:
                    pair = text[i:j]
                    if pair == "ff" and j < n and text[j] == "i" and f"{prefix}ffi" in gs:
                        out.append(f"{prefix}ffi")
                        i = j + 1
                        continue
                    if f"{prefix}{pair}" in gs:
                        out.append(f"{prefix}{pair}")
                        i = j
                        continue
                elif run_len >= 3:
                    tiles = []
                    ok = True
                    for k in range(run_len):
                        ch = text[i + k]
                        pos = "start" if k == 0 else ("end" if k == run_len - 1 else "mid")
                        gn = f"{prefix}{ch}_tf_{pos}"
                        if gn not in gs:
                            ok = False
                            break
                        tiles.append(gn)
                    if ok:
                        out.extend(tiles)
                        i = j
                        continue

            if italic and not ss03 and text[i] in l_open_bases and i + 1 < n and text[i + 1] == "l":
                j = i + 1
                while j < n and text[j] == "l":
                    j += 1
                l_count = j - (i + 1)
                base_ch = text[i]
                if l_count == 1 and f"liga_it_{base_ch}l" in gs:
                    out.append(f"liga_it_{base_ch}l")
                    i = j
                    continue
                elif l_count >= 2 and f"liga_it_{base_ch}l_open" in gs:
                    out.append(f"liga_it_{base_ch}l_open")
                    for _ in range(l_count - 2):
                        out.append("liga_it_l_mid")
                    out.append("liga_it_l_end")
                    i = j
                    continue

            if text[i:i + 2] == "fi" and f"{prefix}fi" in gs:
                out.append(f"{prefix}fi")
                i += 2
                continue

        gn = char_glyph(text[i])
        if gn:
            out.append(gn)
        i += 1
    return out


# ---------------- 1. Hero Banner (2560 x 860, 2x Retina) ----------------
def make_hero():
    W, H = 2560, 860
    img = Image.new("RGBA", (W, H), hex_rgba("#eef2ff"))
    draw = ImageDraw.Draw(img)

    for y in range(H):
        t = y / H
        r = int(238 + (222 - 238) * t)
        g = int(242 + (230 - 242) * t)
        b = int(255 + (245 - 255) * t)
        draw.line([(0, y), (W, y)], fill=(r, g, b, 255))

    pad = 72
    draw.rounded_rectangle((pad, pad, W - pad, H - pad), radius=56, fill=hex_rgba("#0f172a"), outline=hex_rgba("#334155"), width=4)

    step = 76
    grid_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    grdraw = ImageDraw.Draw(grid_layer)
    for gx in range(pad + step, W - pad, step):
        grdraw.line([(gx, pad + 4), (gx, H - pad - 4)], fill=(148, 163, 184, 18), width=1)
    for gy in range(pad + step, H - pad, step):
        grdraw.line([(pad + 4, gy), (W - pad - 4, gy)], fill=(148, 163, 184, 18), width=1)
    img = Image.alpha_composite(img, grid_layer)
    draw = ImageDraw.Draw(img)

    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(glow)
    gdraw.ellipse((W - 720, -160, W + 120, 640), fill=(99, 102, 241, 32))
    gdraw.ellipse((120, H - 500, 960, H + 180), fill=(56, 189, 248, 22))
    img = Image.alpha_composite(img, glow)
    draw = ImageDraw.Draw(img)

    f_badge = find_font(SANS_BOLD_CANDIDATES, 26)
    f_pill = find_font(SANS_BOLD_CANDIDATES, 23)
    f_sub = find_font(SANS_CANDIDATES, 33)
    f_label = find_font(MONO_CANDIDATES, 22)
    f_tag = find_font(SANS_BOLD_CANDIDATES, 17)

    bx, by = pad + 96, pad + 72
    badge_text = f"   ROUNDED-STROKE MONOSPACE  ·  v{VERSION}"
    bw = int(draw.textlength(badge_text, font=f_badge)) + 64
    draw.rounded_rectangle((bx, by, bx + bw, by + 58), radius=29, fill=hex_rgba("#1e1b4b"), outline=hex_rgba("#6366f1", 150), width=2)
    draw.ellipse((bx + 26, by + 21, bx + 42, by + 37), fill=hex_rgba("#818cf8"))
    draw.text((bx + 44, by + 14), badge_text, fill=hex_rgba("#c7d2fe"), font=f_badge)

    pills = ["Infinite Chains", "173 Ligatures", "137 Tiles", "Cursive Italic"]
    px_cursor = W - pad - 96
    for text in reversed(pills):
        tw = int(draw.textlength(text, font=f_pill))
        pw = tw + 46
        draw.rounded_rectangle((px_cursor - pw, by, px_cursor, by + 58), radius=29, fill=hex_rgba("#1e293b"), outline=hex_rgba("#475569", 130), width=2)
        draw.text((px_cursor - pw + 23, by + 15), text, fill=hex_rgba("#e2e8f0"), font=f_pill)
        px_cursor -= pw + 18

    # Hero Title
    title_gs = text_to_glyphs("Filide Font", italic=False, letter_ligs=False)
    paste_glyph_run(img, title_gs, pad + 92, pad + 312, px_per_em=210, color="#f8fafc", italic=False)

    draw = ImageDraw.Draw(img)

    draw.text(
        (pad + 98, pad + 374),
        "Infinite Chaining Ligatures  ·  Creative Symbol Geometry  ·  Cursive Italic  ·  Variable Font",
        fill=hex_rgba("#94a3b8"),
        font=f_sub,
    )

    # Bottom showcase strip: lead with infinite chains & creative ligatures, then cursive Italic!
    sx1, sy1, sx2, sy2 = pad + 92, H - pad - 230, W - pad - 92, H - pad - 60
    draw.rounded_rectangle((sx1, sy1, sx2, sy2), radius=34, fill=hex_rgba("#0b1222"), outline=hex_rgba("#334155"), width=2)

    samples = [
        ("------>", False, "#38bdf8", "chain"),
        ("======>", False, "#818cf8", "double"),
        ("~~~~~~>", False, "#34d399", "wave"),
        ("<=<", False, "#a78bfa", "flared"),
        ("=||=", False, "#fb7185", "barrier"),
        ("~~@~~", False, "#2dd4bf", "wrap"),
        ("Cllll", True, "#fbbf24", "cursive"),
    ]
    slot_w = (sx2 - sx1) / len(samples)
    for idx, (seq, is_it, col, tag) in enumerate(samples):
        cx = sx1 + slot_w * idx + slot_w / 2.0
        if idx > 0:
            draw.line([(sx1 + slot_w * idx, sy1 + 26), (sx1 + slot_w * idx, sy2 - 26)], fill=hex_rgba("#1e293b"), width=2)
        gs_list = text_to_glyphs(seq, italic=is_it, letter_ligs=True)
        adv_units = measure_glyph_run(gs_list, italic=is_it)
        max_w = slot_w - 52
        px_em = min(76.0, max_w / max(0.5, adv_units / float(UPM)))
        paste_glyph_run(img, gs_list, cx, sy1 + 106, px_per_em=px_em, color=col, italic=is_it, align="center")
        draw = ImageDraw.Draw(img)
        lw = draw.textlength(seq, font=f_label)
        draw.text((cx - lw / 2.0, sy2 - 44), seq, fill=hex_rgba("#cbd5e1"), font=f_label)
        tw = draw.textlength(tag.upper(), font=f_tag)
        draw.text((cx - tw / 2.0, sy1 + 16), tag.upper(), fill=hex_rgba("#64748b"), font=f_tag)

    p = OUT_DIR / "hero-banner.png"
    img.save(p)
    print(f"OK: {p} ({p.stat().st_size} bytes)")


# ---------------- 2. Ligatures & Infinite Chains Showcase (2560 x 1620, 2x Retina) ----------------
def make_ligatures():
    W, H = 2560, 1620
    img = Image.new("RGBA", (W, H), hex_rgba("#0f172a"))
    draw = ImageDraw.Draw(img)

    grid_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(grid_layer)
    for gx in range(0, W, 80):
        gdraw.line([(gx, 0), (gx, H)], fill=(148, 163, 184, 16), width=1)
    for gy in range(0, H, 80):
        gdraw.line([(0, gy), (W, gy)], fill=(148, 163, 184, 16), width=1)
    img = Image.alpha_composite(img, grid_layer)
    draw = ImageDraw.Draw(img)

    f_title = find_font(SANS_BOLD_CANDIDATES, 44)
    f_sub = find_font(SANS_CANDIDATES, 24)
    f_tag = find_font(SANS_BOLD_CANDIDATES, 22)
    f_sec = find_font(SANS_BOLD_CANDIDATES, 22)
    f_code = find_font(MONO_CANDIDATES, 22)

    pad_x = 80
    draw.text((pad_x, 50), "Infinite Chaining & Creative Ligature Design", fill=hex_rgba("#f8fafc"), font=f_title)
    draw.text((pad_x, 108), "Continuous multi-glyph chains, flared double-rails, barrier breaks, smooth sine waves, and semantic operators", fill=hex_rgba("#94a3b8"), font=f_sub)

    tag = "147 Base Ligatures  ·  109 Chaining Tiles"
    tw = int(draw.textlength(tag, font=f_tag))
    draw.rounded_rectangle((W - pad_x - tw - 52, 62, W - pad_x, 118), radius=28, fill=hex_rgba("#1e1b4b"), outline=hex_rgba("#6366f1", 150), width=2)
    draw.text((W - pad_x - tw - 26, 76), tag, fill=hex_rgba("#c7d2fe"), font=f_tag)
    draw.line([(pad_x, 152), (W - pad_x, 152)], fill=hex_rgba("#334155"), width=2)

    groups = [
        ("INFINITE CHAINS (calt)", "#38bdf8", "#7dd3fc", ["------>", "<------", "======>", "<=====>", "~~~~~~>", "______"]),
        ("FLARED DOUBLE-RAIL & OPENINGS", "#a78bfa", "#c4b5fd", ["<=<", ">=>", "==<", "<<==", ">==", "==>>"]),
        ("BARRIERS & MIXED RAILS", "#fb7185", "#fda4af", ["-||-", "~|~", "=||=", "-|>", "<|>", "_|_"]),
        ("SMOOTH WAVES & @ WRAPS", "#34d399", "#6ee7b7", ["~>", "~~>", "<~>", "~@~", "~~@~~", "=@="]),
        ("ARROWS & SEMANTIC OPERATORS", "#fbbf24", "#fcd34d", ["->", "<--", "-->", "==>", "<=>", "=/="]),
        ("HASH, BRACKETS & DELIMITERS", "#60a5fa", "#93c5fd", ["#(", "(#", "#)", "<!--", "</>", "::="]),
    ]

    gap_x = 24
    card_w = (W - 2 * pad_x - gap_x * 5) / 6.0
    card_h = 172
    y_cur = 180

    for sec_title, dot_col, stroke_col, items in groups:
        draw = ImageDraw.Draw(img)
        draw.rounded_rectangle((pad_x, y_cur + 5, pad_x + 18, y_cur + 23), radius=4, fill=hex_rgba(dot_col))
        draw.text((pad_x + 32, y_cur), sec_title, fill=hex_rgba("#e2e8f0"), font=f_sec)
        y_cards = y_cur + 38
        for i, seq in enumerate(items):
            x1 = pad_x + i * (card_w + gap_x)
            draw = ImageDraw.Draw(img)
            draw.rounded_rectangle((x1, y_cards, x1 + card_w, y_cards + card_h), radius=24, fill=hex_rgba("#111827"), outline=hex_rgba("#334155"), width=2)

            gs_list = text_to_glyphs(seq, italic=False, letter_ligs=False)
            adv_units = measure_glyph_run(gs_list, italic=False)
            max_w_px = card_w - 50
            px_em = min(92.0, max_w_px / max(0.5, adv_units / float(UPM)))
            paste_glyph_run(img, gs_list, x1 + card_w / 2.0, y_cards + 92, px_per_em=px_em, color=stroke_col, italic=False, align="center")

            draw = ImageDraw.Draw(img)
            lw = draw.textlength(seq, font=f_code)
            px1 = x1 + (card_w - lw) / 2.0 - 16
            draw.rounded_rectangle((px1, y_cards + 120, px1 + lw + 32, y_cards + 154), radius=12, fill=hex_rgba("#0b1222"), outline=hex_rgba("#1e293b"), width=1)
            draw.text((x1 + (card_w - lw) / 2.0, y_cards + 125), seq, fill=hex_rgba("#94a3b8"), font=f_code)
        y_cur += 236

    p = OUT_DIR / "ligatures-showcase.png"
    img.save(p)
    print(f"OK: {p} ({p.stat().st_size} bytes)")


# ---------------- 3. Cursive Italic & Letter Ligatures Showcase (2560 x 1460, 2x Retina) ----------------
def make_cursive():
    W, H = 2560, 1460
    img = Image.new("RGBA", (W, H), hex_rgba("#0f172a"))
    draw = ImageDraw.Draw(img)

    grid_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(grid_layer)
    for gx in range(0, W, 80):
        gdraw.line([(gx, 0), (gx, H)], fill=(148, 163, 184, 16), width=1)
    for gy in range(0, H, 80):
        gdraw.line([(0, gy), (W, gy)], fill=(148, 163, 184, 16), width=1)
    img = Image.alpha_composite(img, grid_layer)
    draw = ImageDraw.Draw(img)

    f_title = find_font(SANS_BOLD_CANDIDATES, 44)
    f_sub = find_font(SANS_CANDIDATES, 24)
    f_tag = find_font(SANS_BOLD_CANDIDATES, 22)
    f_sec = find_font(SANS_BOLD_CANDIDATES, 22)
    f_small = find_font(MONO_CANDIDATES, 20)
    f_label = find_font(SANS_BOLD_CANDIDATES, 19)

    pad_x = 80
    draw.text((pad_x, 50), "Cursive Italic, Letter Ligatures & Infinite Chains", fill=hex_rgba("#f8fafc"), font=f_title)
    draw.text((pad_x, 108), "Default-enabled in static Italic & VF (slnt -10..-5 via FeatureVariations), with ss03 / ss04 / cv30-cv49 toggles", fill=hex_rgba("#94a3b8"), font=f_sub)
    tag = "20 Cursive  ·  26 Letter Ligas  ·  28 Tiles"
    tw = int(draw.textlength(tag, font=f_tag))
    draw.rounded_rectangle((W - pad_x - tw - 52, 62, W - pad_x, 118), radius=28, fill=hex_rgba("#1e1b4b"), outline=hex_rgba("#6366f1", 150), width=2)
    draw.text((W - pad_x - tw - 26, 76), tag, fill=hex_rgba("#c7d2fe"), font=f_tag)
    draw.line([(pad_x, 152), (W - pad_x, 152)], fill=hex_rgba("#334155"), width=2)

    # Panel A: 20 Cursive Italic lowercase vs ss03 Oblique
    px1, py1, px2, py2 = pad_x, 180, W - pad_x, 494
    draw.rounded_rectangle((px1, py1, px2, py2), radius=28, fill=hex_rgba("#111827"), outline=hex_rgba("#334155"), width=2)
    draw.rounded_rectangle((px1 + 32, py1 + 28, px1 + 50, py1 + 46), radius=4, fill=hex_rgba("#f472b6"))
    draw.text((px1 + 64, py1 + 22), "20 CURSIVE ITALIC LETTERS (DEFAULT / cv30-cv49)  vs  ss03 OBLIQUE", fill=hex_rgba("#e2e8f0"), font=f_sec)

    cursive_chars = "abdfhijklmnpqrtuvwxy"
    draw.text((px1 + 34, py1 + 106), "CURSIVE", fill=hex_rgba("#f472b6"), font=f_label)
    draw.text((px1 + 34, py1 + 206), "ss03", fill=hex_rgba("#64748b"), font=f_label)
    cell_w = (px2 - px1 - 210) / len(cursive_chars)
    for idx, ch in enumerate(cursive_chars):
        cx = px1 + 185 + idx * cell_w + cell_w / 2.0
        gn_cur = IT_CMAP[ord(ch)]
        gn_ob = f"{gn_cur}.ss03"
        paste_glyph_run(img, [gn_cur], cx, py1 + 132, px_per_em=78, color="#fce7f3", italic=True, align="center")
        paste_glyph_run(img, [gn_ob], cx, py1 + 232, px_per_em=78, color="#64748b", italic=True, align="center")
        draw = ImageDraw.Draw(img)
        cv_label = f"cv{30 + idx}"
        lw = draw.textlength(cv_label, font=f_small)
        draw.text((cx - lw / 2.0, py1 + 268), cv_label, fill=hex_rgba("#475569"), font=f_small)

    # Panel B (Full width): Cursive Italic ligature cards (9 samples)
    lb_x1, lb_y1, lb_x2, lb_y2 = pad_x, 526, W - pad_x, 820
    draw.rounded_rectangle((lb_x1, lb_y1, lb_x2, lb_y2), radius=28, fill=hex_rgba("#111827"), outline=hex_rgba("#334155"), width=2)
    draw.rounded_rectangle((lb_x1 + 32, lb_y1 + 28, lb_x1 + 50, lb_y1 + 46), radius=4, fill=hex_rgba("#38bdf8"))
    draw.text((lb_x1 + 64, lb_y1 + 22), "CURSIVE ITALIC LETTER LIGATURES (fi / ffi / ft / tf / ff / tt  &  *l)", fill=hex_rgba("#e2e8f0"), font=f_sec)

    it_lig_cards = [
        ("fi", "#38bdf8"), ("ffi", "#818cf8"), ("ft", "#34d399"),
        ("tf", "#fbbf24"), ("ff", "#f472b6"), ("tt", "#c084fc"),
        ("Cl", "#2dd4bf"), ("el", "#fb7185"), ("kl", "#60a5fa"),
    ]
    c_gap = 20
    cw = (lb_x2 - lb_x1 - 64 - c_gap * (len(it_lig_cards) - 1)) / len(it_lig_cards)
    cy = lb_y1 + 78
    ch_h = 180
    for idx, (seq, col) in enumerate(it_lig_cards):
        cx1 = lb_x1 + 32 + idx * (cw + c_gap)
        draw = ImageDraw.Draw(img)
        draw.rounded_rectangle((cx1, cy, cx1 + cw, cy + ch_h), radius=20, fill=hex_rgba("#0b1222"), outline=hex_rgba("#1e293b"), width=2)
        gs_list = text_to_glyphs(seq, italic=True, letter_ligs=True)
        paste_glyph_run(img, gs_list, cx1 + cw / 2.0, cy + 102, px_per_em=84, color=col, italic=True, align="center")
        draw = ImageDraw.Draw(img)
        lw = draw.textlength(seq, font=f_small)
        draw.text((cx1 + cw / 2.0 - lw / 2.0, cy + 138), seq, fill=hex_rgba("#94a3b8"), font=f_small)

    # Panel C (Left): Infinite l-chaining & t/f interleaving
    b_x1, b_y1, b_x2, b_y2 = pad_x, 854, 1260, 1388
    draw.rounded_rectangle((b_x1, b_y1, b_x2, b_y2), radius=28, fill=hex_rgba("#111827"), outline=hex_rgba("#334155"), width=2)
    draw.rounded_rectangle((b_x1 + 32, b_y1 + 28, b_x1 + 50, b_y1 + 46), radius=4, fill=hex_rgba("#fbbf24"))
    draw.text((b_x1 + 64, b_y1 + 22), "INFINITE l-CHAINING & t/f INTERLEAVING", fill=hex_rgba("#e2e8f0"), font=f_sec)

    chains = [
        ("allll", "#38bdf8", "al_open + l_mid + l_end"),
        ("Cllll", "#818cf8", "Cl_open + l_mid + l_end"),
        ("ellll", "#34d399", "el_open + l_mid + l_end"),
        ("kllll", "#c084fc", "kl_open + l_mid + l_end"),
        ("ftftf", "#fbbf24", "f_start + t_mid + ..."),
        ("tftftf", "#fb7185", "t_start + f_mid + ..."),
    ]
    for r_i, (word, col, desc) in enumerate(chains):
        row_top = b_y1 + 74 + r_i * 73
        ry = row_top + 54
        if r_i > 0:
            draw.line([(b_x1 + 32, row_top), (b_x2 - 32, row_top)], fill=hex_rgba("#1e293b"), width=2)
        gs_list = text_to_glyphs(word, italic=True, letter_ligs=True)
        paste_glyph_run(img, gs_list, b_x1 + 42, ry, px_per_em=56, color=col, italic=True)
        draw = ImageDraw.Draw(img)
        lw = draw.textlength(desc, font=f_small)
        draw.text((b_x2 - 38 - lw, row_top + 25), desc, fill=hex_rgba("#64748b"), font=f_small)

    # Panel D (Right): Style Toggles
    c_x1, c_y1, c_x2, c_y2 = 1300, 854, W - pad_x, 1388
    draw.rounded_rectangle((c_x1, c_y1, c_x2, c_y2), radius=28, fill=hex_rgba("#111827"), outline=hex_rgba("#334155"), width=2)
    draw.rounded_rectangle((c_x1 + 32, c_y1 + 28, c_x1 + 50, c_y1 + 46), radius=4, fill=hex_rgba("#34d399"))
    draw.text((c_x1 + 64, c_y1 + 22), "FEATURE TOGGLES: DEFAULT vs ss04 vs ss03", fill=hex_rgba("#e2e8f0"), font=f_sec)

    modes = [
        ("Italic Default  (liga ON)", "affinity filter", True, False, True, "#34d399"),
        ("Italic + ss04  (no letter ligas)", "affinity filter", True, False, False, "#38bdf8"),
        ("Italic + ss03  (oblique + upright)", "affinity filter", True, True, True, "#fbbf24"),
        ("Regular Default  (upright ligas)", "affinity filter", False, False, True, "#a5b4fc"),
    ]
    for m_i, (lbl, sample, is_it, is_ss03, use_lig, col) in enumerate(modes):
        row_top = c_y1 + 76 + m_i * 110
        if m_i > 0:
            draw.line([(c_x1 + 32, row_top), (c_x2 - 32, row_top)], fill=hex_rgba("#1e293b"), width=2)
        draw.text((c_x1 + 36, row_top + 12), lbl, fill=hex_rgba("#94a3b8"), font=f_small)
        gs_list = text_to_glyphs(sample, italic=is_it, ss03=is_ss03, letter_ligs=use_lig)
        paste_glyph_run(img, gs_list, c_x1 + 36, row_top + 84, px_per_em=56, color=col, italic=is_it)
        draw = ImageDraw.Draw(img)

    p = OUT_DIR / "cursive-showcase.png"
    img.save(p)
    print(f"OK: {p} ({p.stat().st_size} bytes)")


# ---------------- 4. Code Editor Preview + Brief Charset Strip (2560 x 1180, 2x Retina) ----------------
def make_code():
    W, H = 2560, 1180
    img = Image.new("RGBA", (W, H), hex_rgba("#e2e8f0"))
    draw = ImageDraw.Draw(img)

    for y in range(H):
        t = y / H
        r = int(224 + (214 - 224) * t)
        g = int(231 + (222 - 231) * t)
        b = int(255 + (242 - 255) * t)
        draw.line([(0, y), (W, y)], fill=(r, g, b, 255))

    pad_x, pad_y = 84, 60
    draw.rounded_rectangle((pad_x, pad_y, W - pad_x, H - pad_y), radius=40, fill=hex_rgba("#0b1120"), outline=hex_rgba("#334155"), width=4)

    # Titlebar
    tb_h = 88
    draw.rounded_rectangle((pad_x, pad_y, W - pad_x, pad_y + tb_h), radius=40, fill=hex_rgba("#111827"))
    draw.rectangle((pad_x + 4, pad_y + tb_h - 36, W - pad_x - 4, pad_y + tb_h), fill=hex_rgba("#111827"))
    draw.line([(pad_x, pad_y + tb_h), (W - pad_x, pad_y + tb_h)], fill=hex_rgba("#1e293b"), width=3)

    for idx, col in enumerate(["#ef4444", "#f59e0b", "#10b981"]):
        cx = pad_x + 44 + idx * 40
        cy = pad_y + tb_h / 2.0
        draw.ellipse((cx - 12, cy - 12, cx + 12, cy + 12), fill=hex_rgba(col))

    f_tb = find_font(MONO_CANDIDATES, 23)
    f_ln = find_font(MONO_CANDIDATES, 23)
    draw.text((pad_x + 176, pad_y + 29), f"pipeline.ts  —  Filide Font v{VERSION}", fill=hex_rgba("#94a3b8"), font=f_tb)
    meta = "calt · liga · rvrn(slnt) · ss03/ss04"
    mw = draw.textlength(meta, font=f_tb)
    draw.text((W - pad_x - mw - 44, pad_y + 29), meta, fill=hex_rgba("#64748b"), font=f_tb)

    lines = [
        [("// Infinite chains:  ", "#64748b", True, True), ("<------>", "#38bdf8", False, False), ("  ", "#64748b", False, False), ("======>", "#818cf8", False, False), ("  ", "#64748b", False, False), ("~~~~~~>", "#34d399", False, False)],
        [("export const ", "#c084fc", True, True), ("filter", "#38bdf8", False, True), (" = (items: ", "#e2e8f0", False, True), ("Cell[]", "#fbbf24", False, True), (") ", "#e2e8f0", False, False), ("==>", "#818cf8", False, False), (" {", "#e2e8f0", False, False)],
        [("  const ", "#c084fc", True, True), ("affinity", "#e2e8f0", True, True), (" = items.", "#e2e8f0", False, False), ("filter", "#38bdf8", False, True), ("(x ", "#e2e8f0", False, False), ("=>", "#818cf8", False, False), (" x.val ", "#e2e8f0", False, False), ("!==", "#f472b6", False, False), (" null);", "#e2e8f0", False, False)],
        [("  // Creative wraps:  ", "#64748b", True, True), ("~~@~~", "#2dd4bf", False, False), ("  ", "#64748b", False, False), ("=||=", "#fb7185", False, False), ("  ", "#64748b", False, False), ("-||-", "#fbbf24", False, False)],
        [("  return ", "#c084fc", True, True), ("affinity.length ", "#e2e8f0", False, True), ("<=<", "#a78bfa", False, False), (" 0xFF", "#fbbf24", False, False), (" && ", "#f472b6", False, False), ("flag ", "#e2e8f0", False, True), ("=/=", "#fbbf24", False, False), (" false;", "#e2e8f0", False, False)],
        [("}", "#e2e8f0", False, False)],
        [("  ", "#000000", False, False)],
        [("function ", "#c084fc", True, True), ("stream", "#38bdf8", False, True), ("(tag: ", "#e2e8f0", False, False), ("string", "#34d399", True, True), (") ", "#e2e8f0", False, False), ("-->", "#38bdf8", False, False), (" ", "#e2e8f0", False, False), ("string", "#34d399", True, True), (" {", "#e2e8f0", False, False)],
        [("  const ", "#c084fc", True, True), ("path", "#e2e8f0", True, True), (" = ", "#e2e8f0", False, False), ("\"#(\" ", "#34d399", False, False), ("<~>", "#38bdf8", False, False), (" \"#)\"", "#34d399", False, False), (";", "#e2e8f0", False, False), ("  // allll ftftf ffi", "#64748b", True, True)],
        [("  return ", "#c084fc", True, True), ("`${tag} ", "#34d399", False, False), ("==>>", "#818cf8", False, False), (" ${path}`", "#34d399", False, False), (";", "#e2e8f0", False, False), ("  // Cllll", "#64748b", True, True)],
        [("}", "#e2e8f0", False, False)],
    ]

    px_em = 46
    cell_px = px_em * 0.6
    start_y = pad_y + tb_h + 78
    row_h = 74
    code_x0 = pad_x + 128

    for idx, segs in enumerate(lines):
        baseline_y = start_y + idx * row_h
        ln_str = str(idx + 1)
        draw = ImageDraw.Draw(img)
        lw = draw.textlength(ln_str, font=f_ln)
        draw.text((pad_x + 84 - lw, baseline_y - 30), ln_str, fill=hex_rgba("#475569"), font=f_ln)

        cx = code_x0
        for text, col, is_it, use_lig in segs:
            if not text.strip() and text == "  ":
                cx += len(text) * cell_px
                continue
            gs_list = text_to_glyphs(text, italic=is_it, letter_ligs=use_lig)
            adv_px = paste_glyph_run(img, gs_list, cx, baseline_y, px_per_em=px_em, color=col, italic=is_it)
            cx += adv_px

    # Clean minimal charset footer strip
    sb_h = 62
    draw = ImageDraw.Draw(img)
    draw.rectangle((pad_x + 4, H - pad_y - sb_h, W - pad_x - 4, H - pad_y - 28), fill=hex_rgba("#111827"))
    draw.rounded_rectangle((pad_x + 4, H - pad_y - sb_h, W - pad_x - 4, H - pad_y - 4), radius=36, fill=hex_rgba("#111827"))
    draw.line([(pad_x, H - pad_y - sb_h), (W - pad_x, H - pad_y - sb_h)], fill=hex_rgba("#1e293b"), width=2)
    left_info = f"Charset ({CHAR_COUNT}): ASCII · Latin-1 · Greek · Math · Box 128 · Blocks 32 · Braille 256 · Powerline · Fullwidth 116"
    draw.text((pad_x + 40, H - pad_y - sb_h + 18), left_info, fill=hex_rgba("#94a3b8"), font=f_tb)
    st_r = "VF wght 300..700 / slnt -10..0"
    srw = draw.textlength(st_r, font=f_tb)
    draw.text((W - pad_x - srw - 40, H - pad_y - sb_h + 18), st_r, fill=hex_rgba("#38bdf8"), font=f_tb)

    p = OUT_DIR / "code-preview.png"
    img.save(p)
    print(f"OK: {p} ({p.stat().st_size} bytes)")




# ---------------- 5. Charset & Tuned Alternates Showcase (2560 x 1460, 2x Retina) ----------------
def make_charset():
    W, H = 2560, 1460
    img = Image.new("RGBA", (W, H), hex_rgba("#0f172a"))
    draw = ImageDraw.Draw(img)

    grid_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(grid_layer)
    for gx in range(0, W, 80):
        gdraw.line([(gx, 0), (gx, H)], fill=(148, 163, 184, 16), width=1)
    for gy in range(0, H, 80):
        gdraw.line([(0, gy), (W, gy)], fill=(148, 163, 184, 16), width=1)
    img = Image.alpha_composite(img, grid_layer)
    draw = ImageDraw.Draw(img)

    f_title = find_font(SANS_BOLD_CANDIDATES, 44)
    f_sub = find_font(SANS_CANDIDATES, 24)
    f_tag = find_font(SANS_BOLD_CANDIDATES, 22)
    f_sec = find_font(SANS_BOLD_CANDIDATES, 22)
    f_small = find_font(MONO_CANDIDATES, 19)
    f_lbl = find_font(SANS_BOLD_CANDIDATES, 18)

    pad_x = 80
    draw.text((pad_x, 50), "Character Set & Hand-Tuned Alternates", fill=hex_rgba("#f8fafc"), font=f_title)
    draw.text((pad_x, 108), "Brief overview of terminal/math glyph coverage and OpenType character variants (zero, ss01-ss02, cv04-cv10)", fill=hex_rgba("#94a3b8"), font=f_sub)
    tag = f"{CHAR_COUNT} Unicode Chars  ·  11 Variants"
    tw = int(draw.textlength(tag, font=f_tag))
    draw.rounded_rectangle((W - pad_x - tw - 52, 62, W - pad_x, 118), radius=28, fill=hex_rgba("#1e1b4b"), outline=hex_rgba("#6366f1", 150), width=2)
    draw.text((W - pad_x - tw - 26, 76), tag, fill=hex_rgba("#c7d2fe"), font=f_tag)
    draw.line([(pad_x, 152), (W - pad_x, 152)], fill=hex_rgba("#334155"), width=2)

    # Panel A: Supported Charset rows
    ax1, ay1, ax2, ay2 = pad_x, 182, W - pad_x, 868
    draw.rounded_rectangle((ax1, ay1, ax2, ay2), radius=28, fill=hex_rgba("#111827"), outline=hex_rgba("#334155"), width=2)
    draw.rounded_rectangle((ax1 + 32, ay1 + 28, ax1 + 50, ay1 + 46), radius=4, fill=hex_rgba("#38bdf8"))
    draw.text((ax1 + 64, ay1 + 22), f"CHARACTER SET OVERVIEW ({CHAR_COUNT} GLYPHS)", fill=hex_rgba("#e2e8f0"), font=f_sec)

    rows = [
        ("ASCII & DIGITS", "ABCDEFGHIJKLMN  abcdefghijklmn  0123456789", "#f8fafc", 50),
        ("GREEK & MATH", "α β γ δ ε λ μ π σ ω Δ Ω   ∑ ∫ ≠ ≤ ≥ ∞ ∀ ∃ ± × ÷ √", "#a5b4fc", 50),
        ("BOX DRAWING (128/128)", "┌─┬─┐ │ ├┼┤ └─┴─┘   ╔═╦═╗ ║ ╠╬╣ ╚═╩═╝", "#38bdf8", 54),
        ("BLOCKS & BRAILLE (32+256)", "▁▂▃▄▅▆▇█ ░▒▓   ⠋⠙⠹⠸⠼⠴⠦⠧⣿", "#34d399", 54),
        ("POWERLINE & CONSOLE UI", "\ue0b0 \ue0b1 \ue0b2 \ue0b3 \ue0b4 \ue0b6   ⌘ ⌥ ⌃ ⌫ ⏎ ⇧   ♠ ♣ ♥ ♦", "#fbbf24", 52),
    ]
    for r_i, (label, sample, col, px_em) in enumerate(rows):
        row_top = ay1 + 80 + r_i * 116
        if r_i > 0:
            draw.line([(ax1 + 32, row_top), (ax2 - 32, row_top)], fill=hex_rgba("#1e293b"), width=2)
        draw.text((ax1 + 38, row_top + 42), label, fill=hex_rgba("#94a3b8"), font=f_lbl)
        # Render actual glyphs (preserve spaces neatly)
        cx = ax1 + 400
        baseline_y = row_top + 74
        for ch in sample:
            if ch == " ":
                cx += px_em * 0.42
                continue
            gn = REG_CMAP.get(ord(ch))
            if gn:
                adv = paste_glyph_run(img, [gn], cx, baseline_y, px_per_em=px_em, color=col, italic=False)
                cx += adv
        draw = ImageDraw.Draw(img)

    # Panel B: Hand-tuned OpenType Variants (Default vs Alternate)
    bx1, by1, bx2, by2 = pad_x, 902, W - pad_x, 1388
    draw.rounded_rectangle((bx1, by1, bx2, by2), radius=28, fill=hex_rgba("#111827"), outline=hex_rgba("#334155"), width=2)
    draw.rounded_rectangle((bx1 + 32, by1 + 28, bx1 + 50, by1 + 46), radius=4, fill=hex_rgba("#fb7185"))
    draw.text((bx1 + 64, by1 + 22), "HAND-TUNED ALTERNATES & OPENTYPE VARIANTS (DEFAULT  →  ALT)", fill=hex_rgba("#e2e8f0"), font=f_sec)

    variants = [
        ("zero", "uni0030", "uni0030.zero", "0 dotted"),
        ("ss01", "uni0030", "uni0030.plain", "0 plain"),
        ("ss02", "uni0061", "uni0061.ss02", "a double"),
        ("ss02", "uni0067", "uni0067.ss02", "g double"),
        ("cv04", "uni0031", "uni0031.cv04", "1 bare"),
        ("cv05", "uni0069", "uni0069.cv05", "i serif"),
        ("cv06", "uni006C", "uni006C.cv06", "l straight"),
        ("cv07", "uni0034", "uni0034.cv07", "4 open"),
        ("cv08", "uni0037", "uni0037.cv08", "7 barred"),
        ("cv09", "uni0033", "uni0033.cv09", "3 flat"),
        ("cv10", "uni002A", "uni002A.cv10", "* centered"),
    ]
    c_gap = 18
    cw = (bx2 - bx1 - 64 - c_gap * (len(variants) - 1)) / len(variants)
    cy = by1 + 88
    ch_h = 330
    for idx, (feat, g_def, g_alt, desc) in enumerate(variants):
        cx1 = bx1 + 32 + idx * (cw + c_gap)
        cx_mid = cx1 + cw / 2.0
        draw = ImageDraw.Draw(img)
        draw.rounded_rectangle((cx1, cy, cx1 + cw, cy + ch_h), radius=20, fill=hex_rgba("#0b1222"), outline=hex_rgba("#1e293b"), width=2)
        draw.text((cx_mid - draw.textlength(feat, font=f_small) / 2.0, cy + 18), feat, fill=hex_rgba("#fb7185"), font=f_small)
        # Default glyph (muted)
        paste_glyph_run(img, [g_def], cx_mid, cy + 128, px_per_em=78, color="#64748b", italic=False, align="center")
        draw = ImageDraw.Draw(img)
        draw.line([(cx1 + 28, cy + 158), (cx1 + cw - 28, cy + 158)], fill=hex_rgba("#1e293b"), width=2)
        # Alternate glyph (highlighted)
        paste_glyph_run(img, [g_alt], cx_mid, cy + 252, px_per_em=86, color="#f8fafc", italic=False, align="center")
        draw = ImageDraw.Draw(img)
        dw = draw.textlength(desc, font=f_small)
        draw.text((cx_mid - dw / 2.0, cy + 288), desc, fill=hex_rgba("#94a3b8"), font=f_small)

    p = OUT_DIR / "charset-showcase.png"
    img.save(p)
    print(f"OK: {p} ({p.stat().st_size} bytes)")



# ---------------- 6. CJK 2:1 Monospace Editions Showcase (2560 x 1460, 2x Retina) ----------------
def make_cjk():
    editions = [
        (
            "SC  ·  FILIDE FONT SC",
            "WenYuan Rounded SC (wght 350)  ·  GB2312  ·  8,115 glyphs  ·  1.32 MB woff2",
            ROOT / "dist" / "sc" / "FilideFontSC-Regular.ttf",
            "#38bdf8",
            "#bae6fd",
            "你好世界，圆角等宽编程字体。永和九年岁在癸丑「简体」【中文】",
            "口日目国田西白甲申高明时   一二三四五六七八九十   ，。、；：！？・",
        ),
        (
            "TC  ·  FILIDE FONT TC",
            "Chiron GoRound TC (350N)  ·  Big5  ·  14,403 glyphs  ·  2.77 MB woff2",
            ROOT / "dist" / "tc" / "FilideFontTC-Regular.ttf",
            "#34d399",
            "#a7f3d0",
            "你好世界，圓角等寬程式字體。永和九年歲在癸丑「繁體」【中文】",
            "口日目國田西白甲申高明時   壹貳參肆伍陸柒捌玖拾   ，。、；：！？・",
        ),
        (
            "JP  ·  FILIDE FONT JP",
            "Resource Han Rounded JP (H/V trimmed)  ·  JIS  ·  7,887 glyphs  ·  1.12 MB woff2",
            ROOT / "dist" / "jp" / "FilideFontJP-Regular.ttf",
            "#fbbf24",
            "#fde68a",
            "こんにちは、丸ゴシック等幅書体。吾輩は猫である「日本語」【仮名】",
            "あいうえお かきくけこ   アイウエオ カキクケコ   口日目国田高明時",
        ),
        (
            "KR  ·  FILIDE FONT KR",
            "Resource Han Rounded KR (H/V trimmed)  ·  Korean  ·  17,238 glyphs  ·  1.42 MB woff2",
            ROOT / "dist" / "kr" / "FilideFontKR-Regular.ttf",
            "#c084fc",
            "#e9d5ff",
            "안녕하세요, 둥근 고정폭 서체. 가나다라마바사아자차카타파하【한국어】",
            "가나다라마 바사아자차   고동둥근문자글꼴정렬   口日目國田高明時",
        ),
    ]
    if not all(e[2].exists() for e in editions):
        print("SKIP: cjk-showcase.png (dist/{sc,tc,jp,kr} TTFs missing)")
        return

    W, H = 2560, 1460
    img = Image.new("RGBA", (W, H), hex_rgba("#0f172a"))
    grid_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(grid_layer)
    for gx in range(0, W, 80):
        gdraw.line([(gx, 0), (gx, H)], fill=(148, 163, 184, 16), width=1)
    for gy in range(0, H, 80):
        gdraw.line([(0, gy), (W, gy)], fill=(148, 163, 184, 16), width=1)
    img = Image.alpha_composite(img, grid_layer)
    draw = ImageDraw.Draw(img)

    f_title = find_font(SANS_BOLD_CANDIDATES, 44)
    f_sub = find_font(SANS_CANDIDATES, 24)
    f_tag = find_font(SANS_BOLD_CANDIDATES, 22)
    f_sec = find_font(SANS_BOLD_CANDIDATES, 22)
    f_meta = find_font(MONO_CANDIDATES, 19)

    pad_x = 80
    draw.text((pad_x, 50), "CJK 2:1 Monospace Editions", fill=hex_rgba("#f8fafc"), font=f_title)
    draw.text((pad_x, 108), "Filide Font paired with rounded SC / TC / JP / KR glyphs on a strict 1200 / 600 grid (pure CJK showcase)", fill=hex_rgba("#94a3b8"), font=f_sub)
    tag = f"v{VERSION}  ·  4 Regions  ·  2:1 Grid"
    tw = int(draw.textlength(tag, font=f_tag))
    draw.rounded_rectangle((W - pad_x - tw - 52, 62, W - pad_x, 118), radius=28, fill=hex_rgba("#1e1b4b"), outline=hex_rgba("#6366f1", 150), width=2)
    draw.text((W - pad_x - tw - 26, 76), tag, fill=hex_rgba("#c7d2fe"), font=f_tag)
    draw.line([(pad_x, 152), (W - pad_x, 152)], fill=hex_rgba("#334155"), width=2)

    y_top = 182
    card_h = 282
    gap = 26
    for i, (label, meta, ttf_path, accent, sub_col, line1, line2) in enumerate(editions):
        y1 = y_top + i * (card_h + gap)
        y2 = y1 + card_h
        x1, x2 = pad_x, W - pad_x

        draw.rounded_rectangle((x1, y1, x2, y2), radius=28, fill=hex_rgba("#111827"), outline=hex_rgba("#334155"), width=2)
        draw.rounded_rectangle((x1 + 32, y1 + 26, x1 + 50, y1 + 44), radius=4, fill=hex_rgba(accent))
        draw.text((x1 + 64, y1 + 20), label, fill=hex_rgba("#e2e8f0"), font=f_sec)
        mw = draw.textlength(meta, font=f_meta)
        draw.text((x2 - 36 - mw, y1 + 23), meta, fill=hex_rgba("#94a3b8"), font=f_meta)

        # Inner sample box
        ix1, iy1, ix2, iy2 = x1 + 28, y1 + 68, x2 - 28, y2 - 24
        draw.rounded_rectangle((ix1, iy1, ix2, iy2), radius=20, fill=hex_rgba("#0b1222"), outline=hex_rgba("#1e293b"), width=2)

        f_main = ImageFont.truetype(str(ttf_path), 56)
        f_sub_cjk = ImageFont.truetype(str(ttf_path), 46)
        draw.text((ix1 + 36, iy1 + 24), line1, fill=hex_rgba("#f8fafc"), font=f_main)
        draw.line([(ix1 + 32, iy1 + 104), (ix2 - 32, iy1 + 104)], fill=hex_rgba("#1e293b"), width=2)
        draw.text((ix1 + 36, iy1 + 122), line2, fill=hex_rgba(sub_col), font=f_sub_cjk)

    out_p = OUT_DIR / "cjk-showcase.png"
    img.save(out_p)
    print(f"OK: {out_p} ({out_p.stat().st_size} bytes)")


# ---------------- 7. Nerd Font Editions Showcase (2560 x 1460, 2x Retina) ----------------
def make_nf():
    nf_ttf = ROOT / "dist" / "nf" / "FilideFontNF-Regular.ttf"
    nfm_ttf = ROOT / "dist" / "nfm" / "FilideFontNFM-Regular.ttf"
    if not nf_ttf.exists() or not nfm_ttf.exists():
        print("SKIP: nf-showcase.png (dist/{nf,nfm} TTFs missing)")
        return

    W, H = 2560, 1460
    img = Image.new("RGBA", (W, H), hex_rgba("#0f172a"))
    grid_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gdraw = ImageDraw.Draw(grid_layer)
    for gx in range(0, W, 80):
        gdraw.line([(gx, 0), (gx, H)], fill=(148, 163, 184, 16), width=1)
    for gy in range(0, H, 80):
        gdraw.line([(0, gy), (W, gy)], fill=(148, 163, 184, 16), width=1)
    img = Image.alpha_composite(img, grid_layer)
    draw = ImageDraw.Draw(img)

    f_title = find_font(SANS_BOLD_CANDIDATES, 44)
    f_sub = find_font(SANS_CANDIDATES, 24)
    f_tag = find_font(SANS_BOLD_CANDIDATES, 22)
    f_sec = find_font(SANS_BOLD_CANDIDATES, 22)
    f_small = find_font(MONO_CANDIDATES, 17)
    f_meta = find_font(MONO_CANDIDATES, 19)

    pad_x = 80
    draw.text((pad_x, 50), "Nerd Font Editions (NF / NFM)", fill=hex_rgba("#f8fafc"), font=f_title)
    draw.text((pad_x, 108), f"Nerd Fonts v3.5.1 symbols merged with all {CHAR_COUNT:,} original Filide glyphs & 37 GSUB features", fill=hex_rgba("#94a3b8"), font=f_sub)
    tag = f"v{VERSION}  ·  NF v3.5.1  ·  +10,594 Icons"
    tw = int(draw.textlength(tag, font=f_tag))
    draw.rounded_rectangle((W - pad_x - tw - 52, 62, W - pad_x, 118), radius=28, fill=hex_rgba("#1e1b4b"), outline=hex_rgba("#6366f1", 150), width=2)
    draw.text((W - pad_x - tw - 26, 76), tag, fill=hex_rgba("#c7d2fe"), font=f_tag)
    draw.line([(pad_x, 152), (W - pad_x, 152)], fill=hex_rgba("#334155"), width=2)

    # Panel A: Icon grid
    ax1, ay1, ax2, ay2 = pad_x, 182, W - pad_x, 668
    draw.rounded_rectangle((ax1, ay1, ax2, ay2), radius=28, fill=hex_rgba("#111827"), outline=hex_rgba("#334155"), width=2)
    draw.rounded_rectangle((ax1 + 32, ay1 + 26, ax1 + 50, ay1 + 44), radius=4, fill=hex_rgba("#38bdf8"))
    draw.text((ax1 + 64, ay1 + 20), "HIGH-FREQUENCY DEVELOPER ICONS (FILIDE FONT NF  ·  2:1 CELL 1200 / ICON 900)", fill=hex_rgba("#e2e8f0"), font=f_sec)

    icons = [
        ("folder", 0xF07B, "#38bdf8"), ("open", 0xF07C, "#38bdf8"), ("branch", 0xE725, "#fb923c"), ("commit", 0xF417, "#fb923c"),
        ("lock", 0xF023, "#fbbf24"), ("gear", 0xF013, "#cbd5e1"), ("search", 0xF002, "#cbd5e1"), ("term", 0xF120, "#34d399"),
        ("warn", 0xF071, "#fbbf24"), ("check", 0xF00C, "#34d399"), ("clock", 0xF017, "#94a3b8"), ("cloud", 0xF0C2, "#7dd3fc"),
        ("star", 0xF005, "#fbbf24"), ("fire", 0xF06D, "#fb7185"), ("bug", 0xF188, "#f43f5e"), ("db", 0xF1C0, "#818cf8"),
        ("python", 0xE73C, "#facc15"), ("rust", 0xE7A8, "#fb923c"), ("js", 0xE74E, "#fde047"), ("ts", 0xE628, "#38bdf8"),
        ("go", 0xE627, "#22d3ee"), ("docker", 0xF308, "#38bdf8"), ("linux", 0xF17C, "#e2e8f0"), ("github", 0xF09B, "#e2e8f0"),
        ("arch", 0xF303, "#38bdf8"), ("apple", 0xF179, "#e2e8f0"), ("vim", 0xE62B, "#34d399"), ("node", 0xE718, "#4ade80"),
        ("file", 0xF15B, "#cbd5e1"), ("code", 0xF121, "#a5b4fc"), ("link", 0xF0C1, "#7dd3fc"), ("bolt", 0xF0E7, "#fbbf24"),
    ]
    f_icon = ImageFont.truetype(str(nf_ttf), 56)
    cols = 16
    c_gap = 14
    r_gap = 16
    inner_w = ax2 - ax1 - 64
    cw = (inner_w - c_gap * (cols - 1)) / cols
    ch_h = 176
    for idx, (name, cp, col) in enumerate(icons):
        r, c = divmod(idx, cols)
        cx1 = ax1 + 32 + c * (cw + c_gap)
        cy1 = ay1 + 78 + r * (ch_h + r_gap)
        cx_mid = cx1 + cw / 2.0
        draw.rounded_rectangle((cx1, cy1, cx1 + cw, cy1 + ch_h), radius=18, fill=hex_rgba("#0b1222"), outline=hex_rgba("#1e293b"), width=2)
        sym = chr(cp)
        bbox = draw.textbbox((0, 0), sym, font=f_icon)
        sw, sh = bbox[2] - bbox[0], bbox[3] - bbox[1]
        draw.text((cx_mid - sw / 2.0 - bbox[0], cy1 + 66 - sh / 2.0 - bbox[1]), sym, fill=hex_rgba(col), font=f_icon)
        lw = draw.textlength(name, font=f_small)
        draw.text((cx_mid - lw / 2.0, cy1 + 132), name, fill=hex_rgba("#94a3b8"), font=f_small)

    # Bottom dual cards: NF (no space after icons) vs NFM (1 space after icons)
    card_w = (W - pad_x * 2 - 40) // 2
    by1, by2 = 702, 1388

    def draw_terminal_card(x1, accent, title_text, badge_text, ttf_path, rows):
        x2 = x1 + card_w
        draw.rounded_rectangle((x1, by1, x2, by2), radius=28, fill=hex_rgba("#111827"), outline=hex_rgba("#334155"), width=2)
        draw.rounded_rectangle((x1 + 32, by1 + 26, x1 + 50, by1 + 44), radius=4, fill=hex_rgba(accent))
        draw.text((x1 + 64, by1 + 20), title_text, fill=hex_rgba("#e2e8f0"), font=f_sec)
        bw = draw.textlength(badge_text, font=f_meta)
        draw.text((x2 - 36 - bw, by1 + 23), badge_text, fill=hex_rgba(accent), font=f_meta)

        ix1, iy1, ix2, iy2 = x1 + 28, by1 + 68, x2 - 28, by2 - 28
        draw.rounded_rectangle((ix1, iy1, ix2, iy2), radius=20, fill=hex_rgba("#0b1222"), outline=hex_rgba("#1e293b"), width=2)
        # Mini window dots
        for d_i, d_col in enumerate(["#ef4444", "#f59e0b", "#10b981"]):
            cx = ix1 + 30 + d_i * 26
            cy = iy1 + 28
            draw.ellipse((cx - 7, cy - 7, cx + 7, cy + 7), fill=hex_rgba(d_col))
        draw.line([(ix1 + 20, iy1 + 54), (ix2 - 20, iy1 + 54)], fill=hex_rgba("#1e293b"), width=2)

        f_term = ImageFont.truetype(str(ttf_path), 36)
        y_cur = iy1 + 70
        for segs, line_gap in rows:
            cx = ix1 + 36
            for txt, col in segs:
                draw.text((cx, y_cur), txt, fill=hex_rgba(col), font=f_term)
                cx += draw.textlength(txt, font=f_term)
            y_cur += line_gap

    nf_rows = [
        ([(chr(0xF303), "#38bdf8"), ("~/Filide-Font  ", "#e2e8f0"), (chr(0xE725), "#fb923c"), ("main", "#fb923c")], 52),
        ([(chr(0xF00C), "#34d399"), ("$ eza --icons (no space)", "#94a3b8")], 68),
        ([(chr(0xF07B), "#38bdf8"), ("src/         ", "#e2e8f0"), (chr(0xF07B), "#38bdf8"), ("scripts/", "#e2e8f0")], 50),
        ([(chr(0xF07B), "#38bdf8"), ("images/      ", "#e2e8f0"), (chr(0xF07B), "#38bdf8"), ("dist/", "#e2e8f0")], 50),
        ([(chr(0xE73C), "#facc15"), ("build.py     ", "#e2e8f0"), (chr(0xE73C), "#facc15"), ("build_nf.py", "#e2e8f0")], 50),
        ([(chr(0xE7A8), "#fb923c"), ("Cargo.toml   ", "#e2e8f0"), (chr(0xE628), "#38bdf8"), ("app.ts", "#e2e8f0")], 50),
        ([(chr(0xF308), "#38bdf8"), ("Dockerfile   ", "#e2e8f0"), (chr(0xF023), "#fbbf24"), ("LICENSE", "#e2e8f0")], 68),
        ([(chr(0xF06D), "#fb7185"), ("Chains:      ", "#94a3b8"), ("[" + chr(0xF07B) + chr(0xE725) + chr(0xE7A8) + chr(0xE628) + chr(0xF023) + chr(0xF013) + chr(0xF071) + chr(0xF00C) + "]", "#e2e8f0")], 52),
        ([(chr(0xF0C2), "#7dd3fc"), ("Ideal for:   ", "#94a3b8"), ("IDE, GUI & spaced terminals", "#cbd5e1")], 48),
    ]
    nfm_rows = [
        ([(chr(0xF303), "#38bdf8"), (" ~/Filide-Font  ", "#e2e8f0"), (chr(0xE725), "#fb923c"), (" main", "#fb923c")], 52),
        ([(chr(0xF00C), "#34d399"), (" $ tmux / statusline (with space)", "#94a3b8")], 68),
        ([(chr(0xF07B), "#38bdf8"), (" src/         ", "#e2e8f0"), (chr(0xF07B), "#38bdf8"), (" scripts/", "#e2e8f0")], 50),
        ([(chr(0xF07B), "#38bdf8"), (" images/      ", "#e2e8f0"), (chr(0xF07B), "#38bdf8"), (" dist/", "#e2e8f0")], 50),
        ([(chr(0xE73C), "#facc15"), (" build.py     ", "#e2e8f0"), (chr(0xE73C), "#facc15"), (" build_nf.py", "#e2e8f0")], 50),
        ([(chr(0xE7A8), "#fb923c"), (" Cargo.toml   ", "#e2e8f0"), (chr(0xE628), "#38bdf8"), (" app.ts", "#e2e8f0")], 50),
        ([(chr(0xF308), "#38bdf8"), (" Dockerfile   ", "#e2e8f0"), (chr(0xF023), "#fbbf24"), (" LICENSE", "#e2e8f0")], 68),
        ([(chr(0xF06D), "#fb7185"), (" Chains:      ", "#94a3b8"), ("[" + chr(0xF07B) + chr(0xE725) + chr(0xE7A8) + chr(0xE628) + chr(0xF023) + chr(0xF013) + chr(0xF071) + chr(0xF00C) + "]", "#e2e8f0")], 52),
        ([(chr(0xF0C2), "#7dd3fc"), (" Ideal for:   ", "#94a3b8"), ("strict wcwidth=1 terminals", "#cbd5e1")], 48),
    ]

    draw_terminal_card(pad_x, "#34d399", "FILIDE FONT NF", "1200 / 900  ·  Recommended", nf_ttf, nf_rows)
    draw_terminal_card(pad_x + card_w + 40, "#818cf8", "FILIDE FONT NFM", "600 / 600  ·  Single-Cell", nfm_ttf, nfm_rows)

    out_p = OUT_DIR / "nf-showcase.png"
    img.save(out_p)
    print(f"OK: {out_p} ({out_p.stat().st_size} bytes)")


if __name__ == "__main__":
    import sys
    targets = set(sys.argv[1:])
    funcs = {
        "hero": make_hero,
        "ligatures": make_ligatures,
        "cursive": make_cursive,
        "code": make_code,
        "charset": make_charset,
        "cjk": make_cjk,
        "nf": make_nf,
    }
    if not targets:
        for fn in funcs.values():
            fn()
    else:
        for k, fn in funcs.items():
            if k in targets:
                fn()
