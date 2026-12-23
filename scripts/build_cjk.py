#!/usr/bin/env python3
"""Standalone builder for Filide Font SC / TC / JP / KR (2:1 monospace CJK editions).

Edition sources (all visually matched around weight 350 on Filide's 1200/600 grid):
  - SC (Simplified Chinese):  WenYuan Rounded SC       (wght=350, GB2312 / full)
  - TC (Traditional Chinese): Chiron GoRound TC        (350N,     Big5 / full)
  - JP (Japanese):            Resource Han Rounded JP  (Normal,   Kana + Shift_JIS / full)
  - KR (Korean):              Resource Han Rounded KR  (Normal,   Hangul + Jamo + KS X 1001 / full)

Keeps the lightweight Latin/symbol build (`scripts/build.py`) completely untouched.
Preserves all existing Filide Font glyphs (including the 116 fullwidth ASCII & CJK
punctuation marks), metrics (halfwidth=600, fullwidth/CJK=1200, UPM=1000), and all
OpenType GSUB features (`calt`, `liga`, `zero`, `ss01`-`ss04`, `cv01`-`cv10`, `cv30`-`cv49`).
"""
import argparse
from pathlib import Path

from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.transformPen import TransformPen
from fontTools.subset import Options, Subsetter
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

from rhr_trim import trim_font_hv_stubs

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_BASE_TTF = ROOT / "dist" / "FilideFont-Regular.ttf"

# Default visual tuning matched to Filide Font's cap center (350.0) & stroke weight
CJK_ADVANCE = 1200
CJK_SRC_EM = 1000
DEFAULT_SCALE = 0.98
DEFAULT_DY = -45

VARIANTS = {
    "sc": {
        "family": "Filide Font SC",
        "ps_name": "FilideFontSC-Regular",
        "source": Path("/tmp/WenYuanRoundedSCVF.ttf"),
        "source_label": "WenYuan Rounded SC",
        "default_charset": "gb2312",
        "wght": 350,
        "codepage_bit": 18,  # Simplified Chinese (GBK)
        "out": ROOT / "dist" / "sc" / "FilideFontSC-Regular.ttf",
    },
    "tc": {
        "family": "Filide Font TC",
        "ps_name": "FilideFontTC-Regular",
        "source": Path("/tmp/ChironGoRoundTC-350N.ttf"),
        "source_label": "Chiron GoRound TC",
        "default_charset": "big5",
        "wght": 350,
        "codepage_bit": 20,  # Traditional Chinese (Big5)
        "out": ROOT / "dist" / "tc" / "FilideFontTC-Regular.ttf",
    },
    "jp": {
        "family": "Filide Font JP",
        "ps_name": "FilideFontJP-Regular",
        "source": Path("/tmp/rhr_jp/ResourceHanRoundedJP-Normal.ttf"),
        "source_label": "Resource Han Rounded JP",
        "default_charset": "jis",
        "wght": 350,
        "codepage_bit": 17,  # JIS/Japan
        "trim_hv_stubs": True,
        "out": ROOT / "dist" / "jp" / "FilideFontJP-Regular.ttf",
    },
    "kr": {
        "family": "Filide Font KR",
        "ps_name": "FilideFontKR-Regular",
        "source": Path("/tmp/rhr_kr/ResourceHanRoundedKR-Normal.ttf"),
        "source_label": "Resource Han Rounded KR",
        "default_charset": "korean",
        "wght": 350,
        "codepage_bit": 19,  # Korean Wansung
        "trim_hv_stubs": True,
        "out": ROOT / "dist" / "kr" / "FilideFontKR-Regular.ttf",
    },
    "cjk-sc": {
        "family": "Filide Font CJK SC",
        "ps_name": "FilideFontCJKSC-Regular",
        "source": Path("/tmp/WenYuanRoundedSCVF.ttf"),
        "source_label": "WenYuan Rounded SC",
        "default_charset": "full",
        "wght": 350,
        "codepage_bit": 18,
        "out": ROOT / "dist" / "cjk-sc" / "FilideFontCJKSC-Regular.ttf",
    },
    "cjk-tc": {
        "family": "Filide Font CJK TC",
        "ps_name": "FilideFontCJKTC-Regular",
        "source": Path("/tmp/ChironGoRoundTC-350N.ttf"),
        "source_label": "Chiron GoRound TC",
        "default_charset": "full",
        "wght": 350,
        "codepage_bit": 20,
        "out": ROOT / "dist" / "cjk-tc" / "FilideFontCJKTC-Regular.ttf",
    },
    "cjk-jp": {
        "family": "Filide Font CJK JP",
        "ps_name": "FilideFontCJKJP-Regular",
        "source": Path("/tmp/rhr_jp/ResourceHanRoundedJP-Normal.ttf"),
        "source_label": "Resource Han Rounded JP",
        "default_charset": "full",
        "wght": 350,
        "codepage_bit": 17,
        "trim_hv_stubs": True,
        "out": ROOT / "dist" / "cjk-jp" / "FilideFontCJKJP-Regular.ttf",
    },
    "cjk-kr": {
        "family": "Filide Font CJK KR",
        "ps_name": "FilideFontCJKKR-Regular",
        "source": Path("/tmp/rhr_kr/ResourceHanRoundedKR-Normal.ttf"),
        "source_label": "Resource Han Rounded KR",
        "default_charset": "full",
        "wght": 350,
        "codepage_bit": 19,
        "trim_hv_stubs": True,
        "out": ROOT / "dist" / "cjk-kr" / "FilideFontCJKKR-Regular.ttf",
    },
}


