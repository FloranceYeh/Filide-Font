#!/usr/bin/env python3
"""Standalone builder for Filide Font SC / TC / JP / KR (2:1 monospace CJK editions).

Edition sources (all visually matched to Filide's 1200/600 grid):
  - SC (Simplified Chinese):  WenYuan Rounded SC       (VF wght 280/350/650 -> Light/Regular/Bold)
  - TC (Traditional Chinese): Chiron GoRound TC        (VF wght 280/350/650 -> Light/Regular/Bold;
                                                        falls back to static 350N for Regular)
  - JP (Japanese):            Resource Han Rounded JP  (static Light / Normal / Bold)
  - KR (Korean):              Resource Han Rounded KR  (static Light / Normal / Bold)

Supports:
  - Default single Regular build (backwards-compatible with sync_specimen.py)
  - Multi-weight static builds (--weights Light,Regular,Bold)
  - Variable font builds (--vf) for SC / TC / CJK-SC / CJK-TC (merges glyf + gvar)
  - One-time subset cache for VF sources (avoids re-subsetting per weight)

Preserves all existing Filide Font glyphs, metrics (halfwidth=600, fullwidth/CJK=1200,
UPM=1000), and all OpenType GSUB features.
"""
import argparse
import copy
from pathlib import Path

from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.transformPen import TransformPen
from fontTools.subset import Options, Subsetter
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_v_a_r import TupleVariation
from fontTools.varLib.instancer import instantiateVariableFont

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from rhr_trim import trim_font_hv_stubs

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / 'src'))
from filide_font import cli_log
DEFAULT_BASE_TTF = ROOT / "dist" / "FilideFont-Regular.ttf"
DEFAULT_BASE_VF = ROOT / "dist" / "FilideFont-VF.ttf"
WEIGHTS_DIR = ROOT / "dist" / "weights" / "ttf"
SOURCES_DIR = ROOT / "sources"
CACHE_DIR = SOURCES_DIR / ".cache"

# Default visual tuning matched to Filide Font's cap center (350.0) & stroke weight
CJK_ADVANCE = 1200
CJK_SRC_EM = 1000
DEFAULT_SCALE = 0.98
DEFAULT_DY = -45

# Linearly maps onto Filide Font VF wght axis (300=Light, 400=Regular, 700=Bold)
VF_WGHT_MAP = {
    "Light": 280,
    "Regular": 350,
    "Medium": 450,
    "SemiBold": 550,
    "Bold": 650,
}
BASE_WEIGHT_OF = {
    "LightItalic": "Light",
    "Italic": "Regular",
    "MediumItalic": "Medium",
    "SemiBoldItalic": "SemiBold",
    "BoldItalic": "Bold",
}
SUBFAMILY_OF = {
    "LightItalic": "Light Italic",
    "MediumItalic": "Medium Italic",
    "SemiBoldItalic": "SemiBold Italic",
    "BoldItalic": "Bold Italic",
}
ALL_10_WEIGHTS = [
    "Light", "Regular", "Medium", "SemiBold", "Bold",
    "LightItalic", "Italic", "MediumItalic", "SemiBoldItalic", "BoldItalic",
]
VF_WGHT_RANGE = (280, 350, 650)

# Resource Han Rounded v0.990 static weight mapping
RHR_WEIGHT_FILES = {
    "Light": "Light",
    "Regular": "Normal",
    "Medium": "Regular",
    "SemiBold": "Medium",
    "Bold": "Bold",
}

