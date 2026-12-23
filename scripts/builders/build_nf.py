#!/usr/bin/env python3
"""Standalone builder for Filide Font NF / NFM (Nerd Fonts v3.5.1 editions).

Supports both static TTFs and variable fonts (VF) as base inputs, preserving all
existing Filide glyphs, CJK glyphs, OpenType GSUB features, and gvar deltas.

  - nf  (Filide Font NF):  advance = 1200 (2:1 dual-cell), icon = 900 (150 padding/side)
                           Best for editors/GUIs and modern terminals with a space after icons.
  - nfm (Filide Font NFM): advance = 600  (1:1 single-cell), icon = 600 (zero overhang)
                           Strictly monospaced for compact status bars & no-space terminals.

Source: Official SymbolsNerdFontMono-Regular.ttf from ryanoasis/nerd-fonts (v3.5.1).
"""

import argparse
from pathlib import Path

from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._c_m_a_p import CmapSubtable

import sys
ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / 'src'))
from filide_font import cli_log
DEFAULT_BASE_TTF = ROOT / "dist" / "FilideFont-Regular.ttf"
DEFAULT_SYMBOLS_TTF = ROOT / "sources" / "nf_symbols" / "SymbolsNerdFontMono-Regular.ttf"

# Source metrics verified from SymbolsNerdFontMono-Regular.ttf (v3.5.1)
NF_SRC_UPM = 2048.0
NF_MID_Y = (1638.0 + (-410.0)) / 2.0  # 614.0

VARIANTS = {
    "nf": {
        "family": "Filide Font NF",
        "ps_name": "FilideFontNF-Regular",
        "advance": 1200,
        "icon_box": 900.0,
        "target_mid_y": 325.0,
        "out": ROOT / "dist" / "nf" / "FilideFontNF-Regular.ttf",
    },
    "nfm": {
        "family": "Filide Font NFM",
        "ps_name": "FilideFontNFM-Regular",
        "advance": 600,
        "icon_box": 600.0,
        "target_mid_y": 305.0,
        "out": ROOT / "dist" / "nfm" / "FilideFontNFM-Regular.ttf",
    },
}


def rename_font(tt: TTFont, family: str, subfamily: str, ps_name: str) -> None:
    """Update name table records so NF/NFM install cleanly beside Filide Font."""
    full_name = f"{family} {subfamily}" if subfamily != "Regular" else family
    name_tbl = tt["name"]
    updates = {
        1: family,
        2: subfamily,
        3: ps_name,
        4: full_name,
        6: ps_name,
        16: family,
        17: subfamily,
    }
    for name_id, val in updates.items():
        name_tbl.setName(val, name_id, 3, 1, 0x0409)
        name_tbl.setName(val, name_id, 1, 0, 0)