def collect_gb2312_hanzi() -> list[int]:
    """Return all GB2312 Level-1 & Level-2 Simplified Chinese Hanzi codepoints."""
    cps = set()
    for b1 in range(0xB0, 0xF8):  # Level 1 (B0-D7) + Level 2 (D8-F7)
        for b2 in range(0xA1, 0xFF):
            try:
                ch = bytes([b1, b2]).decode("gb2312")
            except UnicodeDecodeError:
                continue
            if len(ch) == 1:
                cp = ord(ch)
                if 0x4E00 <= cp <= 0x9FFF:
                    cps.add(cp)
    return sorted(cps)


def collect_big5_hanzi() -> list[int]:
    """Return all Big5 Level-1 & Level-2 Traditional Chinese Hanzi codepoints."""
    cps = set()
    for b1 in range(0xA4, 0xFA):
        for b2 in list(range(0x40, 0x7F)) + list(range(0xA1, 0xFF)):
            try:
                ch = bytes([b1, b2]).decode("big5")
            except UnicodeDecodeError:
                continue
            if len(ch) == 1:
                cp = ord(ch)
                if 0x4E00 <= cp <= 0x9FFF:
                    cps.add(cp)
    return sorted(cps)


def collect_jis_chars() -> list[int]:
    """Return Hiragana, Katakana, and Shift_JIS Level-1 & Level-2 Kanji."""
    cps = set()
    cps.update(range(0x3041, 0x3097))  # Hiragana
    cps.update(range(0x30A1, 0x30FB))  # Katakana
    cps.update(range(0x30FC, 0x30FF))  # Katakana prolongation / iteration marks
    for b1 in range(0x81, 0xFC):
        if 0xA0 <= b1 <= 0xDF:
            continue
        for b2 in range(0x40, 0xFD):
            if b2 == 0x7F:
                continue
            try:
                ch = bytes([b1, b2]).decode("shift_jis")
            except UnicodeDecodeError:
                continue
            if len(ch) == 1 and 0x4E00 <= ord(ch) <= 0x9FFF:
                cps.add(ord(ch))
    return sorted(cps)


def collect_korean_chars() -> list[int]:
    """Return all Hangul syllables (11,172), Compat Jamo, and KS X 1001 Hanja."""
    cps = set()
    cps.update(range(0xAC00, 0xD7A4))  # All Hangul syllables
    cps.update(range(0x3131, 0x318F))  # Hangul Compatibility Jamo
    for b1 in range(0xB0, 0xFF):
        for b2 in range(0xA1, 0xFF):
            try:
                ch = bytes([b1, b2]).decode("euc_kr")
            except UnicodeDecodeError:
                continue
            if len(ch) == 1 and 0x4E00 <= ord(ch) <= 0x9FFF:
                cps.add(ord(ch))
    return sorted(cps)


