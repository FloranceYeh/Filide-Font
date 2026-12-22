#!/usr/bin/env python3
"""Build FilideFont-Regular.ttf and export JSON metadata into dist/."""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
sys.path.insert(0, str(ROOT / "src"))

from filide_font import (
    build_all_glyphs,
    build_all_ligatures,
    build_connecting_tiles,
    build_font_with_ligatures,
    build_variable_font,
)
from filide_font.geometry import split_strokes_and_dots, split_strokes_dots_fills


def main():
    DIST.mkdir(parents=True, exist_ok=True)
    glyphs = build_all_glyphs()

    overrides_path = DIST / "dyn_lig_overrides.json"
    if not overrides_path.exists():
        raise FileNotFoundError(
            f"Missing {overrides_path}; run `node scripts/sync_overrides.mjs` first."
        )
    ligs, applied = build_all_ligatures(glyphs, overrides_path=overrides_path)
    tiles = build_connecting_tiles()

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
        from fontTools.ttLib import TTFont

        for ttf_path in (out_ttf, out_italic, out_vf):
            woff2_path = ttf_path.with_suffix(".woff2")
            ft = TTFont(str(ttf_path))
            ft.flavor = "woff2"
            ft.save(str(woff2_path))
            ratio = (1.0 - woff2_path.stat().st_size / ttf_path.stat().st_size) * 100.0
            print(
                f"Saved dist/{woff2_path.name} "
                f"({woff2_path.stat().st_size / 1024:.1f} KB, -{ratio:.1f}% vs TTF)"
            )
    except ImportError:
        print("Skipping WOFF2 export (install brotli to enable).")

    print(
        f"Built dist/{out_ttf.name}: {len(glyphs)} ASCII, "
        f"{len(ligs)} ligatures, {len(tiles)} tiles, {applied} dynamic overrides."
    )


if __name__ == "__main__":
    main()
