"""Variable font builder (wght + slnt) using fixed-topology capsule outlines."""

import math
from pathlib import Path
from tempfile import TemporaryDirectory

from fontTools import varLib
from fontTools.designspaceLib import AxisDescriptor, DesignSpaceDocument, InstanceDescriptor, SourceDescriptor
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

from .constants import ADVANCE_UNITS, BASELINE_Y, FONT_VERSION_STR, SCALE, STROKE_GRID, VERSION, VERSION_FLOAT, is_upright_in_italic
from .geometry import orient_ring
from .ttf_builder import build_fea_code, lig_glyph_name

# Fixed contour topology constants (must stay identical across all masters)
HALF_ARC_STEPS = 11  # 12 pts per semicircle -> 24 pts per capsule
DOT_PTS = 24         # 24 pts per circular dot


def _shear_pt(x, y, shear):
    """Apply horizontal shear around BASELINE_Y in SVG y-down coords, return font coords."""
    fx = (x + (BASELINE_Y - y) * shear) * SCALE
    fy = (BASELINE_Y - y) * SCALE
    return fx, fy


def _capsule_contour(p0, p1, r):
    """Build a clockwise TrueType capsule contour with exactly 2*(HALF_ARC_STEPS+1) points."""
    x0, y0 = p0
    x1, y1 = p1
    dx = x1 - x0
    dy = y1 - y0
    base_ang = math.atan2(dy, dx)
    pts = []
    # Semicircle around p1 (sweeping clockwise: base+pi/2 -> base-pi/2)
    for i in range(HALF_ARC_STEPS + 1):
        t = i / HALF_ARC_STEPS
        a = base_ang + math.pi / 2 - t * math.pi
        pts.append((int(round(x1 + r * math.cos(a))), int(round(y1 + r * math.sin(a)))))
    # Semicircle around p0 (sweeping clockwise: base-pi/2 -> base-3*pi/2)
    for i in range(HALF_ARC_STEPS + 1):
        t = i / HALF_ARC_STEPS
        a = base_ang - math.pi / 2 - t * math.pi
        pts.append((int(round(x0 + r * math.cos(a))), int(round(y0 + r * math.sin(a)))))
    return pts


def _dot_contour(pt, r):
    """Build a clockwise TrueType circle contour with exactly DOT_PTS points."""
    cx, cy = pt
    pts = []
    for i in range(DOT_PTS):
        a = -2.0 * math.pi * (i / DOT_PTS)
        pts.append((int(round(cx + r * math.cos(a))), int(round(cy + r * math.sin(a)))))
    return pts


def polylines_to_vf_glyph(polylines, stroke_grid, slant_deg):
    """Convert polylines to a fixed-topology TTGlyph with OVERLAP_SIMPLE set."""
    shear = math.tan(math.radians(slant_deg)) if slant_deg else 0.0
    r = (stroke_grid / 2.0) * SCALE
    pen = TTGlyphPen(None)

    for pl in polylines:
        if not pl:
            continue
        # Solid filled polygon (fixed vertex count across all masters)
        if isinstance(pl, tuple) and len(pl) == 2 and pl[0] == "FILL":
            pts = pl[1]
            if len(pts) >= 3:
                sheared = [_shear_pt(x, y, shear) for (x, y) in pts]
                contour = orient_ring(sheared, ccw=False)
                if len(contour) >= 3:
                    pen.moveTo(contour[0])
                    for pt in contour[1:]:
                        pen.lineTo(pt)
                    pen.closePath()
            continue
        # Decide dot vs stroke strictly on unsheared source polyline for identical topology
        if len(pl) == 1 or (
            len(pl) == 2 and math.hypot(pl[0][0] - pl[1][0], pl[0][1] - pl[1][1]) < 0.05
        ):
            contour = _dot_contour(_shear_pt(pl[0][0], pl[0][1], shear), r * 1.36)
            pen.moveTo(contour[0])
            for pt in contour[1:]:
                pen.lineTo(pt)
            pen.closePath()
            continue

        # Emit one fixed-point capsule per segment
        for i in range(len(pl) - 1):
            a = pl[i]
            b = pl[i + 1]
            if math.hypot(a[0] - b[0], a[1] - b[1]) < 1e-4:
                # Emit degenerate fixed-topology circle so topology never changes
                contour = _dot_contour(_shear_pt(a[0], a[1], shear), r)
            else:
                contour = _capsule_contour(
                    _shear_pt(a[0], a[1], shear),
                    _shear_pt(b[0], b[1], shear),
                    r,
                )
            pen.moveTo(contour[0])
            for pt in contour[1:]:
                pen.lineTo(pt)
            pen.closePath()

    glyph = pen.glyph()
    # Mark OVERLAP_SIMPLE (0x40) on first point flag for clean overlap rendering
    if glyph.numberOfContours > 0 and hasattr(glyph, "flags") and len(glyph.flags) > 0:
        glyph.flags[0] |= 0x40
    return glyph


