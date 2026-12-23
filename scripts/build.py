#!/usr/bin/env python3
"""Build FilideFont static weights, Italic, Variable Font, WOFF2, and JSON metadata."""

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
from filide_font.constants import FONT_VERSION_STR, VERSION
from filide_font.geometry import split_strokes_and_dots, split_strokes_dots_fills
from filide_font.glyphs.alternates import build_alternates

STATIC_INSTANCES = [
    ("Light",        "Light",        300,   0.0, False),
    ("Regular",      "Regular",      400,   0.0, False),
    ("Medium",       "Medium",       500,   0.0, False),
    ("SemiBold",     "SemiBold",     600,   0.0, False),
    ("Bold",         "Bold",         700,   0.0, True),
    ("LightItalic",  "Light Italic", 300, -10.0, False),
    ("Italic",       "Italic",       400, -10.0, False),
    ("BoldItalic",   "Bold Italic",  700, -10.0, True),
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
    print(f"Saved {len(static_ttfs)} static TTF weights into dist/weights/ttf/.")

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
            print(
                f"Saved dist/{woff2_path.name} "
                f"({woff2_path.stat().st_size / 1024:.1f} KB, -{ratio:.1f}% vs TTF)"
            )
        for st_ttf in static_ttfs:
            w2_dest = WEIGHTS_WOFF2 / st_ttf.with_suffix(".woff2").name
            ft = TTFont(str(st_ttf))
            ft.flavor = "woff2"
            ft.save(str(w2_dest))
        print(f"Saved {len(static_ttfs)} static WOFF2 weights into dist/weights/woff2/.")
    except ImportError:
        print("Skipping WOFF2 export (install brotli to enable).")

    print(
        f"Built dist/{out_ttf.name}: {len(glyphs)} ASCII, "
        f"{len(ligs)} ligatures, {len(tiles)} tiles, {applied} dynamic overrides."
    )

    # Auto-sync filide-font-specimen.html (GLYPHS, UI counts, embedded preview WOFF2s)
    try:
        from scripts.sync_specimen import sync_specimen
        sync_specimen(update_fonts=True)
    except Exception:
        try:
            from sync_specimen import sync_specimen
            sync_specimen(update_fonts=True)
        except Exception as exc:
            print(f"Skipping specimen auto-sync: {exc}")


if __name__ == "__main__":
    main()
