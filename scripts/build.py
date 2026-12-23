#!/usr/bin/env python3
"""Build FilideFont static weights, Italic, Variable Font, WOFF2, and JSON metadata."""

import argparse
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
WEIGHTS_TTF = DIST / "weights" / "ttf"
WEIGHTS_WOFF2 = DIST / "weights" / "woff2"
sys.path.insert(0, str(ROOT / "src"))

from filide_font import (
    build_all_glyphs,
    build_all_ligatures,
    build_connecting_tiles,
    build_font_with_ligatures,
    build_variable_font,
)
from filide_font import cli_log
from filide_font.constants import FONT_VERSION_STR, VERSION
from filide_font.geometry import split_strokes_and_dots, split_strokes_dots_fills
from filide_font.glyphs.alternates import build_alternates

STATIC_INSTANCES = [
    ("Light",          "Light",           300,   0.0, False),
    ("Regular",        "Regular",         400,   0.0, False),
    ("Medium",         "Medium",          500,   0.0, False),
    ("SemiBold",       "SemiBold",        600,   0.0, False),
    ("Bold",           "Bold",            700,   0.0, True),
    ("LightItalic",    "Light Italic",    300, -10.0, False),
    ("Italic",         "Italic",          400, -10.0, False),
    ("MediumItalic",   "Medium Italic",   500, -10.0, False),
    ("SemiBoldItalic", "SemiBold Italic", 600, -10.0, False),
    ("BoldItalic",     "Bold Italic",     700, -10.0, True),
]


def _set_instance_names(ft, file_stem, subfamily, weight_cls, slnt, is_bold):
    is_italic = slnt < 0
    ver_parts = VERSION.split(".")
    ver_id = f"{VERSION}.0" if len(ver_parts) == 2 else VERSION
    ps_name = f"FilideFont-{file_stem}"
    full_name = f"Filide Font {subfamily}" if subfamily != "Regular" else "Filide Font"
    uniq_id = f"{ps_name}-{ver_id}"

    name_tbl = ft["name"]
    name_tbl.setName("Filide Font", 1, 3, 1, 0x409)
    name_tbl.setName(subfamily, 2, 3, 1, 0x409)
    name_tbl.setName(uniq_id, 3, 3, 1, 0x409)
    name_tbl.setName(full_name, 4, 3, 1, 0x409)
    name_tbl.setName(FONT_VERSION_STR, 5, 3, 1, 0x409)
    name_tbl.setName(ps_name, 6, 3, 1, 0x409)
    name_tbl.setName("Filide Font", 16, 3, 1, 0x409)
    name_tbl.setName(subfamily, 17, 3, 1, 0x409)

    if "OS/2" in ft:
        ft["OS/2"].usWeightClass = weight_cls
        fs_sel = ft["OS/2"].fsSelection
        fs_sel &= ~((1 << 0) | (1 << 5) | (1 << 6))  # clear ITALIC, BOLD, REGULAR
        if is_italic:
            fs_sel |= (1 << 0)
        if is_bold:
            fs_sel |= (1 << 5)
        if not is_italic and not is_bold and weight_cls == 400:
            fs_sel |= (1 << 6)
        ft["OS/2"].fsSelection = fs_sel
    if "head" in ft:
        mac_style = ft["head"].macStyle
        mac_style &= ~((1 << 0) | (1 << 1))
        if is_bold:
            mac_style |= (1 << 0)
        if is_italic:
            mac_style |= (1 << 1)
        ft["head"].macStyle = mac_style
    if "post" in ft:
        ft["post"].italicAngle = float(slnt)


