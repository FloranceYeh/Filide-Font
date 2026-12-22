#!/usr/bin/env python3
"""使用 Pillow（3× 超采样抗锯齿输出 2× Retina 高清分辨率 + 精确圆头端点/圆角连接）渲染 README 展示图片。"""
import json
import math
import re
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from shapely.geometry import LineString, Point
from shapely.ops import unary_union

import subprocess

ROOT = Path(__file__).resolve().parent.parent
TOKENS_JSON = ROOT / "dist" / "showcase_tokens.json"
EXPORT_SCRIPT = ROOT / "scripts" / "export_showcase_tokens.mjs"
if EXPORT_SCRIPT.exists() and (ROOT / "filide-font-specimen.html").exists():
    subprocess.run(["node", str(EXPORT_SCRIPT)], check=True)
elif not TOKENS_JSON.exists():
    raise FileNotFoundError(f"Missing {TOKENS_JSON}; run node scripts/export_showcase_tokens.mjs first.")
DATA = json.loads(TOKENS_JSON.read_text(encoding="utf-8"))
OUT_DIR = ROOT / "images"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def find_font(candidates, size):
    for p in candidates:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


import os

_WIN_FONTS = Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts"
_VERSION_FILE = ROOT / "VERSION"
VERSION = _VERSION_FILE.read_text(encoding="utf-8").strip() if _VERSION_FILE.exists() else "1.0"

SANS_CANDIDATES = [
    # Linux
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    # Windows
    str(_WIN_FONTS / "segoeui.ttf"),
    str(_WIN_FONTS / "arial.ttf"),
    str(_WIN_FONTS / "DejaVuSans.ttf"),
    # macOS
    "/System/Library/Fonts/Supplemental/Arial.ttf",
    "/Library/Fonts/Arial.ttf",
]
SANS_BOLD_CANDIDATES = [
    # Linux
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    # Windows
    str(_WIN_FONTS / "segoeuib.ttf"),
    str(_WIN_FONTS / "arialbd.ttf"),
    str(_WIN_FONTS / "DejaVuSans-Bold.ttf"),
    # macOS
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "/Library/Fonts/Arial Bold.ttf",
]
MONO_CANDIDATES = [
    # Linux
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf",
    # Windows
    str(_WIN_FONTS / "consola.ttf"),
    str(_WIN_FONTS / "lucon.ttf"),
    str(_WIN_FONTS / "cour.ttf"),
    str(_WIN_FONTS / "DejaVuSansMono.ttf"),
    # macOS
    "/System/Library/Fonts/Menlo.ttc",
    "/System/Library/Fonts/Supplemental/Courier New.ttf",
]
MONO_BOLD_CANDIDATES = [
    # Linux
    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf",
    # Windows
    str(_WIN_FONTS / "consolab.ttf"),
    str(_WIN_FONTS / "courbd.ttf"),
    str(_WIN_FONTS / "DejaVuSansMono-Bold.ttf"),
    # macOS
    "/System/Library/Fonts/Supplemental/Courier New Bold.ttf",
]