VARIANTS = {
    "sc": {
        "family": "Filide Font SC",
        "ps_prefix": "FilideFontSC",
        "source": SOURCES_DIR / "WenYuanRoundedSCVF.ttf",
        "source_label": "WenYuan Rounded SC",
        "default_charset": "gb2312",
        "wght": 350,
        "supports_vf": True,
        "codepage_bit": 18,  # Simplified Chinese (GBK)
        "out_dir": ROOT / "dist" / "sc",
    },
    "tc": {
        "family": "Filide Font TC",
        "ps_prefix": "FilideFontTC",
        "source": SOURCES_DIR / "ChironGoRoundTCVF.ttf",
        "fallback_source": SOURCES_DIR / "ChironGoRoundTC-350N.ttf",
        "source_label": "Chiron GoRound TC",
        "default_charset": "big5",
        "wght": 350,
        "supports_vf": True,
        "codepage_bit": 20,  # Traditional Chinese (Big5)
        "out_dir": ROOT / "dist" / "tc",
    },
    "jp": {
        "family": "Filide Font JP",
        "ps_prefix": "FilideFontJP",
        "source_dir": SOURCES_DIR / "rhr_jp",
        "source_prefix": "ResourceHanRoundedJP",
        "source": SOURCES_DIR / "rhr_jp" / "ResourceHanRoundedJP-Normal.ttf",
        "source_label": "Resource Han Rounded JP",
        "default_charset": "jis",
        "wght": 350,
        "supports_vf": False,
        "codepage_bit": 17,  # JIS/Japan
        "trim_hv_stubs": True,
        "out_dir": ROOT / "dist" / "jp",
    },
    "kr": {
        "family": "Filide Font KR",
        "ps_prefix": "FilideFontKR",
        "source_dir": SOURCES_DIR / "rhr_kr",
        "source_prefix": "ResourceHanRoundedKR",
        "source": SOURCES_DIR / "rhr_kr" / "ResourceHanRoundedKR-Normal.ttf",
        "source_label": "Resource Han Rounded KR",
        "default_charset": "korean",
        "wght": 350,
        "supports_vf": False,
        "codepage_bit": 19,  # Korean Wansung
        "trim_hv_stubs": True,
        "out_dir": ROOT / "dist" / "kr",
    },
    "cjk-sc": {
        "family": "Filide Font CJK SC",
        "ps_prefix": "FilideFontCJKSC",
        "source": SOURCES_DIR / "WenYuanRoundedSCVF.ttf",
        "source_label": "WenYuan Rounded SC",
        "default_charset": "full",
        "wght": 350,
        "supports_vf": True,
        "codepage_bit": 18,
        "out_dir": ROOT / "dist" / "cjk-sc",
    },
    "cjk-tc": {
        "family": "Filide Font CJK TC",
        "ps_prefix": "FilideFontCJKTC",
        "source": SOURCES_DIR / "ChironGoRoundTCVF.ttf",
        "fallback_source": SOURCES_DIR / "ChironGoRoundTC-350N.ttf",
        "source_label": "Chiron GoRound TC",
        "default_charset": "full",
        "wght": 350,
        "supports_vf": True,
        "codepage_bit": 20,
        "out_dir": ROOT / "dist" / "cjk-tc",
    },
    "cjk-jp": {
        "family": "Filide Font CJK JP",
        "ps_prefix": "FilideFontCJKJP",
        "source_dir": SOURCES_DIR / "rhr_jp",
        "source_prefix": "ResourceHanRoundedJP",
        "source": SOURCES_DIR / "rhr_jp" / "ResourceHanRoundedJP-Normal.ttf",
        "source_label": "Resource Han Rounded JP",
        "default_charset": "full",
        "wght": 350,
        "supports_vf": False,
        "codepage_bit": 17,
        "trim_hv_stubs": True,
        "out_dir": ROOT / "dist" / "cjk-jp",
    },
    "cjk-kr": {
        "family": "Filide Font CJK KR",
        "ps_prefix": "FilideFontCJKKR",
        "source_dir": SOURCES_DIR / "rhr_kr",
        "source_prefix": "ResourceHanRoundedKR",
        "source": SOURCES_DIR / "rhr_kr" / "ResourceHanRoundedKR-Normal.ttf",
        "source_label": "Resource Han Rounded KR",
        "default_charset": "full",
        "wght": 350,
        "supports_vf": False,
        "codepage_bit": 19,
        "trim_hv_stubs": True,
        "out_dir": ROOT / "dist" / "cjk-kr",
    },
}


def collect_gb2312_hanzi() -> list[int]:
    """Return all GB2312 Level-1 & Level-2 Simplified Chinese Hanzi codepoints."""
    cps = set()
    for b1 in range(0xB0, 0xF8):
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
    cps.update(range(0x3041, 0x3097))
    cps.update(range(0x30A1, 0x30FB))
    cps.update(range(0x30FC, 0x30FF))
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
    cps.update(range(0xAC00, 0xD7A4))
    cps.update(range(0x3131, 0x318F))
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


