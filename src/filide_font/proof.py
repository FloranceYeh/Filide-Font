"""Optional proof sheet renderer for quick visual regression checks."""

from PIL import Image, ImageDraw
from shapely.geometry import LineString
from shapely.ops import unary_union


def render_v2_focus_proof(ligs, tiles, out_png):
    img = Image.new("RGB", (1100, 480), (248, 250, 252))
    draw = ImageDraw.Draw(img)
    ink = (15, 23, 42)
    accent = (79, 70, 229)

    def draw_pls(pls, ox, oy, scale):
        sw = max(2, int(round(STROKE * scale)))
        for pl in pls:
            pts = [(ox + x * scale, oy + y * scale) for (x, y) in pl]
            draw.line(pts, fill=ink, width=sw, joint="curve")
            rad = sw / 2.0
            for px, py in (pts[0], pts[-1]):
                draw.ellipse([px - rad, py - rad, px + rad, py + rad], fill=ink)

    samples = [
        ("~>  (zero overlap)", ligs["~>"], 40, 40, 4.2),
        ("<~  (zero overlap)", ligs["<~"], 340, 40, 4.2),
        ("~~> (zero overlap)", ligs["~~>"], 640, 40, 4.2),
        ("### (connected rails)", ligs["###"], 40, 185, 4.0),
        ("##### (5x infinite chain)",
         tiles["hash_start"] + shift_pl(tiles["hash_mid"], 12) + shift_pl(tiles["hash_mid"], 24) + shift_pl(tiles["hash_mid"], 36) + shift_pl(tiles["hash_end"], 48),
         380, 185, 4.0),
        ("-------- (8x hyphen chain)",
         tiles["hyphen_start"] + sum((shift_pl(tiles["hyphen_mid"], 12 * i) for i in range(1, 7)), []) + shift_pl(tiles["hyphen_end"], 84),
         40, 330, 3.8),
        ("====== (6x equal chain)",
         tiles["equal_start"] + sum((shift_pl(tiles["equal_mid"], 12 * i) for i in range(1, 5)), []) + shift_pl(tiles["equal_end"], 60),
         560, 330, 3.8),
    ]
    for label, pls, ox, oy, sc in samples:
        draw.text((ox, oy - 14), label, fill=accent)
