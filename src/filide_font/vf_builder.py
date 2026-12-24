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

from .constants import ADVANCE_UNITS, BASELINE_Y, FONT_VERSION_STR, SCALE, STROKE_GRID, VERSION, VERSION_FLOAT, is_upright_in_italic, is_fullwidth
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
        metrics[name] = (ADVANCE_UNITS * 2 if is_fullwidth(code) else ADVANCE_UNITS, _lsb(g))

    # Cursive lowercase alternates used by VF FeatureVariations (rvrn at slnt -10..-5)
    from .glyphs.italic_cursive import build_italic_cursive
    cur_map = build_italic_cursive()
    cur_chars = sorted(cur_map.keys())
    for ch in cur_chars:
        code = ord(ch)
        name = f"uni{code:04X}.cursive"
        glyph_order.append(name)
        g = polylines_to_vf_glyph(cur_map[ch], stroke_grid, slant_deg)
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
        it_lig_sorted = sorted(it_lig_map.keys(), key=lambda s: (-len(s), s))
        base_fea = build_fea_code(lig_sorted, ss03_chars=cur_chars, upright_ligs=up_lig_sorted)
        # Build Italic-cursive lookup block operating on .cursive glyphs (plus C/c/e)
        cur_set = set(cur_chars)
        def _vf_gname(ch):
            return f"uni{ord(ch):04X}.cursive" if ch in cur_set else f"uni{ord(ch):04X}"
        vf_it_lines = [
            f"  sub {' '.join(_vf_gname(c) for c in seq)} by liga_it_{seq};"
            for seq in it_lig_sorted
        ]
        l_openers = sorted([s for s in it_lig_sorted if s.endswith("l")])
        open_cls = " ".join(f"liga_it_{s}_open" for s in l_openers)
        open_rules = "\n".join(f"  sub liga_it_{s}' uni006C.cursive by liga_it_{s}_open;" for s in l_openers)
        ss04_it_single = [
            "  sub liga_it_t_tf_start by uni0074.cursive;",
            "  sub liga_it_f_tf_start by uni0066.cursive;",
            "  sub liga_it_t_tf_mid by uni0074.cursive;",
            "  sub liga_it_f_tf_mid by uni0066.cursive;",
            "  sub liga_it_t_tf_end by uni0074.cursive;",
            "  sub liga_it_f_tf_end by uni0066.cursive;",
            "  sub liga_it_l_mid by uni006C.cursive;",
            "  sub liga_it_l_end by uni006C.cursive;",
        ]
        ss04_it_multi = [
            f"  sub liga_it_{seq} by {' '.join(_vf_gname(c) for c in seq)};"
            for seq in it_lig_sorted
        ] + [
            f"  sub liga_it_{seq}_open by {' '.join(_vf_gname(c) for c in seq)};"
            for seq in l_openers
        ]
        ss03_cur_rules = [
            f"  sub uni{ord(c):04X}.cursive by uni{ord(c):04X}.ss03;" for c in cur_chars
        ] + [
            "  sub liga_it_t_tf_start by liga_up_t_tf_start;",
            "  sub liga_it_f_tf_start by liga_up_f_tf_start;",
            "  sub liga_it_t_tf_mid by liga_up_t_tf_mid;",
            "  sub liga_it_f_tf_mid by liga_up_f_tf_mid;",
            "  sub liga_it_t_tf_end by liga_up_t_tf_end;",
            "  sub liga_it_f_tf_end by liga_up_f_tf_end;",
        ] + [
            f"  sub liga_it_{seq} by liga_up_{seq};"
            for seq in ("ff", "ft", "tf", "tt", "fi", "ffi")
            if seq in it_lig_sorted
        ]
        vf_extra_fea = (
            "\n@VF_IT_TF_RAW = [uni0074.cursive uni0066.cursive];\n"
            + "@VF_IT_TF_PREV = [liga_it_t_tf_start liga_it_f_tf_start liga_it_t_tf_mid liga_it_f_tf_mid];\n\n"
            + "lookup vf_it_tf_chain_start {\n"
            + "  ignore sub @VF_IT_TF_PREV @VF_IT_TF_RAW';\n"
            + "  ignore sub @VF_IT_TF_RAW @VF_IT_TF_RAW';\n"
            + "  ignore sub uni0066.cursive' uni0066.cursive uni0069.cursive;\n"
            + "  ignore sub uni0066.cursive' uni0069.cursive;\n"
            + "  sub uni0074.cursive' @VF_IT_TF_RAW by liga_it_t_tf_start;\n"
            + "  sub uni0066.cursive' @VF_IT_TF_RAW by liga_it_f_tf_start;\n"
            + "} vf_it_tf_chain_start;\n\n"
            + "lookup vf_it_tf_chain_mid {\n"
            + "  sub @VF_IT_TF_PREV uni0074.cursive' @VF_IT_TF_RAW by liga_it_t_tf_mid;\n"
            + "  sub @VF_IT_TF_PREV uni0066.cursive' @VF_IT_TF_RAW by liga_it_f_tf_mid;\n"
            + "} vf_it_tf_chain_mid;\n\n"
            + "lookup vf_it_tf_chain_end {\n"
            + "  sub @VF_IT_TF_PREV uni0074.cursive' by liga_it_t_tf_end;\n"
            + "  sub @VF_IT_TF_PREV uni0066.cursive' by liga_it_f_tf_end;\n"
            + "} vf_it_tf_chain_end;\n\n"
            + "lookup vf_it_cursive_ligs {\n" + "\n".join(vf_it_lines) + "\n} vf_it_cursive_ligs;\n\n"
            + f"@VF_IT_L_PREV = [{open_cls} liga_it_l_mid];\n\n"
            + "lookup vf_it_l_chain_open {\n" + open_rules + "\n} vf_it_l_chain_open;\n\n"
            + "lookup vf_it_l_chain_mid {\n  sub @VF_IT_L_PREV uni006C.cursive' uni006C.cursive by liga_it_l_mid;\n} vf_it_l_chain_mid;\n\n"
            + "lookup vf_it_l_chain_end {\n  sub @VF_IT_L_PREV uni006C.cursive' by liga_it_l_end;\n} vf_it_l_chain_end;\n\n"
            + "feature ss99 {\n"
            + "  lookup exact_pre;\n"
            + "  lookup exact_ligas;\n"
            + "  lookup vf_it_tf_chain_start;\n"
            + "  lookup vf_it_tf_chain_mid;\n"
            + "  lookup vf_it_tf_chain_end;\n"
            + "  lookup vf_it_cursive_ligs;\n"
            + "  lookup vf_it_l_chain_open;\n"
            + "  lookup vf_it_l_chain_mid;\n"
            + "  lookup vf_it_l_chain_end;\n"
            + "} ss99;\n\n"
            + "lookup vf_ss04_it_chain_off {\n" + "\n".join(ss04_it_single) + "\n} vf_ss04_it_chain_off;\n\n"
            + "lookup vf_ss04_it_liga_off {\n" + "\n".join(ss04_it_multi) + "\n} vf_ss04_it_liga_off;\n\n"
            + "feature ss04 {\n"
            + "  lookup vf_ss04_it_chain_off;\n"
            + "  lookup vf_ss04_it_liga_off;\n"
            + "} ss04;\n\n"
            + "lookup vf_ss05_it_fi_off {\n"
            + ("  sub liga_it_ffi by uni0066.cursive uni0066.cursive uni0069.cursive;\n" if "ffi" in it_lig_sorted else "")
            + ("  sub liga_it_fi by uni0066.cursive uni0069.cursive;\n" if "fi" in it_lig_sorted else "")
            + "} vf_ss05_it_fi_off;\n\n"
            + "feature ss05 {\n"
            + "  lookup vf_ss05_it_fi_off;\n"
            + "} ss05;\n\n"
            + "feature ss03 {\n" + "\n".join(ss03_cur_rules) + "\n} ss03;\n"
        )
        # Also allow individual cv30-cv49 to revert .cursive -> .ss03
        for i, c in enumerate(cur_chars):
            vf_extra_fea += f"\nfeature cv{30 + i} {{\n  sub uni{ord(c):04X}.cursive by uni{ord(c):04X}.ss03;\n}} cv{30 + i};\n"
        addOpenTypeFeaturesFromString(fb.font, base_fea + vf_extra_fea)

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

        # Attach OpenType FeatureVariations: at slnt -10..-5 (normalized -1.0..-0.5),
        # enable cursive lowercase letters (rvrn) and cursive ligatures/chains (liga) by default.
        from fontTools.varLib.featureVars import addFeatureVariations
        from fontTools.ttLib.tables import otTables as ot
        from .glyphs.italic_cursive import build_italic_cursive as _bic
        _cur_chars = sorted(_bic().keys())
        _rvrn_map = {f"uni{ord(c):04X}": f"uni{ord(c):04X}.cursive" for c in _cur_chars}
        addFeatureVariations(vf, [([{"slnt": (-1.0, -0.5)}], _rvrn_map)], featureTag="rvrn")

        # Swap feature 'liga' to use the italic-cursive lookup list (captured in ss99) at slnt -10..-5
        gsub = vf["GSUB"].table
        ss99_rec = None
        liga_idx = None
        for idx, rec in enumerate(gsub.FeatureList.FeatureRecord):
            if rec.FeatureTag == "ss99":
                ss99_rec = rec
            elif rec.FeatureTag == "liga" and liga_idx is None:
                liga_idx = idx
        if ss99_rec is not None and liga_idx is not None:
            fv = gsub.FeatureVariations
            # Reuse the exact ConditionSet already built by addFeatureVariations for rvrn
            cond_set = fv.FeatureVariationRecord[0].ConditionSet
            alt_liga = ot.Feature()
            alt_liga.FeatureParams = None
            alt_liga.LookupListIndex = list(ss99_rec.Feature.LookupListIndex)
            alt_liga.LookupCount = len(alt_liga.LookupListIndex)
            fsub = ot.FeatureTableSubstitutionRecord()
            fsub.FeatureIndex = liga_idx
            fsub.Feature = alt_liga
            # Append into existing FeatureVariationRecord[0] so both rvrn & liga switch together
            fv_rec = fv.FeatureVariationRecord[0]
            fv_rec.FeatureTableSubstitution.SubstitutionRecord.append(fsub)
            fv_rec.FeatureTableSubstitution.SubstitutionCount = len(
                fv_rec.FeatureTableSubstitution.SubstitutionRecord
            )
            # Remove temporary helper feature tag ss99 (keep its lookups in LookupList)
            ss99_idx = gsub.FeatureList.FeatureRecord.index(ss99_rec)
            gsub.FeatureList.FeatureRecord.pop(ss99_idx)
            gsub.FeatureList.FeatureCount = len(gsub.FeatureList.FeatureRecord)
            # Remap FeatureIndex references in ScriptList & FeatureVariations above ss99_idx
            def _remap_idx(lst):
                return [i - 1 if i > ss99_idx else i for i in lst if i != ss99_idx]
            for srec in gsub.ScriptList.ScriptRecord:
                sc = srec.Script
                if sc.DefaultLangSys is not None:
                    sc.DefaultLangSys.FeatureIndex = _remap_idx(sc.DefaultLangSys.FeatureIndex)
                    sc.DefaultLangSys.FeatureCount = len(sc.DefaultLangSys.FeatureIndex)
                for lrec in sc.LangSysRecord:
                    lrec.LangSys.FeatureIndex = _remap_idx(lrec.LangSys.FeatureIndex)
                    lrec.LangSys.FeatureCount = len(lrec.LangSys.FeatureIndex)
            for rec in fv.FeatureVariationRecord:
                for sr in rec.FeatureTableSubstitution.SubstitutionRecord:
                    if sr.FeatureIndex > ss99_idx:
                        sr.FeatureIndex -= 1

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
        if "OS/2" in vf:
            vf["OS/2"].panose.bFamilyType = 2
            vf["OS/2"].panose.bProportion = 9
        from fontTools.ttLib import newTable
        gasp = newTable("gasp")
        gasp.version = 1
        gasp.gaspRange = {0xFFFF: 0x000F}
        vf["gasp"] = gasp
        vf.save(str(out_ttf))
        print(
            f"Saved {out_ttf} (Variable Font: wght 300..700, slnt -10..0, "
            f"{len(vf.getGlyphOrder())} glyphs, {len(vf['fvar'].instances)} named instances)."
        )