def resolve_base_ttf(weight: str, explicit_base: Path | None = None) -> Path:
    if explicit_base is not None:
        return explicit_base
    if weight == "Regular" and DEFAULT_BASE_TTF.exists():
        return DEFAULT_BASE_TTF
    cand = WEIGHTS_DIR / f"FilideFont-{weight}.ttf"
    if cand.exists():
        return cand
    return DEFAULT_BASE_TTF


def resolve_cjk_source(cfg: dict, weight: str, explicit_src: Path | None = None) -> Path:
    if explicit_src is not None:
        return explicit_src
    if "source_dir" in cfg and "source_prefix" in cfg:
        rhr_name = RHR_WEIGHT_FILES.get(BASE_WEIGHT_OF.get(weight, weight), "Normal")
        cand = cfg["source_dir"] / f"{cfg['source_prefix']}-{rhr_name}.ttf"
        if cand.exists():
            return cand
    src = cfg["source"]
    if src.exists():
        return src
    fallback = cfg.get("fallback_source")
    if fallback is not None and fallback.exists():
        return fallback
    return src


def get_subsetted_vf_cache(
    variant: str,
    src_path: Path,
    base_cmap: dict[int, str],
    target_cps: list[int],
    charset: str,
) -> tuple[Path, list[int]]:
    """Subset a CJK VF once and pin ital=0, remapping wght linearly to (280, 350, 650)."""
    cjk_probe = TTFont(str(src_path))
    cjk_cmap_full = cjk_probe.getBestCmap()
    missing_cps = [cp for cp in target_cps if cp not in base_cmap and cp in cjk_cmap_full]

    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cache_path = CACHE_DIR / f"{variant}_{charset}_vf.ttf"
    if cache_path.exists():
        print(f"{cli_log.tag(f'build_{variant}')} {cli_log.dim('Reusing cached CJK VF base:')} {cli_log.path(_rel(cache_path))}")
        return cache_path, missing_cps

    print(f"[build_{variant}] Subsetting {src_path.name} ({charset}, {len(missing_cps)} glyphs) -> cache...")
    opt = Options()
    opt.layout_features = []
    opt.drop_tables += ["GSUB", "GPOS", "GDEF", "BASE", "VORG", "vhea", "vmtx", "VVAR", "gasp"]
    sub = Subsetter(options=opt)
    sub.populate(unicodes=missing_cps)
    sub.subset(cjk_probe)

    axes = {a.axisTag: a for a in cjk_probe["fvar"].axes}
    inst_loc: dict = {}
    if "ital" in axes:
        inst_loc["ital"] = 0
    if "wght" in axes:
        w_min = max(axes["wght"].minValue, VF_WGHT_RANGE[0])
        w_def = min(max(axes["wght"].defaultValue, w_min), axes["wght"].maxValue)
        w_def = VF_WGHT_RANGE[1]
        w_max = min(axes["wght"].maxValue, VF_WGHT_RANGE[2])
        inst_loc["wght"] = (w_min, w_def, w_max)
    print(f"[build_{variant}] Partially instancing VF at {inst_loc}...")
    vf_sub = instantiateVariableFont(cjk_probe, inst_loc, inplace=True)
    vf_sub.save(str(cache_path))
    print(cli_log.saved(f"build_{variant}", _rel(cache_path), f"cache, {cache_path.stat().st_size / (1024 * 1024):.2f} MB"))
    return cache_path, missing_cps


def _rel(path: Path) -> str:
    return path.relative_to(ROOT).as_posix() if path.is_relative_to(ROOT) else path.as_posix()


def _write_woff2(ttf_path: Path, label: str) -> None:
    out_woff2 = ttf_path.with_suffix(".woff2")
    wf = TTFont(str(ttf_path))
    wf.flavor = "woff2"
    wf.save(str(out_woff2))
    wf_mb = out_woff2.stat().st_size / (1024 * 1024)
    print(cli_log.saved(label, _rel(out_woff2), f"{wf_mb:.2f} MB"))