def build_variant(
    variant: str,
    base_ttf_path: Path = DEFAULT_BASE_TTF,
    symbols_ttf_path: Path = DEFAULT_SYMBOLS_TTF,
    out_ttf_path: Path | None = None,
    make_woff2: bool = True,
    family: str | None = None,
    subfamily: str = "Regular",
    ps_name: str | None = None,
) -> Path:
    cfg = VARIANTS[variant]
    dst_path = out_ttf_path or cfg["out"]
    out_family = family or cfg["family"]
    out_ps_name = ps_name or cfg["ps_name"]

    if not base_ttf_path.exists():
        raise FileNotFoundError(
            f"Base font not found: {base_ttf_path} (run scripts/build.py first)"
        )
    if not symbols_ttf_path.exists():
        raise FileNotFoundError(f"Nerd Fonts symbols TTF not found: {symbols_ttf_path}")

    base = TTFont(base_ttf_path)
    nf = TTFont(symbols_ttf_path)

    # Decompile gvar on variable fonts before adding glyphs so gvar.glyphCount
    # stays synchronized with GlyphOrder upon save.
    has_gvar = "gvar" in base
    gvar = base["gvar"] if has_gvar else None
    if has_gvar:
        _ = gvar.variations

    f_cm = dict(base.getBestCmap())
    nf_cm = nf.getBestCmap()
    nf_glyf = nf["glyf"]
    base_glyf = base["glyf"]
    base_hmtx = base["hmtx"]
    glyph_order = list(base.getGlyphOrder())
    used_names = set(glyph_order)

    advance = cfg["advance"]
    icon_box = cfg["icon_box"]
    scale = icon_box / NF_SRC_UPM
    dx = (advance - icon_box) / 2.0
    dy = cfg["target_mid_y"] - NF_MID_Y * scale

    # Ensure cmap format 12 exists for non-BMP icons (e.g., MDI U+F0001..U+F1AF0)
    has_fmt12 = any(t.format == 12 and t.platformID == 3 for t in base["cmap"].tables)
    if not has_fmt12:
        st12 = CmapSubtable.newSubtable(12)
        st12.platformID = 3
        st12.platEncID = 10
        st12.language = 0
        st12.cmap = dict(f_cm)
        base["cmap"].tables.append(st12)

    added = 0
    skipped = 0
    for cp in sorted(nf_cm):
        if cp in f_cm:
            skipped += 1
            continue
        src_gn = nf_cm[cp]
        dst_gn = f"nf_{cp:04X}"
        if dst_gn in used_names:
            continue
        pen = TTGlyphPen(nf_glyf)
        tpen = TransformPen(pen, (scale, 0, 0, scale, dx, dy))
        nf_glyf[src_gn].draw(tpen, nf_glyf)
        g = pen.glyph()
        g.recalcBounds(base_glyf)
        base_glyf[dst_gn] = g
        lsb = g.xMin if g.numberOfContours != 0 else 0
        base_hmtx[dst_gn] = (advance, lsb)
        if has_gvar:
            gvar.variations[dst_gn] = []
        glyph_order.append(dst_gn)
        used_names.add(dst_gn)
        for tbl in base["cmap"].tables:
            if tbl.format == 4 and cp <= 0xFFFF and tbl.isUnicode():
                tbl.cmap[cp] = dst_gn
            elif tbl.format == 12 and tbl.isUnicode():
                tbl.cmap[cp] = dst_gn
        added += 1

    base.setGlyphOrder(glyph_order)
    base["maxp"].numGlyphs = len(glyph_order)
    rename_font(base, out_family, subfamily, out_ps_name)

    dst_path.parent.mkdir(parents=True, exist_ok=True)
    base.save(dst_path)

    # Verify output integrity
    check = TTFont(dst_path)
    gsub_feats = sorted(
        {fr.FeatureTag for fr in check["GSUB"].table.FeatureList.FeatureRecord}
    )
    rel_dst = dst_path.relative_to(ROOT).as_posix() if dst_path.is_relative_to(ROOT) else dst_path.as_posix()
    vf_tag = " [VF]" if has_gvar else ""
    nf_detail = (
        f"{dst_path.stat().st_size / (1024 * 1024):.2f} MB, "
        f"+{added:,} icons (skipped {skipped} overlaps), "
        f"glyphs={len(check.getGlyphOrder()):,}, "
        f"cmap={len(check.getBestCmap()):,}, "
        f"GSUB={len(gsub_feats)}, "
        f"advance={advance}/icon={int(icon_box)}"
    )
    print(cli_log.saved(f"{variant}{vf_tag}", rel_dst, nf_detail))

    if make_woff2:
        w2_path = dst_path.with_suffix(".woff2")
        w2_font = TTFont(dst_path)
        w2_font.flavor = "woff2"
        w2_font.save(w2_path)
        rel_w2 = w2_path.relative_to(ROOT).as_posix() if w2_path.is_relative_to(ROOT) else w2_path.as_posix()
        print(cli_log.saved(variant, rel_w2, f"{w2_path.stat().st_size / (1024 * 1024):.2f} MB"))

    return dst_path


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Build Filide Font NF (1200/900) and NFM (600/600) Nerd Fonts editions."
    )
    parser.add_argument(
        "--variant",
        choices=["nf", "nfm", "all"],
        default="all",
        help="Which edition to build (default: all)",
    )
    parser.add_argument("--base", type=Path, default=DEFAULT_BASE_TTF)
    parser.add_argument("--symbols", type=Path, default=DEFAULT_SYMBOLS_TTF)
    parser.add_argument("--out", type=Path, default=None)
    parser.add_argument("--family", type=str, default=None)
    parser.add_argument("--subfamily", type=str, default="Regular")
    parser.add_argument("--ps-name", type=str, default=None)
    parser.add_argument("--no-woff2", action="store_true")
    args = parser.parse_args()

    targets = ["nf", "nfm"] if args.variant == "all" else [args.variant]
    if (args.out is not None or args.family is not None or args.ps_name is not None) and len(targets) > 1:
        raise ValueError("--out / --family / --ps-name can only be used with a single --variant")

    for v in targets:
        build_variant(
            variant=v,
            base_ttf_path=args.base,
            symbols_ttf_path=args.symbols,
            out_ttf_path=args.out,
            make_woff2=not args.no_woff2,
            family=args.family,
            subfamily=args.subfamily,
            ps_name=args.ps_name,
        )


if __name__ == "__main__":
    main()
