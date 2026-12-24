"""TrueType contour builder and OpenType GSUB feature compiler."""

import math
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from shapely.geometry import Polygon, MultiPolygon

from .constants import ADVANCE_UNITS, FONT_VERSION_STR, VERSION, VERSION_FLOAT, is_upright_in_italic, is_fullwidth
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


def build_fea_code(lig_sorted, ss03_chars=None, italic_ligs=None, upright_ligs=None):
    if ss03_chars is None:
        from .glyphs.italic_cursive import build_italic_cursive
        ss03_chars = sorted(build_italic_cursive().keys())
    ss03_rules = "\n".join(f"  sub uni{ord(c):04X} by uni{ord(c):04X}.ss03;" for c in ss03_chars)
    italic_cv_blocks = "\n\n".join(
        f"feature cv{30 + i} {{\n  sub uni{ord(c):04X} by uni{ord(c):04X}.ss03;\n}} cv{30 + i};"
        for i, c in enumerate(ss03_chars)
    )
    skip_rigid = {"--", "---", "___", "##", "###", "####", "~~", "==", "===", "=>", "<=", ">=", "!=", ":=", "|=", "/=", "#=", "-|", "|-", "->", "<-", "-~", "~-", "~@", "=@", "@=", "-@", "@-", "_@", "@_"}
    exact_rules = []
    for seq in lig_sorted:
        if seq in skip_rigid:
            continue
        src_names = " ".join(f"uni{ord(c):04X}" for c in seq)
        exact_rules.append(f"  sub {src_names} by {lig_glyph_name(seq)};")
    exact_block = "\n".join(exact_rules)

    def make_3step(name, pairs, anchor_ch, extra_start_guards="", extra_mid_rules=""):
        # pairs: list of (unicode_name, stem) e.g. [("uni003D", "equal"), ("uni0023", "hash_e")]
        raw_all = " ".join(u for u, _ in pairs)
        other_pairs = [(u, s) for u, s in pairs if u != anchor_ch]
        mid_all = " ".join(f"{s}_mid" for _, s in pairs)
        start_all = " ".join(f"{s}_start" for _, s in pairs)
        anchor_stem = dict(pairs)[anchor_ch]

        s1_lines = [f"  @RAW = [{raw_all}];", f"  @MID = [{mid_all}];"]
        if extra_start_guards:
            s1_lines.append(extra_start_guards.rstrip())
        # Anchor followed by any rail char
        s1_lines.append(f"  sub {anchor_ch}' @RAW by {anchor_stem}_mid;")
        # Any non-anchor followed by anchor (starts chains like #===, @==, <===, /___)
        for u, s in other_pairs:
            s1_lines.append(f"  sub {u}' {anchor_ch} by {s}_mid;")
        # Any non-anchor already inside a run (preceded by @MID) and followed by any @RAW (handles ===##, --||--, etc.)
        for u, s in other_pairs:
            s1_lines.append(f"  sub @MID {u}' @RAW by {s}_mid;")
        # Any non-anchor followed by non-anchor + anchor (handles ##===, ==##, etc. at left edge)
        if other_pairs:
            other_raw = " ".join(u for u, _ in other_pairs)
            s1_lines.append(f"  @OTH = [{other_raw}];")
            for u, s in other_pairs:
                s1_lines.append(f"  sub {u}' @OTH {anchor_ch} by {s}_mid;")
        if extra_mid_rules:
            s1_lines.append(extra_mid_rules.rstrip())

        s2_lines = [f"  @MID = [{mid_all}];"]
        for u, s in pairs:
            s2_lines.append(f"  sub @MID {u}' by {s}_end;")

        s3_lines = [f"  @OPEN = [{start_all} {mid_all}];"]
        s3_lines.append(f"  ignore sub @OPEN [{mid_all}]';")
        for _, s in pairs:
            s3_lines.append(f"  sub {s}_mid' by {s}_start;")

        return (
            f"lookup {name}_mid {{\n" + "\n".join(s1_lines) + f"\n}} {name}_mid;\n\n"
            f"lookup {name}_end {{\n" + "\n".join(s2_lines) + f"\n}} {name}_end;\n\n"
            f"lookup {name}_start {{\n" + "\n".join(s3_lines) + f"\n}} {name}_start;\n"
        )

    eq_pairs = [
        ("uni003D", "equal"), ("uni003C", "less_e"), ("uni003E", "greater_e"),
        ("uni007C", "bar_e"), ("uni002B", "plus_e"), ("uni002F", "slash_e"),
        ("uni005C", "bslash_e"), ("uni003A", "colon_e"), ("uni0021", "exclam_e"),
        ("uni0023", "hash_e"), ("uni0040", "at_e"),
    ]
    hy_pairs = [
        ("uni002D", "hyphen"), ("uni003C", "less_h"), ("uni003E", "greater_h"),
        ("uni007C", "bar_h"), ("uni002B", "plus_h"), ("uni002F", "slash_h"),
        ("uni005C", "bslash_h"), ("uni007E", "tilde_h"), ("uni0040", "at_h"),
    ]
    un_pairs = [
        ("uni005F", "under"), ("uni007C", "bar_u"), ("uni002F", "slash_u"),
        ("uni005C", "bslash_u"), ("uni0040", "at_u"), ("uni0023", "hash_u"),
    ]

    eq_guards = ""
    hy_guards = (
        "  # Protect HTML comment open <!--\n"
        "  ignore sub uni003C uni0021 uni002D' uni002D;\n"
        "  ignore sub uni003C uni0021 uni002D uni002D';\n"
        "  # Keep pure 2-char ~- handled cleanly and avoid swallowing ~|~ / ~~|\n"
        "  ignore sub uni007E uni007C' uni007E;\n"
    )

    eq_fea = make_3step("eq", eq_pairs, "uni003D", extra_start_guards=eq_guards)
    hy_fea = make_3step("hy", hy_pairs, "uni002D", extra_start_guards=hy_guards)
    un_fea = make_3step("un", un_pairs, "uni005F")

    italic_liga_lookup = ""
    italic_liga_ref = ""
    italic_ss04_block = ""
    italic_ss05_block = ""
    ss03_liga_rules = ""
    if italic_ligs:
        lines_it = []
        for seq in sorted(italic_ligs, key=lambda s: (-len(s), s)):
            src = " ".join(f"uni{ord(c):04X}" for c in seq)
            lines_it.append(f"  sub {src} by liga_it_{seq};")
        l_openers = sorted([s for s in italic_ligs if s.endswith("l")])
        open_cls = " ".join(f"liga_it_{s}_open" for s in l_openers)
        open_rules = "\n".join(f"  sub liga_it_{s}' uni006C by liga_it_{s}_open;" for s in l_openers)
        italic_liga_lookup = (
            "@IT_TF_RAW = [uni0074 uni0066];\n"
            + "@IT_TF_PREV = [liga_it_t_tf_start liga_it_f_tf_start liga_it_t_tf_mid liga_it_f_tf_mid];\n\n"
            + "lookup italic_tf_chain_start {\n"
            + "  ignore sub @IT_TF_PREV @IT_TF_RAW';\n"
            + "  ignore sub @IT_TF_RAW @IT_TF_RAW';\n"
            + "  ignore sub uni0066' uni0066 uni0069;\n"
            + "  ignore sub uni0066' uni0069;\n"
            + "  sub uni0074' @IT_TF_RAW by liga_it_t_tf_start;\n"
            + "  sub uni0066' @IT_TF_RAW by liga_it_f_tf_start;\n"
            + "} italic_tf_chain_start;\n\n"
            + "lookup italic_tf_chain_mid {\n"
            + "  sub @IT_TF_PREV uni0074' @IT_TF_RAW by liga_it_t_tf_mid;\n"
            + "  sub @IT_TF_PREV uni0066' @IT_TF_RAW by liga_it_f_tf_mid;\n"
            + "} italic_tf_chain_mid;\n\n"
            + "lookup italic_tf_chain_end {\n"
            + "  sub @IT_TF_PREV uni0074' by liga_it_t_tf_end;\n"
            + "  sub @IT_TF_PREV uni0066' by liga_it_f_tf_end;\n"
            + "} italic_tf_chain_end;\n\n"
            + "lookup italic_cursive_ligs {\n" + "\n".join(lines_it) + "\n} italic_cursive_ligs;\n\n"
            + f"@IT_L_CHAIN_PREV = [{open_cls} liga_it_l_mid];\n\n"
            + "lookup italic_l_chain_open {\n" + open_rules + "\n} italic_l_chain_open;\n\n"
            + "lookup italic_l_chain_mid {\n  sub @IT_L_CHAIN_PREV uni006C' uni006C by liga_it_l_mid;\n} italic_l_chain_mid;\n\n"
            + "lookup italic_l_chain_end {\n  sub @IT_L_CHAIN_PREV uni006C' by liga_it_l_end;\n} italic_l_chain_end;\n\n"
        )
        italic_liga_ref = (
            "\n  lookup italic_tf_chain_start;"
            "\n  lookup italic_tf_chain_mid;"
            "\n  lookup italic_tf_chain_end;"
            "\n  lookup italic_cursive_ligs;"
            "\n  lookup italic_l_chain_open;"
            "\n  lookup italic_l_chain_mid;"
            "\n  lookup italic_l_chain_end;"
        )
        ss04_single = [
            "  sub liga_it_t_tf_start by uni0074;",
            "  sub liga_it_f_tf_start by uni0066;",
            "  sub liga_it_t_tf_mid by uni0074;",
            "  sub liga_it_f_tf_mid by uni0066;",
            "  sub liga_it_t_tf_end by uni0074;",
            "  sub liga_it_f_tf_end by uni0066;",
            "  sub liga_it_l_mid by uni006C;",
            "  sub liga_it_l_end by uni006C;",
        ]
        ss04_multi = []
        for seq in sorted(italic_ligs, key=lambda s: (-len(s), s)):
            dst = " ".join(f"uni{ord(c):04X}" for c in seq)
            ss04_multi.append(f"  sub liga_it_{seq} by {dst};")
        for seq in l_openers:
            dst = " ".join(f"uni{ord(c):04X}" for c in seq)
            ss04_multi.append(f"  sub liga_it_{seq}_open by {dst};")
        italic_ss04_block = (
            "\nlookup ss04_it_chain_off {\n" + "\n".join(ss04_single) + "\n} ss04_it_chain_off;\n\n"
            + "lookup ss04_it_liga_off {\n" + "\n".join(ss04_multi) + "\n} ss04_it_liga_off;\n\n"
            + "feature ss04 {\n"
            + "  lookup ss04_it_chain_off;\n"
            + "  lookup ss04_it_liga_off;\n"
            + "} ss04;\n"
        )
        ss05_it_fi = []
        for seq in ("ffi", "fi"):
            if seq in italic_ligs:
                dst = " ".join(f"uni{ord(c):04X}" for c in seq)
                ss05_it_fi.append(f"  sub liga_it_{seq} by {dst};")
        if ss05_it_fi:
            italic_ss05_block = (
                "\nlookup ss05_it_fi_off {\n" + "\n".join(ss05_it_fi) + "\n} ss05_it_fi_off;\n\n"
                + "feature ss05 {\n"
                + "  lookup ss05_it_fi_off;\n"
                + "} ss05;\n"
            )
        # When ss03 switches cursive Italic back to upright-oblique (and ss04 is off),
        # keep non-handwritten tf/ft/ff/tt/fi/ffi ligatures & t/f chain active.
        ss03_swap = [
            "  sub liga_it_t_tf_start by liga_up_t_tf_start;",
            "  sub liga_it_f_tf_start by liga_up_f_tf_start;",
            "  sub liga_it_t_tf_mid by liga_up_t_tf_mid;",
            "  sub liga_it_f_tf_mid by liga_up_f_tf_mid;",
            "  sub liga_it_t_tf_end by liga_up_t_tf_end;",
            "  sub liga_it_f_tf_end by liga_up_f_tf_end;",
        ]
        for seq in ("ff", "ft", "tf", "tt", "fi", "ffi"):
            if seq in italic_ligs:
                ss03_swap.append(f"  sub liga_it_{seq} by liga_up_{seq};")
        ss03_liga_rules = "\n" + "\n".join(ss03_swap)
    elif upright_ligs:
        lines_up = []
        for seq in sorted(upright_ligs, key=lambda s: (-len(s), s)):
            dst = " ".join(f"uni{ord(c):04X}" for c in seq)
            lines_up.append(f"  sub {dst} by liga_up_{seq};")
        italic_liga_lookup = (
            "@UP_TF_RAW = [uni0074 uni0066];\n"
            + "@UP_TF_PREV = [liga_up_t_tf_start liga_up_f_tf_start liga_up_t_tf_mid liga_up_f_tf_mid];\n\n"
            + "lookup up_tf_chain_start {\n"
            + "  ignore sub @UP_TF_PREV @UP_TF_RAW';\n"
            + "  ignore sub @UP_TF_RAW @UP_TF_RAW';\n"
            + "  ignore sub uni0066' uni0066 uni0069;\n"
            + "  ignore sub uni0066' uni0069;\n"
            + "  sub uni0074' @UP_TF_RAW by liga_up_t_tf_start;\n"
            + "  sub uni0066' @UP_TF_RAW by liga_up_f_tf_start;\n"
            + "} up_tf_chain_start;\n\n"
            + "lookup up_tf_chain_mid {\n"
            + "  sub @UP_TF_PREV uni0074' @UP_TF_RAW by liga_up_t_tf_mid;\n"
            + "  sub @UP_TF_PREV uni0066' @UP_TF_RAW by liga_up_f_tf_mid;\n"
            + "} up_tf_chain_mid;\n\n"
            + "lookup up_tf_chain_end {\n"
            + "  sub @UP_TF_PREV uni0074' by liga_up_t_tf_end;\n"
            + "  sub @UP_TF_PREV uni0066' by liga_up_f_tf_end;\n"
            + "} up_tf_chain_end;\n\n"
            + "lookup up_letter_ligs {\n" + "\n".join(lines_up) + "\n} up_letter_ligs;\n\n"
        )
        italic_liga_ref = (
            "\n  lookup up_tf_chain_start;"
            "\n  lookup up_tf_chain_mid;"
            "\n  lookup up_tf_chain_end;"
            "\n  lookup up_letter_ligs;"
        )
        ss04_up_single = [
            "  sub liga_up_t_tf_start by uni0074;",
            "  sub liga_up_f_tf_start by uni0066;",
            "  sub liga_up_t_tf_mid by uni0074;",
            "  sub liga_up_f_tf_mid by uni0066;",
            "  sub liga_up_t_tf_end by uni0074;",
            "  sub liga_up_f_tf_end by uni0066;",
        ]
        ss04_up_multi = []
        for seq in sorted(upright_ligs, key=lambda s: (-len(s), s)):
            dst = " ".join(f"uni{ord(c):04X}" for c in seq)
            ss04_up_multi.append(f"  sub liga_up_{seq} by {dst};")
        italic_ss04_block = (
            "\nlookup ss04_up_chain_off {\n" + "\n".join(ss04_up_single) + "\n} ss04_up_chain_off;\n\n"
            + "lookup ss04_up_liga_off {\n" + "\n".join(ss04_up_multi) + "\n} ss04_up_liga_off;\n\n"
            + "feature ss04 {\n"
            + "  lookup ss04_up_chain_off;\n"
            + "  lookup ss04_up_liga_off;\n"
            + "} ss04;\n"
        )
        ss05_up_fi = []
        for seq in ("ffi", "fi"):
            if seq in upright_ligs:
                dst = " ".join(f"uni{ord(c):04X}" for c in seq)
                ss05_up_fi.append(f"  sub liga_up_{seq} by {dst};")
        if ss05_up_fi:
            italic_ss05_block = (
                "\nlookup ss05_up_fi_off {\n" + "\n".join(ss05_up_fi) + "\n} ss05_up_fi_off;\n\n"
                + "feature ss05 {\n"
                + "  lookup ss05_up_fi_off;\n"
                + "} ss05;\n"
            )
    fea_code = f"""
languagesystem DFLT dflt;
languagesystem latn dflt;

lookup exact_pre {{
  # Exact multi-char sequences that should NEVER be swallowed by rail chains
  sub uni003C uni0021 uni002D uni002D by liga_003C_0021_002D_002D;
  sub uni0023 uni005F uni0028 by liga_0023_005F_0028;
  sub uni0023 uni007B uni007D by liga_0023_007B_007D;
  sub uni0023 uni0028 by liga_0023_0028;
  sub uni0028 uni0023 by liga_0028_0023;
  sub uni0023 uni0029 by liga_0023_0029;
  sub uni0023 uni005B by liga_0023_005B;
  sub uni005D uni0023 by liga_005D_0023;
  sub uni0023 uni007B by liga_0023_007B;
  sub uni0023 uni0021 by liga_0023_0021;
  sub uni0023 uni003A by liga_0023_003A;
  sub uni0023 uni003F by liga_0023_003F;
}} exact_pre;

{eq_fea}
{hy_fea}
{un_fea}

lookup ti_chain {{
  @T_RAW = [uni007E uni003C uni003E uni007C uni002B uni002F uni005C uni0040];
  @T_BAR = [uni007C uni002B uni002F uni005C uni0040];
  @T_OPEN = [tilde_tile less_t_start less_t_mid greater_t_start greater_t_mid bar_t_start bar_t_mid plus_t_start plus_t_mid slash_t_start slash_t_mid bslash_t_start bslash_t_mid at_t_start at_t_mid];

  # Continuation (single left-to-right pass with smooth C1 glide tiles)
  sub @T_OPEN uni007E' by tilde_tile;
  sub @T_OPEN uni003C' @T_RAW by less_t_mid;
  sub @T_OPEN uni003E' @T_RAW by greater_t_mid;
  sub @T_OPEN uni007C' @T_RAW by bar_t_mid;
  sub @T_OPEN uni002B' @T_RAW by plus_t_mid;
  sub @T_OPEN uni002F' @T_RAW by slash_t_mid;
  sub @T_OPEN uni005C' @T_RAW by bslash_t_mid;
  sub @T_OPEN uni0040' @T_RAW by at_t_mid;

  # Termination (smooth glide into arrowhead or barrier — zero flat stub)
  sub @T_OPEN uni003C' by less_t_end;
  sub @T_OPEN uni003E' by greater_t_end;
  sub @T_OPEN uni007C' by bar_t_end;
  sub @T_OPEN uni002B' by plus_t_end;
  sub @T_OPEN uni002F' by slash_t_end;
  sub @T_OPEN uni005C' by bslash_t_end;
  sub @T_OPEN uni0040' by at_t_end;

  # Start (keeps standalone tilde/slash, slash/tilde, tilde/bar, and bar/tilde combinations unligatured)
  sub uni003C' uni007E @T_RAW by less_t_start;
  sub uni003E' uni007E @T_RAW by greater_t_start;
  sub uni007E' [uni007E tilde_h_start] by tilde_tile;
  sub uni007E' uni0040 by tilde_tile;
  sub uni0040' uni007E by at_t_start;
  sub uni007E' @T_BAR @T_RAW by tilde_tile;
  sub uni007E' [uni003C uni003E] @T_RAW by tilde_tile;
  sub uni007C' uni007E @T_RAW by bar_t_start;
  sub uni002B' uni007E @T_RAW by plus_t_start;
  sub uni002F' uni007E @T_RAW by slash_t_start;
  sub uni005C' uni007E @T_RAW by bslash_t_start;
}} ti_chain;

lookup eq_flare_and_breaks {{
  # Wire double-chevron flared openings for ==<< / >>== (matches HTML specimen)
  sub [equal_start equal_mid] less_e_mid' less_e_end by less_e_flare_next;
  sub greater_e_start greater_e_mid' [equal_mid equal_end] by greater_e_flare_prev;
  # Stop rails at opposing/back-to-back chevrons inside '=' chains (==><==, ==<>==)
  sub greater_e_mid' less_e_mid by greater_e_end;
  sub greater_e_end less_e_mid' by less_e_start;
  sub less_e_mid' greater_e_mid by less_e_end;
  sub less_e_end greater_e_mid' by greater_e_start;
}} eq_flare_and_breaks;

lookup tilde_before_hy {{
  # Only the '~' directly touching '-' transitions wave <-> flat (using 0..12 tiles when chained);
  # every interior '~' in any '-~...~-' / '~~...-' / '-~~...' run stays a continuous tilde_tile!
  sub [tilde_tile tilde_h_start tilde_h_to_wave tilde_h_from_wave] tilde_h_mid' [hyphen_mid hyphen_end] by tilde_h_from_wave;
  sub [tilde_h_start tilde_h_to_wave tilde_h_from_wave tilde_tile] tilde_h_mid' by tilde_tile;
  sub tilde_h_start' [tilde_h_mid tilde_h_from_wave tilde_tile] by tilde_tile;
  sub tilde_tile tilde_h_start' by tilde_h_from_wave;
  sub [hyphen_start hyphen_mid] tilde_h_mid' [tilde_h_mid tilde_h_end tilde_tile] by tilde_h_to_wave;
  sub [tilde_h_to_wave tilde_tile] tilde_h_end' by tilde_tile;
}} tilde_before_hy;

lookup tilde_at_phase {{
  # Match HTML specimen's exact 0.75-phase horizontal trough tangent at y = YC + 2.0 into/out of '@'
  sub tilde_tile' [at_t_mid at_t_end] by tilde_to_at;
  sub [at_t_start at_t_mid] tilde_tile' by tilde_from_at;
}} tilde_at_phase;

lookup hash_chain {{
  sub [hash_start hash_mid] uni0023' uni0023 by hash_mid;
  sub [hash_start hash_mid] uni0023' by hash_end;
  sub uni0023' uni0023 by hash_start;
}} hash_chain;

lookup collapse_exact {{
  # Restore exact handcrafted static glyphs ONLY when the run is isolated at exact length 2 or 3
  sub equal_start equal_mid equal_end by liga_003D_003D_003D;
  sub equal_start equal_end by liga_003D_003D;
  sub less_e_start equal_end by liga_003C_003D;
  sub greater_e_start equal_end by liga_003E_003D;
  sub exclam_e_start equal_mid equal_end by liga_0021_003D_003D;
  sub exclam_e_start equal_end by liga_0021_003D;
  sub colon_e_start equal_end by liga_003A_003D;
  sub slash_e_start equal_end by liga_002F_003D;
  sub hash_e_start equal_end by liga_0023_003D;
  sub bar_e_start equal_end by liga_007C_003D;
  sub equal_start greater_e_end by liga_003D_003E;
  sub hyphen_start greater_h_end by liga_002D_003E;
  sub less_h_start hyphen_end by liga_003C_002D;
  sub hyphen_start bar_h_end by liga_002D_007C;
  sub bar_h_start hyphen_end by liga_007C_002D;
}} collapse_exact;

lookup exact_ligas {{
{exact_block}
}} exact_ligas;

feature calt {{
  lookup exact_pre;
  lookup eq_mid;
  lookup eq_end;
  lookup eq_start;
  lookup eq_flare_and_breaks;
  lookup hy_mid;
  lookup hy_end;
  lookup hy_start;
  lookup un_mid;
  lookup un_end;
  lookup un_start;
  lookup ti_chain;
  lookup tilde_before_hy;
  lookup tilde_at_phase;
  lookup hash_chain;
  lookup collapse_exact;
  lookup exact_ligas;
}} calt;

{italic_liga_lookup}feature liga {{
  lookup exact_pre;
  lookup exact_ligas;{italic_liga_ref}
}} liga;

feature zero {{
  sub uni0030 by uni0030.zero;
}} zero;

feature ss01 {{
  sub uni0030 by uni0030.plain;
}} ss01;

feature ss02 {{
  sub uni0061 by uni0061.ss02;
  sub uni0067 by uni0067.ss02;
}} ss02;

feature cv01 {{
  sub uni0030 by uni0030.plain;
}} cv01;

feature cv02 {{
  sub uni0061 by uni0061.ss02;
}} cv02;

feature cv03 {{
  sub uni0067 by uni0067.ss02;
}} cv03;

feature cv04 {{
  sub uni0031 by uni0031.cv04;
}} cv04;

feature cv05 {{
  sub uni0069 by uni0069.cv05;
}} cv05;

feature cv06 {{
  sub uni006C by uni006C.cv06;
}} cv06;

feature cv07 {{
  sub uni0034 by uni0034.cv07;
}} cv07;

feature cv08 {{
  sub uni0037 by uni0037.cv08;
}} cv08;

feature cv09 {{
  sub uni0033 by uni0033.cv09;
}} cv09;

feature cv10 {{
  sub uni002A by uni002A.cv10;
}} cv10;

{italic_ss04_block}
{italic_ss05_block}
feature ss03 {{
{ss03_rules}{ss03_liga_rules}
}} ss03;

{italic_cv_blocks}
"""
    return fea_code