def build_variant(
    variant: str,
    weight: str = "Regular",
    base_ttf_path: Path | None = None,
    cjk_font_path: Path | None = None,
    out_ttf_path: Path | None = None,
    cjk_wght: float | None = None,
    scale: float = DEFAULT_SCALE,
    dy: float = DEFAULT_DY,
    charset: str | None = None,
    make_woff2: bool = True,
    trim_stubs: bool = True,
    cached_vf_path: Path | None = None,
) -> Path:
    cfg = VARIANTS[variant]
    resolved_base = resolve_base_ttf(weight, base_ttf_path)
    src_path = cached_vf_path or resolve_cjk_source(cfg, weight, cjk_font_path)
    dst_path = out_ttf_path or (cfg["out_dir"] / f"{cfg['ps_prefix']}-{weight}.ttf")
    target_charset = charset or cfg["default_charset"]
    wght = cjk_wght if cjk_wght is not None else VF_WGHT_MAP.get(BASE_WEIGHT_OF.get(weight, weight), cfg["wght"])

    if not resolved_base.exists():
        raise FileNotFoundError(f"Base font not found: {resolved_base} (run scripts/build.py first)")
    if not src_path.exists():
        raise FileNotFoundError(f"CJK source font not found: {src_path}")

    print(f"[build_{variant}:{weight}] Base={resolved_base.name}, Source={src_path.name}")
    base = TTFont(str(resolved_base))
    base_cmap = base.getBestCmap()

    target_cps = collect_target_codepoints(target_charset)
    cjk = TTFont(str(src_path))
    cjk_cmap_full = cjk.getBestCmap()
    missing_cps = [cp for cp in target_cps if cp not in base_cmap and cp in cjk_cmap_full]
    print(f"[build_{variant}:{weight}] Adding {len(missing_cps)} glyphs (keeping all {len(base_cmap)} Filide glyphs)")

    if cached_vf_path is None:
        opt = Options()
        opt.layout_features = []
        opt.drop_tables += ["GSUB", "GPOS", "GDEF", "BASE", "VORG", "vhea", "vmtx"]
        sub = Subsetter(options=opt)
        sub.populate(unicodes=missing_cps)
        sub.subset(cjk)

    if "fvar" in cjk:
        axes = {a.axisTag: a for a in cjk["fvar"].axes}
        inst_loc: dict = {}
        if "wght" in axes:
            inst_loc["wght"] = wght
        if "ital" in axes:
            inst_loc["ital"] = 0
        print(f"[build_{variant}:{weight}] Instantiating VF at {inst_loc}...")
        cjk = instantiateVariableFont(cjk, inst_loc, inplace=True)
    else:
        print(f"[build_{variant}:{weight}] Using static source font directly ({src_path.name})")

    if trim_stubs and cfg.get("trim_hv_stubs"):
        trimmed = trim_font_hv_stubs(cjk)
        print(f"[build_{variant}:{weight}] Trimmed bottom H/V U-stubs on {trimmed} glyphs")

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

    rename_font(base, cfg["family"], SUBFAMILY_OF.get(weight, weight), f"{cfg['ps_prefix']}-{weight}")
    if "OS/2" in base:
        base["OS/2"].ulCodePageRange1 |= (1 << cfg["codepage_bit"])

    dst_path.parent.mkdir(parents=True, exist_ok=True)
    base.save(str(dst_path))
    ttf_mb = dst_path.stat().st_size / (1024 * 1024)
    print(cli_log.saved(f"build_{variant}:{weight}", _rel(dst_path), f"{ttf_mb:.2f} MB, {len(glyph_order)} glyphs, {len(added_map)} added"))

    if make_woff2:
        _write_woff2(dst_path, f"build_{variant}:{weight}")
    return dst_path