def _build_master_ttf(glyphs, ligs, tiles, out_path, *, wght, stroke_grid, slant_deg, include_features=False):
    is_italic = abs(slant_deg) > 1e-6
    glyph_order = [".notdef"]
    cmap = {}
    tt_glyphs = {}
    metrics = {}

    notdef_pl = [[(2.6, 4.0), (9.4, 4.0), (9.4, 18.0), (2.6, 18.0), (2.6, 4.0)]]
    tt_glyphs[".notdef"] = polylines_to_vf_glyph(notdef_pl, stroke_grid, slant_deg)
    metrics[".notdef"] = (ADVANCE_UNITS, 0)

    def _lsb(g):
        if g.numberOfContours <= 0:
            return 0
        g.recalcBounds(None)
        return int(g.xMin)

    for ch in sorted(glyphs.keys(), key=ord):
        code = ord(ch)
        name = f"uni{code:04X}"
        glyph_order.append(name)
        cmap[code] = name
        eff_slant = 0.0 if is_upright_in_italic(code) else slant_deg
        g = polylines_to_vf_glyph(glyphs[ch], stroke_grid, eff_slant)
        tt_glyphs[name] = g
        metrics[name] = (ADVANCE_UNITS, _lsb(g))

    for tname, pls in tiles.items():
        glyph_order.append(tname)
        g = polylines_to_vf_glyph(pls, stroke_grid, slant_deg)
        tt_glyphs[tname] = g
        metrics[tname] = (ADVANCE_UNITS, _lsb(g))

    lig_sorted = sorted(ligs.keys(), key=lambda s: (-len(s), s))
    for seq in lig_sorted:
        name = lig_glyph_name(seq)
        glyph_order.append(name)
        g = polylines_to_vf_glyph(ligs[seq], stroke_grid, slant_deg)
        tt_glyphs[name] = g
        metrics[name] = (ADVANCE_UNITS * len(seq), _lsb(g))

    from .ligatures.italic_cursive_ligs import build_italic_cursive_ligatures, build_italic_l_chain_tiles, build_italic_tf_chain_tiles
    it_lig_map = build_italic_cursive_ligatures()
    for seq in sorted(it_lig_map.keys(), key=lambda s: (-len(s), s)):
        name = f"liga_it_{seq}"
        glyph_order.append(name)
        g = polylines_to_vf_glyph(it_lig_map[seq], stroke_grid, slant_deg)
        tt_glyphs[name] = g
        metrics[name] = (ADVANCE_UNITS * len(seq), _lsb(g))

    it_l_tiles = build_italic_l_chain_tiles()
    for name in sorted(it_l_tiles.keys()):
        w_cells, pls = it_l_tiles[name]
        glyph_order.append(name)
        g = polylines_to_vf_glyph(pls, stroke_grid, slant_deg)
        tt_glyphs[name] = g
        metrics[name] = (ADVANCE_UNITS * w_cells, _lsb(g))

    it_tf_tiles = build_italic_tf_chain_tiles()
    for name in sorted(it_tf_tiles.keys()):
        w_cells, pls = it_tf_tiles[name]
        glyph_order.append(name)
        g = polylines_to_vf_glyph(pls, stroke_grid, slant_deg)
        tt_glyphs[name] = g
        metrics[name] = (ADVANCE_UNITS * w_cells, _lsb(g))

    from .ligatures.upright_letter_ligs import build_upright_letter_ligatures, build_upright_tf_chain_tiles
    up_lig_map = build_upright_letter_ligatures()
    up_lig_sorted = sorted(up_lig_map.keys(), key=lambda s: (-len(s), s))
    for seq in up_lig_sorted:
        name = f"liga_up_{seq}"
        glyph_order.append(name)
        g = polylines_to_vf_glyph(up_lig_map[seq], stroke_grid, slant_deg)
        tt_glyphs[name] = g
        metrics[name] = (ADVANCE_UNITS * len(seq), _lsb(g))

    up_tf_tiles = build_upright_tf_chain_tiles()
    for name in sorted(up_tf_tiles.keys()):
        w_cells, pls = up_tf_tiles[name]
        glyph_order.append(name)
        g = polylines_to_vf_glyph(pls, stroke_grid, slant_deg)
        tt_glyphs[name] = g
        metrics[name] = (ADVANCE_UNITS * w_cells, _lsb(g))

    ver_parts = VERSION.split(".")
    ver_id = f"{VERSION}.0" if len(ver_parts) == 2 else VERSION
    caret_run = int(round(1000 * math.tan(math.radians(slant_deg)))) if slant_deg else 0

    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder(glyph_order)
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(tt_glyphs)
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(
        ascent=820,
        descent=-230,
        lineGap=150,
        caretSlopeRise=1000,
        caretSlopeRun=caret_run,
    )
    style = f"w{wght}_s{int(slant_deg)}"
    fb.setupNameTable({
        "familyName": "Filide Font VF",
        "styleName": style,
        "uniqueFontIdentifier": f"FilideFontVF-{style}-{ver_id}",
        "fullName": f"Filide Font VF {style}",
        "psName": f"FilideFontVF-{style}",
        "version": FONT_VERSION_STR,
        "designer": "Filide Font — variable rounded-stroke monospace (wght + slnt)",
    })
    fb.setupOS2(
        version=4,
        usWeightClass=int(wght),
        sTypoAscender=820,
        sTypoDescender=-230,
        sTypoLineGap=150,
        usWinAscent=880,
        usWinDescent=260,
        sxHeight=450,
        sCapHeight=700,
        fsSelection=(0x0081 if is_italic else 0x00C0),
        achVendID="FILD",
    )
    fb.setupPost(
        isFixedPitch=0,
        italicAngle=round(-float(slant_deg), 2),
        underlinePosition=-100,
        underlineThickness=65,
    )

    if include_features:
        addOpenTypeFeaturesFromString(fb.font, build_fea_code(lig_sorted, upright_ligs=up_lig_sorted))

    fb.font["OS/2"].xAvgCharWidth = ADVANCE_UNITS
    fb.font["head"].fontRevision = VERSION_FLOAT
    if is_italic:
        fb.font["head"].macStyle |= 0x02
    fb.font.save(str(out_path))


