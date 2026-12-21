"""Low-level polyline, SVG path, and rounded-stroke geometry helpers."""

import math
from shapely.geometry import LineString, Polygon, MultiPolygon, Point
from shapely.ops import unary_union

from .constants import SCALE, BASELINE_Y, STROKE_RADIUS


def carc(cx, cy, r, start_deg, end_deg, steps=28):
    """Pure circular arc (rx == ry == r). Angles in degrees, SVG y-down (0=R, 90=D, 180=L, 270=U)."""
    pts = []
    for i in range(steps + 1):
        t = start_deg + (end_deg - start_deg) * (i / steps)
        rad = math.radians(t)
        pts.append((cx + r * math.cos(rad), cy + r * math.sin(rad)))
    return pts


def split_strokes_and_dots(polylines):
    """Separate normal stroked paths from isolated dots (rendered as solid filled circles in SVG)."""
    parts = []
    dots = []
    for pl in polylines:
        if not pl:
            continue
        if len(pl) == 1 or (len(pl) == 2 and math.hypot(pl[0][0] - pl[1][0], pl[0][1] - pl[1][1]) < 0.05):
            dots.append([round(pl[0][0], 2), round(pl[0][1], 2)])
            continue
        d = f"M {pl[0][0]:.2f} {pl[0][1]:.2f}"
        for x, y in pl[1:]:
            d += f" L {x:.2f} {y:.2f}"
        if math.hypot(pl[0][0] - pl[-1][0], pl[0][1] - pl[-1][1]) < 1e-3:
            d += " Z"
        parts.append(d)
    return " ".join(parts), dots


def svg_path_from_polylines(polylines):
    d, _ = split_strokes_and_dots(polylines)
    return d



def shift_pl(pls, dx=0.0, dy=0.0):
    return [[(x + dx, y + dy) for (x, y) in pl] for pl in pls]


def polyline_to_font_geom(polylines, slant_deg=0.0, stroke_grid=None):
    shear = math.tan(math.radians(slant_deg)) if slant_deg else 0.0
    r = (stroke_grid / 2.0 if stroke_grid is not None else STROKE_RADIUS) * SCALE
    shapes = []
    for pl in polylines:
        if not pl:
            continue
        pts_font = [
            ((x + (BASELINE_Y - y) * shear) * SCALE, (BASELINE_Y - y) * SCALE)
            for (x, y) in pl
        ]
        if len(pts_font) == 1 or (len(pts_font) == 2 and math.hypot(pts_font[0][0] - pts_font[1][0], pts_font[0][1] - pts_font[1][1]) < 8.0):
            shapes.append(Point(pts_font[0]).buffer(r * 1.36, quad_segs=24))
        else:
            line = LineString(pts_font)
            shapes.append(line.buffer(r, cap_style="round", join_style="round", quad_segs=20))
    if not shapes:
        return None
    merged = unary_union(shapes)
    merged = merged.simplify(1.1, preserve_topology=True)
    return merged


def orient_ring(coords, ccw=True):
    pts = list(coords)
    if len(pts) > 1 and pts[0] == pts[-1]:
        pts = pts[:-1]
    area = 0.0
    n = len(pts)
    for i in range(n):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % n]
        area += (x1 * y2 - x2 * y1)
    is_ccw = area > 0
    if is_ccw != ccw:
        pts.reverse()
    return [(int(round(x)), int(round(y))) for x, y in pts]

