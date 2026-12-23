#!/usr/bin/env python3
"""Opt-in standalone builder for Filide Font Text (proportional / non-mono edition).

NOT part of the official Mono release pipeline (.github/workflows/release.yml).
Users who want a proportional reading/UI variant can run this script directly:

    python3 scripts/builders/build_text.py
    python3 scripts/builders/build_text.py --weights all
    python3 scripts/builders/build_text.py --base dist/FilideFont-Regular.ttf --woff2

What it does:
  1. Drops all programming ligatures, chaining tiles, and the GSUB table.
  2. Recomputes proportional advanceWidth and side bearings from each glyph's
     real horizontal ink bounds (xMin..xMax), shifting contours so text flows
     naturally without monospace padding.
  3. Keeps fixed cell widths for Box Drawing / Block Elements / Braille and
     fullwidth CJK glyphs so symbols and mixed CJK never collapse.
  4. Renames the family to "Filide Font Text" with proportional PANOSE (2, 3)
     so it installs cleanly alongside the official monospace "Filide Font".
"""

import argparse
import sys
from pathlib import Path

from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "src"))
from filide_font import cli_log  # noqa: E402
from filide_font.constants import is_fullwidth  # noqa: E402

DIST = ROOT / "dist"
DEFAULT_BASE = DIST / "FilideFont-Regular.ttf"
WEIGHTS_DIR = DIST / "weights" / "ttf"
OUT_DIR = DIST / "text"

ALL_10_WEIGHTS = [
    "Light", "Regular", "Medium", "SemiBold", "Bold",
    "LightItalic", "Italic", "MediumItalic", "SemiBoldItalic", "BoldItalic",
]
SUBFAMILY_OF = {
    "LightItalic": "Light Italic",
    "MediumItalic": "Medium Italic",
    "SemiBoldItalic": "SemiBold Italic",
    "BoldItalic": "Bold Italic",
}

KEEP_FIXED_RANGES = (
    (0x2500, 0x259F),  # Box Drawing & Block Elements
    (0x2800, 0x28FF),  # Braille Patterns
)

NARROW_PUNCT = set(".,:;!'|`")


def _rel(path: Path) -> str:
    return path.relative_to(ROOT).as_posix() if path.is_relative_to(ROOT) else path.as_posix()


def _in_fixed_range(cp: int) -> bool:
    return any(lo <= cp <= hi for lo, hi in KEEP_FIXED_RANGES)


def _rename_text_font(tt: TTFont, weight: str) -> None:
    family = "Filide Font Text"
    subfamily = SUBFAMILY_OF.get(weight, weight)
    ps_name = f"FilideFontText-{weight}"
    full_name = family if subfamily == "Regular" else f"{family} {subfamily}"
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

    if "OS/2" in tt:
        tt["OS/2"].panose.bFamilyType = 2
        tt["OS/2"].panose.bProportion = 3  # Modern proportional sans (non-mono)
    if "post" in tt:
        tt["post"].isFixedPitch = 0


def _shift_glyph_x(glyph, dx: int) -> None:
    if dx == 0 or not hasattr(glyph, "coordinates") or glyph.numberOfContours <= 0:
        return
    glyph.coordinates.translate((dx, 0))