def build_variable_font(glyphs, ligs, tiles, out_ttf):
    """Build FilideFont-VF.ttf with continuous wght (300..700) and slnt (-10..0) axes."""
    # 6 masters: 3 weights x 2 slants (0 = upright, 10 = right-leaning italic, slnt = -10)
    weight_map = [
        (300, 1.0),
        (400, STROKE_GRID),  # 1.6 (default)
        (700, 2.4),
    ]
    slant_map = [
        (0, 0.0),    # (slnt axis value, slant_deg)
        (-10, 10.0),
    ]

    with TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        ds = DesignSpaceDocument()

        # Weight axis
        ax_w = AxisDescriptor()
        ax_w.name = "Weight"
        ax_w.tag = "wght"
        ax_w.minimum = 300
        ax_w.default = 400
        ax_w.maximum = 700
        ds.addAxis(ax_w)

        # Slant axis (OpenType slnt: negative leans right)
        ax_s = AxisDescriptor()
        ax_s.name = "Slant"
        ax_s.tag = "slnt"
        ax_s.minimum = -10
        ax_s.default = 0
        ax_s.maximum = 0
        ds.addAxis(ax_s)

        for wght, stroke_grid in weight_map:
            for slnt_val, slant_deg in slant_map:
                m_path = tmp_dir / f"master_w{wght}_s{abs(slnt_val)}.ttf"
                is_default = (wght == 400 and slnt_val == 0)
                _build_master_ttf(
                    glyphs,
                    ligs,
                    tiles,
                    m_path,
                    wght=wght,
                    stroke_grid=stroke_grid,
                    slant_deg=slant_deg,
                    include_features=is_default,
                )
                src = SourceDescriptor()
                src.path = str(m_path)
                src.name = f"w{wght}_s{abs(slnt_val)}"
                src.familyName = "Filide Font VF"
                src.styleName = f"w{wght}_s{abs(slnt_val)}"
                src.location = {"Weight": wght, "Slant": slnt_val}
                ds.addSource(src)

        instances = [
            ("Light", 300, 0),
            ("Regular", 400, 0),
            ("Medium", 500, 0),
            ("SemiBold", 600, 0),
            ("Bold", 700, 0),
            ("Light Italic", 300, -10),
            ("Italic", 400, -10),
            ("Bold Italic", 700, -10),
        ]
        for style_name, wght, slnt_val in instances:
            inst = InstanceDescriptor()
            inst.familyName = "Filide Font VF"
            inst.styleName = style_name
            inst.location = {"Weight": wght, "Slant": slnt_val}
            inst.postScriptFontName = f"FilideFontVF-{style_name.replace(' ', '')}"
            ds.addInstance(inst)

        vf, _, _ = varLib.build(ds)

        # Clean default naming for the combined VF
        name_tbl = vf["name"]
        ver_parts = VERSION.split(".")
        ver_id = f"{VERSION}.0" if len(ver_parts) == 2 else VERSION
        name_tbl.setName("Filide Font VF", 1, 3, 1, 0x409)
        name_tbl.setName("Regular", 2, 3, 1, 0x409)
        name_tbl.setName(f"FilideFontVF-{ver_id}", 3, 3, 1, 0x409)
        name_tbl.setName(f"FilideFontVF-{ver_id}", 3, 1, 0, 0x0)
        name_tbl.setName("Filide Font VF", 4, 3, 1, 0x409)
        name_tbl.setName("FilideFontVF-Regular", 6, 3, 1, 0x409)
        name_tbl.setName(FONT_VERSION_STR, 5, 3, 1, 0x409)

        vf["head"].fontRevision = VERSION_FLOAT
        vf.save(str(out_ttf))
        print(
            f"Saved {out_ttf} (Variable Font: wght 300..700, slnt -10..0, "
            f"{len(vf.getGlyphOrder())} glyphs, {len(vf['fvar'].instances)} named instances)."
        )
