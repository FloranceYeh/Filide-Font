"""TrueType contour builder and OpenType GSUB feature compiler."""

from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from shapely.geometry import Polygon, MultiPolygon

from .constants import ADVANCE_UNITS, FONT_VERSION_STR
from .geometry import polyline_to_font_geom, orient_ring


def geom_to_tt_glyph(geom):
    pen = TTGlyphPen(None)
    if geom is None or geom.is_empty:
        return pen.glyph()
    polys = [geom] if isinstance(geom, Polygon) else (list(geom.geoms) if isinstance(geom, MultiPolygon) else [])
    for poly in polys:
        ext = orient_ring(poly.exterior.coords, ccw=False)
        if len(ext) >= 3:
            pen.moveTo(ext[0])
            for pt in ext[1:]:
                pen.lineTo(pt)
            pen.closePath()
        for interior in poly.interiors:
            hole = orient_ring(interior.coords, ccw=True)
            if len(hole) >= 3:
                pen.moveTo(hole[0])
                for pt in hole[1:]:
                    pen.lineTo(pt)
                pen.closePath()
    return pen.glyph()



def lig_glyph_name(seq):
    codes = "_".join(f"{ord(c):04X}" for c in seq)
    return f"liga_{codes}"


def build_font_with_ligatures(glyphs, ligs, tiles, out_ttf):
    glyph_order = [".notdef"]
    cmap = {}
    tt_glyphs = {}
    metrics = {}

    notdef_pl = [[(2.6, 4.0), (9.4, 4.0), (9.4, 18.0), (2.6, 18.0), (2.6, 4.0)]]
    tt_glyphs[".notdef"] = geom_to_tt_glyph(polyline_to_font_geom(notdef_pl))
    metrics[".notdef"] = (ADVANCE_UNITS, 0)

    for ch in sorted(glyphs.keys(), key=ord):
        code = ord(ch)
        name = f"uni{code:04X}"
        glyph_order.append(name)
        cmap[code] = name
        geom = polyline_to_font_geom(glyphs[ch])
        tt_glyphs[name] = geom_to_tt_glyph(geom)
        lsb = int(round(geom.bounds[0])) if (geom is not None and not geom.is_empty) else 0
        metrics[name] = (ADVANCE_UNITS, lsb)

    # Single-cell connecting tiles (exact advance = 600)
    for tname, pls in tiles.items():
        glyph_order.append(tname)
        geom = polyline_to_font_geom(pls)
        tt_glyphs[tname] = geom_to_tt_glyph(geom)
        lsb = int(round(geom.bounds[0])) if (geom is not None and not geom.is_empty) else 0
        metrics[tname] = (ADVANCE_UNITS, lsb)

    # Multi-cell named ligatures
    lig_sorted = sorted(ligs.keys(), key=lambda s: (-len(s), s))
    for seq in lig_sorted:
        name = lig_glyph_name(seq)
        glyph_order.append(name)
        geom = polyline_to_font_geom(ligs[seq])
        tt_glyphs[name] = geom_to_tt_glyph(geom)
        lsb = int(round(geom.bounds[0])) if (geom is not None and not geom.is_empty) else 0
        metrics[name] = (ADVANCE_UNITS * len(seq), lsb)

    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder(glyph_order)
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(tt_glyphs)
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=820, descent=-230, lineGap=150)
    fb.setupNameTable({
        "familyName": "Filide Font",
        "styleName": "Regular",
        "uniqueFontIdentifier": "FilideFont-Regular-2.0",
        "fullName": "Filide Font Regular",
        "psName": "FilideFont-Regular",
        "version": FONT_VERSION_STR,
        "designer": "Filide Font — Lucide-style rounded monospace with Fira Code infinite contextual ligatures",
    })
    fb.setupOS2(
        sTypoAscender=820,
        sTypoDescender=-230,
        sTypoLineGap=150,
        usWinAscent=880,
        usWinDescent=260,
        sxHeight=450,
        sCapHeight=700,
        panose={
            "bFamilyType": 2,
            "bSerifStyle": 0,
            "bWeight": 5,
            "bProportion": 9,
            "bContrast": 2,
            "bStrokeVariation": 0,
            "bArmStyle": 0,
            "bLetterForm": 0,
            "bMidline": 0,
            "bXHeight": 0,
        },
        achVendID="FILD",
    )
    fb.setupPost(isFixedPitch=1, italicAngle=0.0, underlinePosition=-100, underlineThickness=65)

    # OpenType GSUB:
    # 1. Contextual infinite-length chaining rules FIRST (for 5+ hyphens, equals, underscores, hashes, tildes)
    # 2. Exact Fira Code named ligatures (longest-first)
    # Exclude pure-repeat sequences that conflict with contextual chaining from rigid length caps
    skip_rigid = {"--", "---", "==", "___", "##", "###", "####"}
    exact_rules = []
    for seq in lig_sorted:
        if seq in skip_rigid:
            continue
        src_names = " ".join(f"uni{ord(c):04X}" for c in seq)
        exact_rules.append(f"  sub {src_names} by {lig_glyph_name(seq)};")
    exact_block = "\n".join(exact_rules)

    fea_code = f"""
languagesystem DFLT dflt;
languagesystem latn dflt;

lookup exact_ligas {{
{exact_block}
}} exact_ligas;

lookup hyphen_chain {{
  sub uni002D' uni002D by hyphen_start;
  sub [hyphen_start hyphen_mid] uni002D' uni002D by hyphen_mid;
  sub [hyphen_start hyphen_mid] uni002D' by hyphen_end;
}} hyphen_chain;

lookup equal_chain {{
  ignore sub uni003D' uni003D uni003D;
  sub uni003D' uni003D by equal_start;
  sub [equal_start equal_mid] uni003D' uni003D by equal_mid;
  sub [equal_start equal_mid] uni003D' by equal_end;
}} equal_chain;

lookup under_chain {{
  sub uni005F' uni005F by under_start;
  sub [under_start under_mid] uni005F' uni005F by under_mid;
  sub [under_start under_mid] uni005F' by under_end;
}} under_chain;

lookup hash_chain {{
  sub uni0023' uni0023 by hash_start;
  sub [hash_start hash_mid] uni0023' uni0023 by hash_mid;
  sub [hash_start hash_mid] uni0023' by hash_end;
}} hash_chain;

lookup tilde_chain {{
  sub uni007E' uni007E by tilde_tile;
  sub tilde_tile uni007E' by tilde_tile;
}} tilde_chain;

feature liga {{
  lookup exact_ligas;
}} liga;

lookup combinative_tilde {{
  @TILDE_ALL = [uni007E tilde_tile bar_t_start bar_t_mid bar_t_end plus_t_start plus_t_mid plus_t_end slash_t_start slash_t_mid slash_t_end bslash_t_start bslash_t_mid bslash_t_end];
  @T_MID = [uni007E uni007C uni002B uni002F uni005C];
  sub uni007C' @TILDE_ALL by bar_t_start;
  sub uni002B' @TILDE_ALL by plus_t_start;
  sub uni002F' @TILDE_ALL by slash_t_start;
  sub uni005C' @TILDE_ALL by bslash_t_start;
  sub @TILDE_ALL uni007C' @T_MID by bar_t_mid;
  sub @TILDE_ALL uni002B' @T_MID by plus_t_mid;
  sub @TILDE_ALL uni002F' @T_MID by slash_t_mid;
  sub @TILDE_ALL uni005C' @T_MID by bslash_t_mid;
  sub @TILDE_ALL uni007C' by bar_t_end;
  sub @TILDE_ALL uni002B' by plus_t_end;
  sub @TILDE_ALL uni002F' by slash_t_end;
  sub @TILDE_ALL uni005C' by bslash_t_end;
}} combinative_tilde;

lookup combinative_hyphen {{
  @HYPHEN_ALL = [uni002D hyphen_start hyphen_mid hyphen_end less_h_start less_h_mid less_h_end greater_h_start greater_h_mid greater_h_end bar_h_start bar_h_mid bar_h_end plus_h_start plus_h_mid plus_h_end slash_h_start slash_h_mid slash_h_end bslash_h_start bslash_h_mid bslash_h_end tilde_h_start tilde_h_mid tilde_h_end];
  @H_MID = [uni002D uni003C uni003E uni007C uni002B uni002F uni005C uni007E];
  sub uni003C' @HYPHEN_ALL by less_h_start;
  sub uni003E' @HYPHEN_ALL by greater_h_start;
  sub uni007C' @HYPHEN_ALL by bar_h_start;
  sub uni002B' @HYPHEN_ALL by plus_h_start;
  sub uni002F' @HYPHEN_ALL by slash_h_start;
  sub uni005C' @HYPHEN_ALL by bslash_h_start;
  sub uni007E' @HYPHEN_ALL by tilde_h_start;
  sub @HYPHEN_ALL uni003C' @H_MID by less_h_mid;
  sub @HYPHEN_ALL uni003E' @H_MID by greater_h_mid;
  sub @HYPHEN_ALL uni007C' @H_MID by bar_h_mid;
  sub @HYPHEN_ALL uni002B' @H_MID by plus_h_mid;
  sub @HYPHEN_ALL uni002F' @H_MID by slash_h_mid;
  sub @HYPHEN_ALL uni005C' @H_MID by bslash_h_mid;
  sub @HYPHEN_ALL uni007E' @H_MID by tilde_h_mid;
  sub @HYPHEN_ALL uni002D' @H_MID by hyphen_mid;
  sub @HYPHEN_ALL uni003C' by less_h_end;
  sub @HYPHEN_ALL uni003E' by greater_h_end;
  sub @HYPHEN_ALL uni007C' by bar_h_end;
  sub @HYPHEN_ALL uni002B' by plus_h_end;
  sub @HYPHEN_ALL uni002F' by slash_h_end;
  sub @HYPHEN_ALL uni005C' by bslash_h_end;
  sub @HYPHEN_ALL uni007E' by tilde_h_end;
  sub @HYPHEN_ALL uni002D' by hyphen_end;
}} combinative_hyphen;

lookup combinative_equal {{
  @EQUAL_ALL = [uni003D equal_start equal_mid equal_end less_e_start less_e_mid less_e_end less_e_flare_next greater_e_start greater_e_mid greater_e_end greater_e_flare_prev bar_e_start bar_e_mid bar_e_end plus_e_start plus_e_mid plus_e_end slash_e_start slash_e_mid slash_e_end colon_e_start colon_e_mid colon_e_end exclam_e_start exclam_e_mid exclam_e_end hash_e_start hash_e_mid hash_e_end bslash_e_start bslash_e_mid bslash_e_end];
  @E_MID = [uni003D uni003C uni003E uni007C uni002B uni002F uni003A uni0021 uni0023 uni005C];
  sub uni003C' @EQUAL_ALL by less_e_start;
  sub uni003E' @EQUAL_ALL by greater_e_start;
  sub uni007C' @EQUAL_ALL by bar_e_start;
  sub uni002B' @EQUAL_ALL by plus_e_start;
  sub uni002F' @EQUAL_ALL by slash_e_start;
  sub uni005C' @EQUAL_ALL by bslash_e_start;
  sub uni003A' @EQUAL_ALL by colon_e_start;
  sub uni0021' @EQUAL_ALL by exclam_e_start;
  sub uni0023' @EQUAL_ALL by hash_e_start;
  sub @EQUAL_ALL uni003C' uni003C by less_e_flare_next;
  sub uni003E uni003E' @EQUAL_ALL by greater_e_flare_prev;
  sub @EQUAL_ALL uni003C' @E_MID by less_e_mid;
  sub @EQUAL_ALL uni003E' @E_MID by greater_e_mid;
  sub @EQUAL_ALL uni007C' @E_MID by bar_e_mid;
  sub @EQUAL_ALL uni002B' @E_MID by plus_e_mid;
  sub @EQUAL_ALL uni002F' @E_MID by slash_e_mid;
  sub @EQUAL_ALL uni005C' @E_MID by bslash_e_mid;
  sub @EQUAL_ALL uni003A' @E_MID by colon_e_mid;
  sub @EQUAL_ALL uni0021' @E_MID by exclam_e_mid;
  sub @EQUAL_ALL uni0023' @E_MID by hash_e_mid;
  sub @EQUAL_ALL uni003D' @E_MID by equal_mid;
  sub @EQUAL_ALL uni003C' by less_e_end;
  sub @EQUAL_ALL uni003E' by greater_e_end;
  sub @EQUAL_ALL uni007C' by bar_e_end;
  sub @EQUAL_ALL uni002B' by plus_e_end;
  sub @EQUAL_ALL uni002F' by slash_e_end;
  sub @EQUAL_ALL uni005C' by bslash_e_end;
  sub @EQUAL_ALL uni003A' by colon_e_end;
  sub @EQUAL_ALL uni0021' by exclam_e_end;
  sub @EQUAL_ALL uni0023' by hash_e_end;
  sub @EQUAL_ALL uni003D' by equal_end;
}} combinative_equal;

feature calt {{
  lookup exact_ligas;
  lookup hyphen_chain;
  lookup equal_chain;
  lookup combinative_tilde;
  lookup combinative_hyphen;
  lookup combinative_equal;
  lookup under_chain;
  lookup hash_chain;
  lookup tilde_chain;
}} calt;
"""
    addOpenTypeFeaturesFromString(fb.font, fea_code)
    fb.font.save(out_ttf)
    print(f"Saved {out_ttf} with {len(glyph_order)} glyphs ({len(lig_sorted)} ligatures + {len(tiles)} infinite-chaining tiles).")