def build_text_variant(
    base_ttf: Path,
    weight: str = "Regular",
    out_ttf: Path | None = None,
    padding: int = 52,
    punct_padding: int = 44,
    space_width: int = 280,
    min_width: int = 170,
    make_woff2: bool = False,
) -> Path:
    if not base_ttf.exists():
        raise FileNotFoundError(f"Base font not found: {base_ttf} (run scripts/build.py first)")

    dst = out_ttf or (OUT_DIR / f"FilideFontText-{weight}.ttf")
    ft = TTFont(str(base_ttf))

    # 1. Strip OpenType ligatures & chaining features completely
    for tbl in ("GSUB", "GPOS", "GDEF"):
        if tbl in ft:
            del ft[tbl]

    cmap = ft.getBestCmap() or {}
    rev_cmap: dict[str, int] = {}
    for cp, gname in cmap.items():
        rev_cmap.setdefault(gname, cp)

    glyf = ft["glyf"]
    hmtx = ft["hmtx"]

    # 2. Recompute proportional advance widths from actual glyph ink bounds
    prop_widths: list[int] = []
    adjusted = 0
    for gname in ft.getGlyphOrder():
        if gname == ".notdef":
            continue
        cp = rev_cmap.get(gname)
        old_adv, _ = hmtx[gname]

        # Leave unmapped helper glyphs untouched
        if cp is None:
            continue

        # Whitespace: natural word spacing
        if cp in (0x0020, 0x00A0):
            hmtx[gname] = (space_width, 0)
            adjusted += 1
            continue

        # Keep exact cell widths for fullwidth CJK and TUI block/box/braille glyphs
        if is_fullwidth(cp) or _in_fixed_range(cp):
            continue

        g = glyf[gname]
        if not hasattr(g, "numberOfContours") or g.numberOfContours <= 0:
            continue

        g.recalcBounds(glyf)
        if g.xMax <= g.xMin:
            continue

        ch = chr(cp)
        pad = punct_padding if ch in NARROW_PUNCT else padding
        ink_w = g.xMax - g.xMin
        new_adv = max(min_width, int(round(ink_w + pad * 2)))
        target_lsb = int(round((new_adv - ink_w) / 2.0))
        dx = target_lsb - g.xMin

        _shift_glyph_x(g, dx)
        g.recalcBounds(glyf)
        hmtx[gname] = (new_adv, g.xMin)
        prop_widths.append(new_adv)
        adjusted += 1

    # Update average char width for accurate OS/2 metrics
    if "OS/2" in ft and prop_widths:
        ft["OS/2"].xAvgCharWidth = int(round(sum(prop_widths) / len(prop_widths)))

    # 3. Rename & mark as proportional sans-serif
    _rename_text_font(ft, weight)

    dst.parent.mkdir(parents=True, exist_ok=True)
    ft.save(str(dst))
    kb = dst.stat().st_size / 1024
    avg_w = ft["OS/2"].xAvgCharWidth if "OS/2" in ft else 0
    print(cli_log.saved(f"text:{weight}", _rel(dst), f"{kb:.1f} KB, {adjusted} proportional glyphs, avg={avg_w}, GSUB stripped"))

    if make_woff2:
        w2 = dst.with_suffix(".woff2")
        wf = TTFont(str(dst))
        wf.flavor = "woff2"
        wf.save(str(w2))
        print(cli_log.saved(f"text:{weight}", _rel(w2), f"{w2.stat().st_size / 1024:.1f} KB"))

    return dst


def main() -> None:
    ap = argparse.ArgumentParser(
        description="Build opt-in proportional Filide Font Text (no ligatures, natural glyph widths)"
    )
    ap.add_argument("--base", type=Path, default=None, help="Explicit base TTF (single weight only)")
    ap.add_argument("--weights", default="Regular", help="Comma-separated weights or 'all' (default: Regular)")
    ap.add_argument("--padding", type=int, default=52, help="Per-side optical padding in font units (default: 52)")
    ap.add_argument("--punct-padding", type=int, default=44, help="Per-side padding for narrow punctuation (default: 44)")
    ap.add_argument("--space-width", type=int, default=280, help="Space advance width in font units (default: 280)")
    ap.add_argument("--woff2", action="store_true", help="Also emit companion .woff2 files")
    ap.add_argument("--out", type=Path, default=None, help="Explicit output TTF path (single weight only)")
    args = ap.parse_args()

    if args.weights.strip().lower() == "all":
        weights = ALL_10_WEIGHTS
    else:
        weights = [w.strip() for w in args.weights.split(",") if w.strip()]

    for w in weights:
        if args.base is not None and len(weights) == 1:
            base = args.base
        else:
            cand = WEIGHTS_DIR / f"FilideFont-{w}.ttf"
            base = cand if cand.exists() else DEFAULT_BASE
        build_text_variant(
            base_ttf=base,
            weight=w,
            out_ttf=args.out if len(weights) == 1 else None,
            padding=args.padding,
            punct_padding=args.punct_padding,
            space_width=args.space_width,
            make_woff2=args.woff2,
        )


if __name__ == "__main__":
    main()