def build_variant_vf(
    variant: str,
    base_vf_path: Path = DEFAULT_BASE_VF,
    cjk_vf_path: Path | None = None,
    out_ttf_path: Path | None = None,
    scale: float = DEFAULT_SCALE,
    dy: float = DEFAULT_DY,
    charset: str | None = None,
    make_woff2: bool = True,
) -> Path:
    """Merge a subsetted CJK VF (glyf + gvar) directly into FilideFont-VF.ttf."""
    cfg = VARIANTS[variant]
    if not cfg.get("supports_vf"):
        raise ValueError(f"Variant '{variant}' has no native upstream variable font.")
    src_path = cjk_vf_path or cfg["source"]
    dst_path = out_ttf_path or (cfg["out_dir"] / f"{cfg['ps_prefix']}-VF.ttf")
    target_charset = charset or cfg["default_charset"]

    if not base_vf_path.exists():
        raise FileNotFoundError(f"Base VF not found: {base_vf_path} (run scripts/build.py first)")
    if not src_path.exists():
        raise FileNotFoundError(f"CJK VF source not found: {src_path}")

    vf_base = TTFont(str(base_vf_path))
    base_cmap = vf_base.getBestCmap()
    target_cps = collect_target_codepoints(target_charset)

    cache_path, missing_cps = get_subsetted_vf_cache(variant, src_path, base_cmap, target_cps, target_charset)
    src_vf = TTFont(str(cache_path))
    src_cmap = src_vf.getBestCmap()
    src_glyf = src_vf["glyf"]
    src_gvar = src_vf["gvar"]

    vf_glyf = vf_base["glyf"]
    vf_hmtx = vf_base["hmtx"]
    vf_gvar = vf_base["gvar"]
    _ = vf_gvar.variations
    vf_order = list(vf_base.getGlyphOrder())
    vf_existing = set(vf_order)

    x_off = (CJK_ADVANCE - CJK_SRC_EM * scale) / 2.0
    added_vf: dict[int, str] = {}
    comp_skipped = 0

    for cp in missing_cps:
        sn = src_cmap.get(cp)
        if not sn or sn not in src_glyf:
            continue
        dn = f"uni{cp:04X}"
        if dn in vf_existing:
            continue
        sg = src_glyf[sn]
        dg = copy.deepcopy(sg)
        if dg.isComposite():
            comp_skipped += 1
            continue
        if dg.numberOfContours > 0:
            coords, _ends, _flags = dg.getCoordinates(src_glyf)
            new_coords = [(int(round(x * scale + x_off)), int(round(y * scale + dy))) for x, y in coords]
            dg.coordinates = type(coords)(new_coords)
        vf_glyf[dn] = dg
        dg.recalcBounds(vf_glyf)
        lsb = dg.xMin if hasattr(dg, "xMin") and dg.numberOfContours != 0 else 0
        vf_hmtx[dn] = (CJK_ADVANCE, lsb)

        if sn in src_gvar.variations:
            new_vars = []
            for tv in src_gvar.variations[sn]:
                new_axes = dict(tv.axes)
                new_coords = []
                for pt in tv.coordinates:
                    if pt is None:
                        new_coords.append(None)
                    else:
                        new_coords.append((int(round(pt[0] * scale)), int(round(pt[1] * scale))))
                # Lock phantom points so CJK advance stays strictly 1200 across all weights
                if len(new_coords) >= 4:
                    for pi in range(-4, 0):
                        if new_coords[pi] is not None:
                            new_coords[pi] = (0, 0)
                new_vars.append(TupleVariation(new_axes, new_coords))
            vf_gvar.variations[dn] = new_vars
        else:
            vf_gvar.variations[dn] = []

        vf_order.append(dn)
        vf_existing.add(dn)
        added_vf[cp] = dn

    vf_base.setGlyphOrder(vf_order)
    vf_base["maxp"].numGlyphs = len(vf_order)
    for st in vf_base["cmap"].tables:
        if st.isUnicode() and st.format in (4, 12):
            for cp, gn in added_vf.items():
                if st.format == 4 and cp > 0xFFFF:
                    continue
                st.cmap[cp] = gn

    # Drop HVAR so advance width comes strictly from hmtx/gvar phantom points
    if "HVAR" in vf_base:
        del vf_base["HVAR"]

    rename_font(vf_base, f"{cfg['family']} VF", "Regular", f"{cfg['ps_prefix']}VF-Regular")
    if "OS/2" in vf_base:
        vf_base["OS/2"].ulCodePageRange1 |= (1 << cfg["codepage_bit"])

    dst_path.parent.mkdir(parents=True, exist_ok=True)
    vf_base.save(str(dst_path))
    ttf_mb = dst_path.stat().st_size / (1024 * 1024)
    print(cli_log.saved(f"build_{variant}:VF", _rel(dst_path), f"{ttf_mb:.2f} MB, {len(vf_order)} glyphs, {len(added_vf)} added, {comp_skipped} composite skipped"))

    if make_woff2:
        _write_woff2(dst_path, f"build_{variant}:VF")
    return dst_path