def hex_rgba(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def parse_svg_path(d):
    """解析 M / L / Z 折线 SVG 路径为子路径列表。"""
    if not d:
        return []
    tokens = re.findall(r"[MLZ]|-?\d+(?:\.\d+)?", d)
    subpaths = []
    cur = []
    i = 0
    cmd = None
    while i < len(tokens):
        t = tokens[i]
        if t in ("M", "L", "Z"):
            cmd = t
            i += 1
            if cmd == "Z":
                if cur:
                    cur.append(cur[0])
                    subpaths.append(cur)
                    cur = []
            continue
        x = float(tokens[i])
        y = float(tokens[i + 1])
        i += 2
        if cmd == "M":
            if cur:
                subpaths.append(cur)
            cur = [(x, y)]
            cmd = "L"
        else:
            cur.append((x, y))
    if cur:
        subpaths.append(cur)
    return subpaths


def draw_shapely_geom(draw, geom, color):
    """将 shapely 合并后的平滑多边形（含镂空孔洞）绘制到画布。"""
    if geom.is_empty:
        return
    gtype = geom.geom_type
    if gtype == "Polygon":
        ext = list(geom.exterior.coords)
        if len(ext) >= 3:
            draw.polygon(ext, fill=color)
        # Note: holes inside stroke loops (like O, a, @) are filled with background only if needed,
        # so for stroked centerlines we simply draw each subpath buffer independently or union non-hole polygons.
        for interior in geom.interiors:
            # 镂空处用透明/背景色挖空：改为逐段渲染独立闭合掩膜以保持绝对锐利
            pass
    elif gtype in ("MultiPolygon", "GeometryCollection"):
        for part in geom.geoms:
            draw_shapely_geom(draw, part, color)


def draw_token_items(draw, items, origin_x, origin_y, scale, stroke_w_units, color_override=None):
    """使用 shapely 对每条笔画做精确圆头/圆角 buffer 并做像素级掩膜渲染，彻底消除连接处鼓包与出头。"""
    base_img = draw._image
    r = (stroke_w_units / 2.0) * scale
    dot_r = 0.68 * stroke_w_units * scale

    for it in items:
        col = hex_rgba(color_override or it.get("color", "#f8fafc"))
        ox = origin_x + it["x"] * scale
        oy = origin_y
        shapes = []
        for sp in parse_svg_path(it.get("d", "")):
            if not sp:
                continue
            pts = [(ox + px * scale, oy + py * scale) for px, py in sp]
            if len(pts) == 1:
                shapes.append(Point(pts[0]).buffer(r, quad_segs=24))
            else:
                shapes.append(LineString(pts).buffer(r, cap_style=1, join_style=1, quad_segs=24))
        for dx, dy in it.get("dots", []):
            cx = ox + dx * scale
            cy = oy + dy * scale
            shapes.append(Point((cx, cy)).buffer(dot_r, quad_segs=24))
        if not shapes:
            continue
        merged = unary_union(shapes)
        # 计算紧凑包围盒，用单通道 alpha mask 正确处理镂空孔洞（O / a / @ / # 等）
        minx, miny, maxx, maxy = merged.bounds
        bx1 = max(0, int(math.floor(minx)) - 2)
        by1 = max(0, int(math.floor(miny)) - 2)
        bx2 = min(base_img.width, int(math.ceil(maxx)) + 2)
        by2 = min(base_img.height, int(math.ceil(maxy)) + 2)
        if bx2 <= bx1 or by2 <= by1:
            continue
        mw, mh = bx2 - bx1, by2 - by1
        mask = Image.new("L", (mw, mh), 0)
        mdraw = ImageDraw.Draw(mask)

        def paint_poly(poly):
            ext = [(x - bx1, y - by1) for x, y in poly.exterior.coords]
            if len(ext) >= 3:
                mdraw.polygon(ext, fill=255)
            for hole in poly.interiors:
                hc = [(x - bx1, y - by1) for x, y in hole.coords]
                if len(hc) >= 3:
                    mdraw.polygon(hc, fill=0)

        if merged.geom_type == "Polygon":
            paint_poly(merged)
        else:
            for part in merged.geoms:
                if part.geom_type == "Polygon":
                    paint_poly(part)

        layer = Image.new("RGBA", (mw, mh), col)
        base_img.paste(layer, (bx1, by1), mask)


# ---------------- 1. Hero Banner (1280 x 430, 2x Retina HD, 3x SS) ----------------
def make_hero():
    SS = 3
    W, H = 1280 * SS, 430 * SS
    img = Image.new("RGBA", (W, H), hex_rgba("#eef2ff"))
    draw = ImageDraw.Draw(img)

    # Outer soft light background gradient
    for y in range(H):
        t = y / H
        r = int(238 + (226 - 238) * t)
        g = int(242 + (232 - 242) * t)
        b = int(255 + (240 - 255) * t)
        draw.line([(0, y), (W, y)], fill=(r, g, b, 255))

    pad = 36 * SS
    card_box = (pad, pad, W - pad, H - pad)
    draw.rounded_rectangle(card_box, radius=28 * SS, fill=hex_rgba("#0f172a"), outline=hex_rgba("#334155"), width=2 * SS)

    # Subtle grid inside card
    grid_step = 38 * SS
    for gx in range(pad + grid_step, W - pad, grid_step):
        draw.line([(gx, pad + 2 * SS), (gx, H - pad - 2 * SS)], fill=(148, 163, 184, 18), width=1)
    for gy in range(pad + grid_step, H - pad, grid_step):
        draw.line([(pad + 2 * SS, gy), (W - pad - 2 * SS, gy)], fill=(148, 163, 184, 18), width=1)

    # Top badge & stats
    f_badge = find_font(SANS_BOLD_CANDIDATES, 13 * SS)
    f_pill = find_font(SANS_CANDIDATES, 12.5 * SS)
    f_sub = find_font(SANS_CANDIDATES, 17.5 * SS)
    f_label = find_font(MONO_CANDIDATES, 11.5 * SS)

    bx, by = pad + 48 * SS, pad + 38 * SS
    badge_text = f"  LUCIDE-INSPIRED ROUNDED MONOSPACE  ·  v{VERSION}"
    bw = int(draw.textlength(badge_text, font=f_badge)) + 34 * SS
    draw.rounded_rectangle((bx, by, bx + bw, by + 30 * SS), radius=15 * SS, fill=hex_rgba("#1e1b4b"), outline=hex_rgba("#6366f1", 120), width=1 * SS)
    draw.ellipse((bx + 14 * SS, by + 11 * SS, bx + 22 * SS, by + 19 * SS), fill=hex_rgba("#818cf8"))
    draw.text((bx + 24 * SS, by + 7 * SS), badge_text, fill=hex_rgba("#c7d2fe"), font=f_badge)

    pills = ["1162 Glyphs", "147 Ligatures", "109 Chaining Tiles"]
    px_cursor = W - pad - 48 * SS
    for text in reversed(pills):
        tw = int(draw.textlength(text, font=f_pill))
        pw = tw + 26 * SS
        draw.rounded_rectangle((px_cursor - pw, by, px_cursor, by + 30 * SS), radius=15 * SS, fill=hex_rgba("#1e293b"), outline=hex_rgba("#475569", 110), width=1 * SS)
        draw.text((px_cursor - pw + 13 * SS, by + 7 * SS), text, fill=hex_rgba("#e2e8f0"), font=f_pill)
        px_cursor -= pw + 10 * SS

    # Hero Title rendered in actual Filide Font!
    title_data = DATA["tokens"]["Filide Font"]
    draw_token_items(draw, title_data["items"], pad + 46 * SS, pad + 76 * SS, scale=4.5 * SS, stroke_w_units=1.75, color_override="#f8fafc")

    # Subtitle
    draw.text(
        (pad + 50 * SS, pad + 192 * SS),
        "Rounded-Stroke Programming Font  ·  OpenType GSUB (liga / calt)  ·  Infinite Chaining",
        fill=hex_rgba("#94a3b8"),
        font=f_sub,
    )

    # Bottom ligature strip
    sx1, sy1, sx2, sy2 = pad + 46 * SS, H - pad - 118 * SS, W - pad - 46 * SS, H - pad - 32 * SS
    draw.rounded_rectangle((sx1, sy1, sx2, sy2), radius=18 * SS, fill=hex_rgba("#0b1222"), outline=hex_rgba("#334155"), width=1 * SS)

    samples = [
        ("----->", "#38bdf8"),
        ("=====>", "#818cf8"),
        ("<=<", "#a78bfa"),
        ("~@~", "#34d399"),
        ("=/-", "#fbbf24"),
        ("-||-", "#f472b6"),
        ("#(", "#fb7185"),
    ]
    slot_w = (sx2 - sx1) / len(samples)
    for idx, (seq, col) in enumerate(samples):
        td = DATA["tokens"][seq]
        cx = sx1 + slot_w * idx + slot_w / 2.0
        sc = 2.0 * SS if td["w"] <= 60 else 1.75 * SS
        tw_px = td["w"] * sc
        draw_token_items(draw, td["items"], cx - tw_px / 2.0, sy1 + 10 * SS, scale=sc, stroke_w_units=1.7, color_override=col)
        lw = draw.textlength(seq, font=f_label)
        draw.text((cx - lw / 2.0, sy2 - 22 * SS), seq, fill=hex_rgba("#94a3b8"), font=f_label)

    out = img.resize((2560, 860), Image.Resampling.LANCZOS)
    p = OUT_DIR / "hero-banner.png"
    out.save(p)
    print(f"OK: {p} ({p.stat().st_size} bytes)")


# ---------------- 2. Ligatures Showcase (1280 x 720, 2x Retina HD, 3x SS) ----------------
def make_ligatures():
    SS = 3
    W, H = 1280 * SS, 720 * SS
    img = Image.new("RGBA", (W, H), hex_rgba("#f8fafc"))
    draw = ImageDraw.Draw(img)

    f_title = find_font(SANS_BOLD_CANDIDATES, 22 * SS)
    f_sub = find_font(SANS_CANDIDATES, 13 * SS)
    f_tag = find_font(SANS_BOLD_CANDIDATES, 12 * SS)
    f_sec = find_font(SANS_BOLD_CANDIDATES, 11.5 * SS)
    f_code = find_font(MONO_CANDIDATES, 11.5 * SS)

    pad_x = 40 * SS
    # Header
    draw.text((pad_x, 28 * SS), "Filide Font  ·  Ligatures & Chaining Overview", fill=hex_rgba("#0f172a"), font=f_title)
    draw.text((pad_x, 58 * SS), "Arrows, flared double-rails, barrier breaks, smooth waves, @ rounded wraps, and bracket ligatures", fill=hex_rgba("#64748b"), font=f_sub)
    tag = "147 Ligatures  ·  109 Chaining Tiles"
    tw = int(draw.textlength(tag, font=f_tag))
    draw.rounded_rectangle((W - pad_x - tw - 28 * SS, 34 * SS, W - pad_x, 64 * SS), radius=15 * SS, fill=hex_rgba("#eef2ff"), outline=hex_rgba("#c7d2fe"), width=1 * SS)
    draw.text((W - pad_x - tw - 14 * SS, 42 * SS), tag, fill=hex_rgba("#4f46e5"), font=f_tag)
    draw.line([(pad_x, 82 * SS), (W - pad_x, 82 * SS)], fill=hex_rgba("#e2e8f0"), width=2)

    groups = [
        ("ARROWS & INFINITE CHAINS", "#2563eb", "#0f172a", ["->", "<--", "----->", "==>", "<=>", "=====>"]),
        ("FLARED DOUBLE-RAIL & OPENINGS", "#7c3aed", "#312e81", ["<=<", ">=>", "==<", "==<<", ">==", "==>>"]),
        ("BARRIERS & MIXED RAILS", "#db2777", "#831843", ["-||-", "~|~", "=||=", "=/-", "-|=", "_/-"]),
        ("SMOOTH WAVES & @ WRAPS", "#059669", "#064e3b", ["~>", "~~>", "~@~", "~~@~~", "-@-", "=@="]),
        ("HASH, BRACKETS & OPERATORS", "#d97706", "#1e293b", ["#(", "(#", "#)", "()", "[]", ":>"]),
    ]

    gap_x = 12 * SS
    card_w = (W - 2 * pad_x - gap_x * 5) / 6.0
    card_h = 84 * SS
    y_cur = 98 * SS

    for sec_title, dot_col, stroke_col, items in groups:
        draw.rounded_rectangle((pad_x, y_cur + 2 * SS, pad_x + 9 * SS, y_cur + 11 * SS), radius=2 * SS, fill=hex_rgba(dot_col))
        draw.text((pad_x + 16 * SS, y_cur - 1 * SS), sec_title, fill=hex_rgba("#475569"), font=f_sec)
        y_cards = y_cur + 20 * SS
        for i, seq in enumerate(items):
            x1 = pad_x + i * (card_w + gap_x)
            draw.rounded_rectangle((x1, y_cards, x1 + card_w, y_cards + card_h), radius=12 * SS, fill=hex_rgba("#ffffff"), outline=hex_rgba("#e2e8f0"), width=1 * SS)
            td = DATA["tokens"][seq]
            max_w_px = card_w - 24 * SS
            sc = min(1.85 * SS, max_w_px / max(1.0, td["w"]))
            tw_px = td["w"] * sc
            th_px = 24 * sc
            ox = x1 + (card_w - tw_px) / 2.0
            oy = y_cards + (56 * SS - th_px) / 2.0 + 2 * SS
            draw_token_items(draw, td["items"], ox, oy, scale=sc, stroke_w_units=1.65, color_override=stroke_col)
            # Label pill
            lw = draw.textlength(seq, font=f_code)
            px1 = x1 + (card_w - lw) / 2.0 - 7 * SS
            draw.rounded_rectangle((px1, y_cards + 58 * SS, px1 + lw + 14 * SS, y_cards + 76 * SS), radius=6 * SS, fill=hex_rgba("#f1f5f9"))
            draw.text((x1 + (card_w - lw) / 2.0, y_cards + 60 * SS), seq, fill=hex_rgba("#475569"), font=f_code)
        y_cur += 120 * SS

    out = img.resize((2560, 1440), Image.Resampling.LANCZOS)
    p = OUT_DIR / "ligatures-showcase.png"
    out.save(p)
    print(f"OK: {p} ({p.stat().st_size} bytes)")


# ---------------- 3. Code Editor Preview (1280 x 540, 2x Retina HD, 3x SS) ----------------
def make_code():
    SS = 3
    W, H = 1280 * SS, 540 * SS
    img = Image.new("RGBA", (W, H), hex_rgba("#e2e8f0"))
    draw = ImageDraw.Draw(img)

    for y in range(H):
        t = y / H
        r = int(224 + (226 - 224) * t)
        g = int(231 + (232 - 231) * t)
        b = int(255 + (240 - 255) * t)
        draw.line([(0, y), (W, y)], fill=(r, g, b, 255))

    pad_x, pad_y = 42 * SS, 32 * SS
    win_box = (pad_x, pad_y, W - pad_x, H - pad_y)
    draw.rounded_rectangle(win_box, radius=20 * SS, fill=hex_rgba("#0b1120"), outline=hex_rgba("#334155"), width=2 * SS)

    # Titlebar
    tb_h = 44 * SS
    draw.rounded_rectangle((pad_x, pad_y, W - pad_x, pad_y + tb_h), radius=20 * SS, fill=hex_rgba("#111827"))
    draw.rectangle((pad_x + 2, pad_y + tb_h - 18 * SS, W - pad_x - 2, pad_y + tb_h), fill=hex_rgba("#111827"))
    draw.line([(pad_x, pad_y + tb_h), (W - pad_x, pad_y + tb_h)], fill=hex_rgba("#1e293b"), width=2)

    for idx, col in enumerate(["#ef4444", "#f59e0b", "#10b981"]):
        cx = pad_x + (22 + idx * 20) * SS
        cy = pad_y + tb_h / 2.0
        draw.ellipse((cx - 6 * SS, cy - 6 * SS, cx + 6 * SS, cy + 6 * SS), fill=hex_rgba(col))

    f_tb = find_font(MONO_CANDIDATES, 12.5 * SS)
    f_ln = find_font(MONO_CANDIDATES, 13 * SS)
    draw.text((pad_x + 88 * SS, pad_y + 14 * SS), f"pipeline.ts  —  Filide Font v{VERSION}", fill=hex_rgba("#94a3b8"), font=f_tb)
    meta = "liga: on  ·  calt: on  ·  12×24 grid"
    mw = draw.textlength(meta, font=f_tb)
    draw.text((W - pad_x - mw - 22 * SS, pad_y + 14 * SS), meta, fill=hex_rgba("#64748b"), font=f_tb)

    # Code lines
    start_y = pad_y + tb_h + 20 * SS
    row_h = 36 * SS
    scale = 1.48 * SS
    for idx, line in enumerate(DATA["codeLines"]):
        ly = start_y + idx * row_h
        ln_str = str(idx + 1)
        lw = draw.textlength(ln_str, font=f_ln)
        draw.text((pad_x + 42 * SS - lw, ly + 8 * SS), ln_str, fill=hex_rgba("#475569"), font=f_ln)
        draw_token_items(draw, line["items"], pad_x + 64 * SS, ly, scale=scale, stroke_w_units=1.6)

    out = img.resize((2560, 1080), Image.Resampling.LANCZOS)
    p = OUT_DIR / "code-preview.png"
    out.save(p)
    print(f"OK: {p} ({p.stat().st_size} bytes)")


if __name__ == "__main__":
    make_hero()
    make_ligatures()
    make_code()