def main():
    DIST.mkdir(parents=True, exist_ok=True)
    WEIGHTS_TTF.mkdir(parents=True, exist_ok=True)
    WEIGHTS_WOFF2.mkdir(parents=True, exist_ok=True)

    glyphs = build_all_glyphs()

    ligs, applied = build_all_ligatures(glyphs)
    tiles = build_connecting_tiles()
    tiles.update(build_alternates())
    from filide_font.glyphs.italic_cursive import build_italic_cursive
    for _ch in sorted(build_italic_cursive().keys()):
        tiles[f"uni{ord(_ch):04X}.ss03"] = glyphs[_ch]

    out_ttf = DIST / "FilideFont-Regular.ttf"
    build_font_with_ligatures(glyphs, ligs, tiles, str(out_ttf))

    out_italic = DIST / "FilideFont-Italic.ttf"
    build_font_with_ligatures(
        glyphs,
        ligs,
        tiles,
        str(out_italic),
        style_name="Italic",
        slant_deg=10.0,
    )

    out_vf = DIST / "FilideFont-VF.ttf"
    build_variable_font(glyphs, ligs, tiles, str(out_vf))

    # Build static TTF weights directly (clean simplified contours, matching Regular/Italic)
    from fontTools.ttLib import TTFont
    from filide_font.constants import STROKE_GRID

    def _wght_to_stroke_grid(wght_val: int) -> float:
        # Linear interpolation matching vf_builder.py: 300->1.0, 400->STROKE_GRID (1.6), 700->2.4
        if wght_val <= 400:
            return 1.0 + (STROKE_GRID - 1.0) * (wght_val - 300) / 100.0
        return STROKE_GRID + (2.4 - STROKE_GRID) * (wght_val - 400) / 300.0

    static_ttfs = []
    for file_stem, subfamily, wght, slnt, is_bold in STATIC_INSTANCES:
        dest = WEIGHTS_TTF / f"FilideFont-{file_stem}.ttf"
        if file_stem == "Regular":
            shutil.copy2(out_ttf, dest)
        elif file_stem == "Italic":
            shutil.copy2(out_italic, dest)
        else:
            build_font_with_ligatures(
                glyphs,
                ligs,
                tiles,
                str(dest),
                style_name=subfamily,
                slant_deg=-float(slnt),
                stroke_grid=_wght_to_stroke_grid(wght),
            )
            ft = TTFont(str(dest))
            _set_instance_names(ft, file_stem, subfamily, wght, slnt, is_bold)
            ft.save(str(dest))
        static_ttfs.append(dest)
    print(cli_log.saved("build", "dist/weights/ttf/", f"{len(static_ttfs)} static TTF weights"))

    # Export JSON metadata into dist/
    glyph_export = {}
    for ch, pls in glyphs.items():
        d_str, dots, fills = split_strokes_dots_fills(pls)
        entry = {"d": d_str, "dots": dots}
        if fills:
            entry["fills"] = fills
        glyph_export[ch] = entry
    (DIST / "glyphs_data.json").write_text(
        json.dumps(glyph_export, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    lig_export = {}
    for seq, pls in ligs.items():
        d_str, dots = split_strokes_and_dots(pls)
        lig_export[seq] = {"len": len(seq), "d": d_str, "dots": dots}
    (DIST / "ligatures_data.json").write_text(
        json.dumps(lig_export, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    # Export WOFF2 web fonts when brotli is available
    try:
        import brotli  # noqa: F401

        for ttf_path in (out_ttf, out_italic, out_vf):
            woff2_path = ttf_path.with_suffix(".woff2")
            ft = TTFont(str(ttf_path))
            ft.flavor = "woff2"
            ft.save(str(woff2_path))
            ratio = (1.0 - woff2_path.stat().st_size / ttf_path.stat().st_size) * 100.0
            print(cli_log.saved("build", f"dist/{woff2_path.name}", f"{woff2_path.stat().st_size / 1024:.1f} KB, -{ratio:.1f}% vs TTF"))
        for st_ttf in static_ttfs:
            w2_dest = WEIGHTS_WOFF2 / st_ttf.with_suffix(".woff2").name
            ft = TTFont(str(st_ttf))
            ft.flavor = "woff2"
            ft.save(str(w2_dest))
        print(cli_log.saved("build", "dist/weights/woff2/", f"{len(static_ttfs)} static WOFF2 weights"))
    except ImportError:
        print(f"{cli_log.tag('build')} {cli_log.warn('Skipping WOFF2 export (install brotli to enable).')}")

    print(cli_log.saved("build", f"dist/{out_ttf.name}", f"{len(glyphs)} glyphs, {len(ligs)} ligatures, {len(tiles)} tiles, {applied} overrides"))

    # Auto-sync filide-font-specimen.html (GLYPHS, UI counts, embedded preview WOFF2s)
    try:
        sys.path.insert(0, str(ROOT / "scripts" / "tools"))
        from sync_specimen import sync_specimen
        sync_specimen(update_fonts=True)
    except Exception as exc:
        print(f"{cli_log.tag('build')} {cli_log.warn(f'Skipping specimen auto-sync: {exc}')}")


def _parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(
        description="Unified builder for Filide Font (base, CJK/regional, NF/NFM, multi-weight, VF)."
    )
    ap.add_argument(
        "--region",
        type=str,
        default=None,
        help="Lightweight regional CJK edition: sc, tc, jp, kr, or all (case-insensitive).",
    )
    ap.add_argument(
        "--cjk",
        nargs="?",
        const="__bare__",
        default=None,
        help="Full CJK edition (U+4E00-U+9FFF + Kana + Hangul), optionally with region or all (e.g. --cjk SC, --cjk all).",
    )
    ap.add_argument("--nf", action="store_true", help="Overlay Nerd Fonts v3.5.1 dual-cell icons (1200/900).")
    ap.add_argument("--nfm", action="store_true", help="Overlay Nerd Fonts v3.5.1 single-cell icons (600/600).")
    ap.add_argument(
        "--weights",
        type=str,
        default=None,
        help="Comma-separated static weights (e.g. Light,Regular,Bold), '3tier', 'all', or 'none'.",
    )
    ap.add_argument("--vf", action="store_true", help="Also build Variable Font (base, NF, SC/TC, CJK-SC/TC).")
    ap.add_argument("--skip-base", action="store_true", help="Skip rebuilding base font if dist/ outputs exist.")
    ap.add_argument(
        "--all",
        action="store_true",
        help="Build complete Release matrix (base, NF/NFM, SC/TC/JP/KR 5-tier + SC/TC VF, NF-CJK) and package 17 ZIPs.",
    )
    ap.add_argument("--no-woff2", action="store_true", help="Skip WOFF2 export for CJK/NF variants.")
    return ap.parse_args()


def _run_extended_build(args: argparse.Namespace) -> None:
    if args.nf and args.nfm:
        raise SystemExit("Error: pass either --nf or --nfm, not both.")

    sys.path.insert(0, str(ROOT / "scripts"))
    sys.path.insert(0, str(ROOT / "scripts" / "builders"))
    from build_cjk import VARIANTS as CJK_VARIANTS, build_variant as build_cjk_variant, build_variant_vf, parse_weights
    from build_nf import build_variant as build_nf_variant

    if args.all:
        from package_release import build_group_specs, _pack_zip
        base_needed = not (args.skip_base and (DIST / "FilideFont-Regular.ttf").exists() and (DIST / "FilideFont-VF.ttf").exists())
        if base_needed:
            main()
        else:
            print(f"{cli_log.tag('build')} {cli_log.dim('Reusing existing base outputs in dist/ (--skip-base).')}")

        five_tier = ["Light", "Regular", "Medium", "SemiBold", "Bold"]
        make_woff2 = not args.no_woff2

        # Base NF (VF + 5 static) & NFM (5 static)
        build_nf_variant(
            variant="nf",
            base_ttf_path=DIST / "FilideFont-VF.ttf",
            out_ttf_path=DIST / "nf" / "FilideFontNF-VF.ttf",
            make_woff2=make_woff2,
            family="Filide Font NF VF",
            subfamily="Regular",
            ps_name="FilideFontNFVF-Regular",
        )
        for w in five_tier:
            build_nf_variant(
                variant="nf",
                base_ttf_path=DIST / "weights" / "ttf" / f"FilideFont-{w}.ttf",
                out_ttf_path=DIST / "nf" / f"FilideFontNF-{w}.ttf",
                make_woff2=make_woff2,
                family="Filide Font NF",
                subfamily=w,
                ps_name=f"FilideFontNF-{w}",
            )
            build_nf_variant(
                variant="nfm",
                base_ttf_path=DIST / "weights" / "ttf" / f"FilideFont-{w}.ttf",
                out_ttf_path=DIST / "nfm" / f"FilideFontNFM-{w}.ttf",
                make_woff2=make_woff2,
                family="Filide Font NFM",
                subfamily=w,
                ps_name=f"FilideFontNFM-{w}",
            )

        # All 4 regional CJK editions (5 static + SC/TC VF) + NF overlay
        for loc in ("sc", "tc", "jp", "kr"):
            cfg = CJK_VARIANTS[loc]
            upper = loc.upper()
            cached_vf = None
            if cfg.get("supports_vf"):
                from fontTools.ttLib import TTFont
                from build_cjk import collect_target_codepoints, get_subsetted_vf_cache, resolve_base_ttf
                vf_src = cfg["source"]
                if vf_src.exists() and "fvar" in TTFont(str(vf_src)):
                    base_cmap = TTFont(str(resolve_base_ttf("Regular"))).getBestCmap()
                    target_cps = collect_target_codepoints(cfg["default_charset"])
                    cached_vf, _ = get_subsetted_vf_cache(loc, vf_src, base_cmap, target_cps, cfg["default_charset"])
            for w in five_tier:
                cjk_ttf = build_cjk_variant(
                    variant=loc,
                    weight=w,
                    make_woff2=make_woff2,
                    cached_vf_path=cached_vf,
                )
                build_nf_variant(
                    variant="nf",
                    base_ttf_path=cjk_ttf,
                    out_ttf_path=DIST / f"nf-{loc}" / f"FilideFontNF-{upper}-{w}.ttf",
                    make_woff2=make_woff2,
                    family=f"Filide Font NF {upper}",
                    subfamily=w,
                    ps_name=f"FilideFontNF{upper}-{w}",
                )
            if cfg.get("supports_vf"):
                cjk_vf = build_variant_vf(variant=loc, make_woff2=make_woff2)
                build_nf_variant(
                    variant="nf",
                    base_ttf_path=cjk_vf,
                    out_ttf_path=DIST / f"nf-{loc}" / f"FilideFontNF-{upper}-VF.ttf",
                    make_woff2=make_woff2,
                    family=f"Filide Font NF {upper} VF",
                    subfamily="Regular",
                    ps_name=f"FilideFontNF{upper}VF-Regular",
                )

        # Package all 17 Release ZIPs + .sha256
        for zip_name, files in build_group_specs("all"):
            _pack_zip(zip_name, files)
        return

    # Resolve CJK variants (region only -> lightweight; --cjk [region|all] -> full CJK)
    region = args.region.lower() if args.region else None
    cjk_variants: list[str] = []
    if args.cjk is not None:
        if args.cjk != "__bare__":
            cjk_loc = args.cjk.lower()
        elif region is not None:
            cjk_loc = region
        else:
            cjk_loc = "sc"
            print("[build] --cjk specified without region; defaulting to 'sc' (full CJK).")
        if cjk_loc == "all":
            cjk_variants = ["cjk-sc", "cjk-tc", "cjk-jp", "cjk-kr"]
        elif cjk_loc in ("sc", "tc", "jp", "kr"):
            cjk_variants = [f"cjk-{cjk_loc}"]
        else:
            raise SystemExit(f"Unsupported CJK region: {cjk_loc} (expected sc, tc, jp, kr, or all)")
    elif region is not None:
        if region == "all":
            cjk_variants = ["sc", "tc", "jp", "kr"]
        elif region in ("sc", "tc", "jp", "kr"):
            cjk_variants = [region]
        else:
            raise SystemExit(f"Unsupported region: {region} (expected sc, tc, jp, kr, or all)")

    # Resolve weights list
    if args.weights is not None:
        weights = parse_weights(args.weights)
    elif args.vf:
        weights = []
    else:
        weights = ["Light", "Regular", "Medium", "SemiBold", "Bold"]

    nf_kind = "nf" if args.nf else ("nfm" if args.nfm else None)
    make_woff2 = not args.no_woff2

    # Ensure base outputs exist
    base_needed = not (args.skip_base and (DIST / "FilideFont-Regular.ttf").exists() and (DIST / "FilideFont-VF.ttf").exists())
    if base_needed:
        main()
    else:
        print(f"{cli_log.tag('build')} {cli_log.dim('Reusing existing base outputs in dist/ (--skip-base).')}")

    if not cjk_variants and nf_kind is None:
        return

    # 1. Pure NF / NFM (no CJK)
    if not cjk_variants and nf_kind is not None:
        tag = nf_kind.upper()
        for w in weights:
            src_ttf = DIST / "weights" / "ttf" / f"FilideFont-{w}.ttf"
            out_ttf = DIST / nf_kind / f"FilideFont{tag}-{w}.ttf"
            build_nf_variant(
                variant=nf_kind,
                base_ttf_path=src_ttf,
                out_ttf_path=out_ttf,
                make_woff2=make_woff2,
                family=f"Filide Font {tag}",
                subfamily=w,
                ps_name=f"FilideFont{tag}-{w}",
            )
        if args.vf:
            build_nf_variant(
                variant=nf_kind,
                base_ttf_path=DIST / "FilideFont-VF.ttf",
                out_ttf_path=DIST / nf_kind / f"FilideFont{tag}-VF.ttf",
                make_woff2=make_woff2,
                family=f"Filide Font {tag} VF",
                subfamily="Regular",
                ps_name=f"FilideFont{tag}VF-Regular",
            )
        return

    # 2. CJK / regional (one or all four locales, with optional NF / NFM overlay)
    for cjk_variant in cjk_variants:
        cfg = CJK_VARIANTS[cjk_variant]
        loc_tag = cjk_variant.upper().replace("-", "")  # e.g. SC, CJKSC
        loc_dir = cjk_variant
        nf_prefix = nf_kind.upper() if nf_kind else ""
        nf_label = cjk_variant.upper()  # e.g. SC, CJK-SC

        # Cache VF subset once when building multiple weights and/or VF
        cached_vf = None
        if cfg.get("supports_vf") and (args.vf or len(weights) > 1):
            from fontTools.ttLib import TTFont
            from build_cjk import collect_target_codepoints, get_subsetted_vf_cache, resolve_base_ttf
            vf_src = cfg["source"]
            if vf_src.exists() and "fvar" in TTFont(str(vf_src)):
                base_cmap = TTFont(str(resolve_base_ttf("Regular"))).getBestCmap()
                target_cps = collect_target_codepoints(cfg["default_charset"])
                cached_vf, _ = get_subsetted_vf_cache(cjk_variant, vf_src, base_cmap, target_cps, cfg["default_charset"])

        for w in weights:
            cjk_ttf = build_cjk_variant(
                variant=cjk_variant,
                weight=w,
                make_woff2=make_woff2 and nf_kind is None,
                cached_vf_path=cached_vf,
            )
            if nf_kind is not None:
                out_ttf = DIST / f"{nf_kind}-{loc_dir}" / f"FilideFont{nf_prefix}-{nf_label}-{w}.ttf"
                build_nf_variant(
                    variant=nf_kind,
                    base_ttf_path=cjk_ttf,
                    out_ttf_path=out_ttf,
                    make_woff2=make_woff2,
                    family=f"Filide Font {nf_prefix} {nf_label.replace('-', ' ')}",
                    subfamily=w,
                    ps_name=f"FilideFont{nf_prefix}{loc_tag}-{w}",
                )

        if args.vf:
            if cfg.get("supports_vf"):
                cjk_vf = build_variant_vf(
                    variant=cjk_variant,
                    make_woff2=make_woff2 and nf_kind is None,
                )
                if nf_kind is not None:
                    out_vf = DIST / f"{nf_kind}-{loc_dir}" / f"FilideFont{nf_prefix}-{nf_label}-VF.ttf"
                    build_nf_variant(
                        variant=nf_kind,
                        base_ttf_path=cjk_vf,
                        out_ttf_path=out_vf,
                        make_woff2=make_woff2,
                        family=f"Filide Font {nf_prefix} {nf_label.replace('-', ' ')} VF",
                        subfamily="Regular",
                        ps_name=f"FilideFont{nf_prefix}{loc_tag}VF-Regular",
                    )
            else:
                print(f"[build] VF skipped for {cjk_variant} (upstream {cfg['source_label']} has no native VF).")


if __name__ == "__main__":
    cli_args = _parse_args()
    has_extended = any([
        cli_args.region is not None,
        cli_args.cjk is not None,
        cli_args.nf,
        cli_args.nfm,
        cli_args.weights is not None,
        cli_args.vf,
        cli_args.all,
        cli_args.skip_base,
    ])
    if has_extended:
        _run_extended_build(cli_args)
    else:
        main()