def parse_weights(raw: str) -> list[str]:
    val = raw.strip()
    if not val or val.lower() == "none":
        return []
    if val.lower() == "3tier":
        return ["Light", "Regular", "Bold"]
    if val.lower() == "all":
        return list(ALL_10_WEIGHTS)
    return [w.strip() for w in val.split(",") if w.strip()]


def main() -> None:
    ap = argparse.ArgumentParser(
        description="Build Filide Font SC (WenYuan), TC (Chiron), JP/KR (Resource Han Rounded)"
    )
    ap.add_argument(
        "--variant",
        choices=["sc", "tc", "jp", "kr", "cjk-sc", "cjk-tc", "cjk-jp", "cjk-kr", "all", "all-full"],
        default="sc",
    )
    ap.add_argument("--base", type=Path, default=None, help="Explicit base TTF (single weight only)")
    ap.add_argument("--base-vf", type=Path, default=DEFAULT_BASE_VF, help="Explicit base VF TTF")
    ap.add_argument("--cjk-font", type=Path, default=None)
    ap.add_argument("--out", type=Path, default=None)
    ap.add_argument("--wght", type=float, default=None)
    ap.add_argument(
        "--weights",
        type=str,
        default="Regular",
        help="Comma-separated static weights, '3tier' (Light,Regular,Bold), 'all', or 'none' (default: Regular)",
    )
    ap.add_argument("--vf", action="store_true", help="Also build CJK Variable Font (SC/TC only)")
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

    weights = parse_weights(args.weights)

    for v in targets:
        cfg = VARIANTS[v]
        target_charset = (args.charset if len(targets) == 1 else None) or cfg["default_charset"]
        src_override = args.cjk_font if len(targets) == 1 else None
        cached_vf: Path | None = None

        # Pre-subset VF source once when building multiple weights and/or VF
        if cfg.get("supports_vf") and (args.vf or len(weights) > 1):
            vf_src = src_override or cfg["source"]
            if vf_src.exists() and "fvar" in TTFont(str(vf_src)):
                base_cmap = TTFont(str(resolve_base_ttf("Regular", args.base))).getBestCmap()
                target_cps = collect_target_codepoints(target_charset)
                cached_vf, _ = get_subsetted_vf_cache(v, vf_src, base_cmap, target_cps, target_charset)

        for w in weights:
            build_variant(
                variant=v,
                weight=w,
                base_ttf_path=args.base if (len(targets) == 1 and len(weights) == 1) else None,
                cjk_font_path=src_override,
                out_ttf_path=args.out if (len(targets) == 1 and len(weights) == 1 and not args.vf) else None,
                cjk_wght=args.wght if len(weights) == 1 else None,
                scale=args.scale,
                dy=args.dy,
                charset=target_charset,
                make_woff2=not args.no_woff2,
                trim_stubs=not args.no_trim_stubs,
                cached_vf_path=cached_vf,
            )

        if args.vf:
            if cfg.get("supports_vf"):
                build_variant_vf(
                    variant=v,
                    base_vf_path=args.base_vf,
                    cjk_vf_path=src_override,
                    out_ttf_path=args.out if (len(targets) == 1 and not weights) else None,
                    scale=args.scale,
                    dy=args.dy,
                    charset=target_charset,
                    make_woff2=not args.no_woff2,
                )
            else:
                print(f"[build_{v}:VF] Skipped (upstream {cfg['source_label']} has no native VF)")


if __name__ == "__main__":
    main()