def collect_target_codepoints(charset: str) -> list[int]:
    if charset == "gb2312":
        return collect_gb2312_hanzi()
    if charset == "big5":
        return collect_big5_hanzi()
    if charset == "jis":
        return collect_jis_chars()
    if charset == "korean":
        return collect_korean_chars()
    if charset == "full":
        cps = set(range(0x4E00, 0x9FFF + 1))
        cps.update(range(0x3041, 0x3097))
        cps.update(range(0x30A1, 0x30FF))
        cps.update(range(0x3131, 0x318F))
        cps.update(range(0xAC00, 0xD7A4))
        return sorted(cps)
    raise ValueError(f"Unsupported charset: {charset}")


def rename_font(tt: TTFont, family: str, subfamily: str, ps_name: str) -> None:
    """Update name table records so Filide Font SC/TC/JP/KR install cleanly beside Filide Font."""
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
    cjk_font_path: Path | None = None,
    out_ttf_path: Path | None = None,
    cjk_wght: float | None = None,
    scale: float = DEFAULT_SCALE,
    dy: float = DEFAULT_DY,
    charset: str | None = None,
    make_woff2: bool = True,
    trim_stubs: bool = True,
) -> None:
    cfg = VARIANTS[variant]
    src_path = cjk_font_path or cfg["source"]
    dst_path = out_ttf_path or cfg["out"]
    target_charset = charset or cfg["default_charset"]
    wght = cjk_wght if cjk_wght is not None else cfg["wght"]

    if not base_ttf_path.exists():
        raise FileNotFoundError(f"Base font not found: {base_ttf_path} (run scripts/build.py first)")
    if not src_path.exists():
        raise FileNotFoundError(f"CJK source font not found: {src_path}")

    print(f"[build_{variant}] Loading base: {base_ttf_path}")
    base = TTFont(str(base_ttf_path))
    base_cmap = base.getBestCmap()

    target_cps = collect_target_codepoints(target_charset)
    print(f"[build_{variant}] Loading & subsetting {cfg['source_label']} ({target_charset}, max {len(target_cps)} cps)...")
    cjk = TTFont(str(src_path))
    cjk_cmap_full = cjk.getBestCmap()
    missing_cps = [cp for cp in target_cps if cp not in base_cmap and cp in cjk_cmap_full]
    print(f"[build_{variant}] Adding {len(missing_cps)} glyphs (keeping all {len(base_cmap)} Filide glyphs)")

    opt = Options()
    opt.layout_features = []
    opt.drop_tables += ["GSUB", "GPOS", "GDEF", "BASE", "VORG", "vhea", "vmtx"]
    sub = Subsetter(options=opt)
    sub.populate(unicodes=missing_cps)
    sub.subset(cjk)

    if "fvar" in cjk:
        axes = {a.axisTag: a for a in cjk["fvar"].axes}
        inst_loc = {}
        if "wght" in axes:
            inst_loc["wght"] = wght
        if "ital" in axes:
            inst_loc["ital"] = 0
        print(f"[build_{variant}] Instantiating VF at {inst_loc}...")
        cjk = instantiateVariableFont(cjk, inst_loc, inplace=True)
    else:
        print(f"[build_{variant}] Using static source font directly ({src_path.name})")

    if trim_stubs and cfg.get("trim_hv_stubs"):
        trimmed = trim_font_hv_stubs(cjk)
        print(f"[build_{variant}] Trimmed bottom H/V U-stubs on {trimmed} glyphs")

    cjk_cmap = cjk.getBestCmap()
    cjk_gs = cjk.getGlyphSet()

    glyf = base["glyf"]
    hmtx = base["hmtx"]
    glyph_order = list(base.getGlyphOrder())
    existing_names = set(glyph_order)

    x_off = (CJK_ADVANCE - CJK_SRC_EM * scale) / 2.0
    transform = (scale, 0.0, 0.0, scale, x_off, dy)

    added_map: dict[int, str] = {}
    for cp in missing_cps:
        src_name = cjk_cmap.get(cp)
        if not src_name or src_name not in cjk_gs:
            continue
        dst_name = f"uni{cp:04X}"
        if dst_name in existing_names:
            continue
        pen = TTGlyphPen(None)
        tpen = TransformPen(pen, transform)
        cjk_gs[src_name].draw(tpen)
        g = pen.glyph()
        glyf[dst_name] = g
        g.recalcBounds(glyf)
        lsb = g.xMin if hasattr(g, "xMin") and g.numberOfContours != 0 else 0
        hmtx[dst_name] = (CJK_ADVANCE, lsb)
        glyph_order.append(dst_name)
        existing_names.add(dst_name)
        added_map[cp] = dst_name

    base.setGlyphOrder(glyph_order)
    base["maxp"].numGlyphs = len(glyph_order)

    for st in base["cmap"].tables:
        if st.isUnicode() and st.format in (4, 12):
            for cp, gname in added_map.items():
                if st.format == 4 and cp > 0xFFFF:
                    continue
                st.cmap[cp] = gname

    rename_font(base, cfg["family"], "Regular", cfg["ps_name"])
    if "OS/2" in base:
        base["OS/2"].ulCodePageRange1 |= (1 << cfg["codepage_bit"])

    dst_path.parent.mkdir(parents=True, exist_ok=True)
    base.save(str(dst_path))
    ttf_mb = dst_path.stat().st_size / (1024 * 1024)
    print(f"[build_{variant}] Saved {dst_path} ({ttf_mb:.2f} MB, {len(glyph_order)} glyphs, {len(added_map)} added)")

    if make_woff2:
        out_woff2 = dst_path.with_suffix(".woff2")
        wf = TTFont(str(dst_path))
        wf.flavor = "woff2"
        wf.save(str(out_woff2))
        wf_mb = out_woff2.stat().st_size / (1024 * 1024)
        print(f"[build_{variant}] Saved {out_woff2} ({wf_mb:.2f} MB)")