def build_font_with_ligatures(
    glyphs,
    ligs,
    tiles,
    out_ttf,
    *,
    style_name="Regular",
    slant_deg=0.0,
    stroke_grid=None,
):
    is_italic = abs(slant_deg) > 1e-6 or style_name.lower() == "italic"
    ps_style = style_name.replace(" ", "")
    ps_name = f"FilideFont-{ps_style}"
    ver_parts = VERSION.split(".")
    ver_id = f"{VERSION}.0" if len(ver_parts) == 2 else VERSION

    glyph_order = [".notdef"]
    cmap = {}
    tt_glyphs = {}
    metrics = {}

    notdef_pl = [[(2.6, 4.0), (9.4, 4.0), (9.4, 18.0), (2.6, 18.0), (2.6, 4.0)]]
    tt_glyphs[".notdef"] = geom_to_tt_glyph(
        polyline_to_font_geom(notdef_pl, slant_deg=slant_deg, stroke_grid=stroke_grid)
    )
    metrics[".notdef"] = (ADVANCE_UNITS, 0)

    cursive_map = {}
    if is_italic:
        from .glyphs.italic_cursive import build_italic_cursive
        cursive_map = build_italic_cursive()

    for ch in sorted(glyphs.keys(), key=ord):
        code = ord(ch)
        name = f"uni{code:04X}"
        glyph_order.append(name)
        cmap[code] = name
        eff_slant = 0.0 if is_upright_in_italic(code) else slant_deg
        src_pl = cursive_map.get(ch, glyphs[ch])
        geom = polyline_to_font_geom(src_pl, slant_deg=eff_slant, stroke_grid=stroke_grid)
        tt_glyphs[name] = geom_to_tt_glyph(geom)
        lsb = int(round(geom.bounds[0])) if (geom is not None and not geom.is_empty) else 0
        metrics[name] = (ADVANCE_UNITS * 2 if is_fullwidth(code) else ADVANCE_UNITS, lsb)

    # Single-cell connecting tiles (exact advance = 600)
    for tname, pls in tiles.items():
        glyph_order.append(tname)
        geom = polyline_to_font_geom(pls, slant_deg=slant_deg, stroke_grid=stroke_grid)
        tt_glyphs[tname] = geom_to_tt_glyph(geom)
        lsb = int(round(geom.bounds[0])) if (geom is not None and not geom.is_empty) else 0
        metrics[tname] = (ADVANCE_UNITS, lsb)

    # Multi-cell named ligatures
    lig_sorted = sorted(ligs.keys(), key=lambda s: (-len(s), s))
    for seq in lig_sorted:
        name = lig_glyph_name(seq)
        glyph_order.append(name)
        geom = polyline_to_font_geom(ligs[seq], slant_deg=slant_deg, stroke_grid=stroke_grid)
        tt_glyphs[name] = geom_to_tt_glyph(geom)
        lsb = int(round(geom.bounds[0])) if (geom is not None and not geom.is_empty) else 0
        metrics[name] = (ADVANCE_UNITS * len(seq), lsb)

    from .ligatures.italic_cursive_ligs import build_italic_cursive_ligatures, build_italic_l_chain_tiles, build_italic_tf_chain_tiles
    it_lig_map = build_italic_cursive_ligatures()
    it_lig_sorted = sorted(it_lig_map.keys(), key=lambda s: (-len(s), s))
    for seq in it_lig_sorted:
        name = f"liga_it_{seq}"
        glyph_order.append(name)
        geom = polyline_to_font_geom(it_lig_map[seq], slant_deg=slant_deg, stroke_grid=stroke_grid)
        tt_glyphs[name] = geom_to_tt_glyph(geom)
        lsb = int(round(geom.bounds[0])) if (geom is not None and not geom.is_empty) else 0
        metrics[name] = (ADVANCE_UNITS * len(seq), lsb)

    it_l_tiles = build_italic_l_chain_tiles()
    for name in sorted(it_l_tiles.keys()):
        w_cells, pls = it_l_tiles[name]
        glyph_order.append(name)
        geom = polyline_to_font_geom(pls, slant_deg=slant_deg, stroke_grid=stroke_grid)
        tt_glyphs[name] = geom_to_tt_glyph(geom)
        lsb = int(round(geom.bounds[0])) if (geom is not None and not geom.is_empty) else 0
        metrics[name] = (ADVANCE_UNITS * w_cells, lsb)

    it_tf_tiles = build_italic_tf_chain_tiles()
    for name in sorted(it_tf_tiles.keys()):
        w_cells, pls = it_tf_tiles[name]
        glyph_order.append(name)
        geom = polyline_to_font_geom(pls, slant_deg=slant_deg, stroke_grid=stroke_grid)
        tt_glyphs[name] = geom_to_tt_glyph(geom)
        lsb = int(round(geom.bounds[0])) if (geom is not None and not geom.is_empty) else 0
        metrics[name] = (ADVANCE_UNITS * w_cells, lsb)

    from .ligatures.upright_letter_ligs import build_upright_letter_ligatures, build_upright_tf_chain_tiles
    up_lig_map = build_upright_letter_ligatures()
    up_lig_sorted = sorted(up_lig_map.keys(), key=lambda s: (-len(s), s))
    for seq in up_lig_sorted:
        name = f"liga_up_{seq}"
        glyph_order.append(name)
        geom = polyline_to_font_geom(up_lig_map[seq], slant_deg=slant_deg, stroke_grid=stroke_grid)
        tt_glyphs[name] = geom_to_tt_glyph(geom)
        lsb = int(round(geom.bounds[0])) if (geom is not None and not geom.is_empty) else 0
        metrics[name] = (ADVANCE_UNITS * len(seq), lsb)

    up_tf_tiles = build_upright_tf_chain_tiles()
    for name in sorted(up_tf_tiles.keys()):
        w_cells, pls = up_tf_tiles[name]
        glyph_order.append(name)
        geom = polyline_to_font_geom(pls, slant_deg=slant_deg, stroke_grid=stroke_grid)
        tt_glyphs[name] = geom_to_tt_glyph(geom)
        lsb = int(round(geom.bounds[0])) if (geom is not None and not geom.is_empty) else 0
        metrics[name] = (ADVANCE_UNITS * w_cells, lsb)

    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder(glyph_order)
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(tt_glyphs)
    fb.setupHorizontalMetrics(metrics)
    caret_run = int(round(1000 * math.tan(math.radians(slant_deg)))) if slant_deg else 0
    fb.setupHorizontalHeader(
        ascent=820,
        descent=-230,
        lineGap=150,
        caretSlopeRise=1000,
        caretSlopeRun=caret_run,
    )
    fb.setupNameTable({
        "familyName": "Filide Font",
        "styleName": style_name,
        "uniqueFontIdentifier": f"{ps_name}-{ver_id}",
        "fullName": f"Filide Font {style_name}",
        "psName": ps_name,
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
        version=4,
        fsSelection=(0x0081 if is_italic else 0x00C0),  # USE_TYPO_METRICS | ITALIC / REGULAR
    )
    fb.setupPost(
        isFixedPitch=0,
        italicAngle=round(-float(slant_deg), 2),
        underlinePosition=-100,
        underlineThickness=65,
    )

    # OpenType GSUB:
    # 1. Contextual infinite-length chaining rules FIRST (for 5+ hyphens, equals, underscores, hashes, tildes)
    # 2. Exact Fira Code named ligatures (longest-first)
    # Exclude pure-repeat sequences that conflict with contextual chaining from rigid length caps
    # Universal 3-step OpenType contextual chaining architecture (length-independent, zero lookahead limits):
    #   Pass 1 (*_mark_mid):  Mark every non-terminal char in a rail run as *_mid
    #   Pass 2 (*_mark_end):  Mark every terminal raw char preceded by *_mid as *_end
    #   Pass 3 (*_mark_start): Mark every *_mid with no left neighbor in (*_start | *_mid) as *_start
    #   Pass 4 (collapse_exact): Restore exact handcrafted ligatures (e.g. === -> 3-bar, <= -> ⩽, >= -> ⩾)
    # This eliminates finite lookahead failures on arbitrary chains (===#, #====, ===##, ==@==, ----->, etc.).
    fea_code = build_fea_code(lig_sorted, italic_ligs=it_lig_sorted if is_italic else None, upright_ligs=up_lig_sorted)
    addOpenTypeFeaturesFromString(fb.font, fea_code)
    fb.font["OS/2"].xAvgCharWidth = ADVANCE_UNITS
    fb.font["head"].fontRevision = VERSION_FLOAT
    if is_italic:
        fb.font["head"].macStyle |= 0x02
    from fontTools.ttLib import newTable
    gasp = newTable("gasp")
    gasp.version = 1
    gasp.gaspRange = {0xFFFF: 0x000F}
    fb.font["gasp"] = gasp
    fb.font.save(out_ttf)
    print(f"Saved {out_ttf} with {len(glyph_order)} glyphs ({len(lig_sorted)} ligatures + {len(tiles)} infinite-chaining tiles).")