def main() -> None:
    ap = argparse.ArgumentParser(
        description="Build Filide Font SC (WenYuan), TC (Chiron), JP/KR (Resource Han Rounded)"
    )
    ap.add_argument(
        "--variant",
        choices=["sc", "tc", "jp", "kr", "cjk-sc", "cjk-tc", "cjk-jp", "cjk-kr", "all", "all-full"],
        default="sc",
    )
    ap.add_argument("--base", type=Path, default=DEFAULT_BASE_TTF)
    ap.add_argument("--cjk-font", type=Path, default=None)
    ap.add_argument("--out", type=Path, default=None)
    ap.add_argument("--wght", type=float, default=None)
    ap.add_argument("--scale", type=float, default=DEFAULT_SCALE)
    ap.add_argument("--dy", type=float, default=DEFAULT_DY)
    ap.add_argument("--charset", choices=["gb2312", "big5", "jis", "korean", "full"], default=None)
    ap.add_argument("--no-woff2", action="store_true")
    ap.add_argument("--no-trim-stubs", action="store_true", help="Skip H/V bottom stub trimming for JP/KR")
    args = ap.parse_args()

    if args.variant == "all":
        targets = ["sc", "tc", "jp", "kr"]
    elif args.variant == "all-full":
        targets = ["cjk-sc", "cjk-tc", "cjk-jp", "cjk-kr"]
    else:
        targets = [args.variant]
    for v in targets:
        build_variant(
            variant=v,
            base_ttf_path=args.base,
            cjk_font_path=args.cjk_font if len(targets) == 1 else None,
            out_ttf_path=args.out if len(targets) == 1 else None,
            cjk_wght=args.wght,
            scale=args.scale,
            dy=args.dy,
            charset=args.charset if len(targets) == 1 else None,
            make_woff2=not args.no_woff2,
            trim_stubs=not args.no_trim_stubs,
        )


if __name__ == "__main__":
    main()
