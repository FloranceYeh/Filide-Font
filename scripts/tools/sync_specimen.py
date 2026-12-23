#!/usr/bin/env python3
"""Automatically sync filide-font-specimen.html from compiled dist/ artifacts.

Syncs:
1. `const GLYPHS = {...};` from `dist/glyphs_data.json`
2. Dynamic UI count labels (`完整字符集 (N 字符)` and `全部 (N)`)
3. Embedded subsetted CJK preview WOFF2 `@font-face` blocks when `dist/{sc,tc,jp,kr}` exist
"""
import base64
import io
import json
import re
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent.parent
DIST = ROOT / "dist"
HTML_PATH = ROOT / "filide-font-specimen.html"

CJK_SLOTS = [
    ("Filide Font SC", DIST / "sc" / "FilideFontSC-Regular.ttf", DIST / "sc" / "FilideFontSC-VF.ttf"),
    ("Filide Font TC", DIST / "tc" / "FilideFontTC-Regular.ttf", DIST / "tc" / "FilideFontTC-VF.ttf"),
    ("Filide Font JP", DIST / "jp" / "FilideFontJP-Regular.ttf", None),
    ("Filide Font KR", DIST / "kr" / "FilideFontKR-Regular.ttf", None),
]


def _is_fullwidth(cp: int) -> bool:
    return (0x3000 <= cp <= 0x303F) or (0xFF01 <= cp <= 0xFF5E) or cp in (0x30FB,)


def _subset_to_woff2_b64(ttf_path: Path, unicodes: set[int]) -> tuple[str, int]:
    font = TTFont(str(ttf_path))
    opts = subset.Options()
    opts.layout_features = ["*"]
    opts.desubroutinize = True
    opts.name_IDs = ["*"]
    opts.name_languages = ["*"]
    subsetter = subset.Subsetter(options=opts)
    subsetter.populate(unicodes=unicodes)
    subsetter.subset(font)
    font.flavor = "woff2"
    buf = io.BytesIO()
    font.save(buf)
    data = buf.getvalue()
    return base64.b64encode(data).decode("ascii"), len(data)


def _subset_cjk_vf_to_woff2_b64(vf_path: Path, unicodes: set[int]) -> tuple[str, int]:
    """Subset a CJK VF to CJK-only codepoints keeping only continuous wght (300..700)."""
    from fontTools.subset import Options, Subsetter
    from fontTools.varLib.instancer import instantiateVariableFont

    cjk_only = {cp for cp in unicodes if cp > 0x7F}
    ft = TTFont(str(vf_path))
    opt = Options()
    opt.layout_features = []
    opt.drop_tables += ["GSUB", "GPOS", "GDEF", "BASE", "VORG", "vhea", "vmtx", "VVAR", "gasp"]
    sub = Subsetter(options=opt)
    sub.populate(unicodes=cjk_only)
    sub.subset(ft)
    if "fvar" in ft and any(a.axisTag == "slnt" for a in ft["fvar"].axes):
        ft = instantiateVariableFont(ft, {"slnt": 0}, inplace=True)
    ft.flavor = "woff2"
    buf = io.BytesIO()
    ft.save(buf)
    data = buf.getvalue()
    return base64.b64encode(data).decode("ascii"), len(data)


def sync_specimen(update_fonts: bool = True) -> None:
    if not HTML_PATH.exists():
        print(f"SKIP: {HTML_PATH.name} not found")
        return
    gjson = DIST / "glyphs_data.json"
    if not gjson.exists():
        print("SKIP: dist/glyphs_data.json not found")
        return

    html = HTML_PATH.read_text(encoding="utf-8")
    gdata = json.loads(gjson.read_text(encoding="utf-8"))

    # 1. Sync GLYPHS JSON block
    m_g = re.search(r"const GLYPHS = (\{.*?\});", html, flags=re.S)
    if not m_g:
        raise RuntimeError("GLYPHS block not found in filide-font-specimen.html")
    sg = json.loads(m_g.group(1))
    new_sg = {}
    added = updated = 0
    for ch, entry in gdata.items():
        cp = ord(ch)
        if ch in sg:
            merged = dict(sg[ch])
            changed = False
            for k in ("d", "dots", "fills"):
                if k in entry:
                    if merged.get(k) != entry[k]:
                        merged[k] = entry[k]
                        changed = True
                elif k in merged:
                    merged.pop(k, None)
                    changed = True
            if changed:
                updated += 1
            new_sg[ch] = merged
        else:
            new_sg[ch] = {
                **entry,
                "code": cp,
                "hex": f"U+{cp:04X}",
                "w": 24 if _is_fullwidth(cp) else 12,
            }
            added += 1
    removed = len(set(sg) - set(new_sg))
    html = (
        html[: m_g.start()]
        + "const GLYPHS = "
        + json.dumps(new_sg, ensure_ascii=False, separators=(",", ":"))
        + ";"
        + html[m_g.end() :]
    )

    # 2. Sync dynamic UI count labels
    total = len(new_sg)
    html = re.sub(r"完整字符集 \(\d+ 字符\)", f"完整字符集 ({total} 字符)", html)
    html = re.sub(r"全部 \(\d+\)", f"全部 ({total})", html)

    refreshed_fonts = []
    subset_chars = {}
    # 3a. Refresh embedded base Filide Font VF WOFF2 if present
    vf_w2 = DIST / "FilideFont-VF.woff2"
    if update_fonts and vf_w2.exists():
        pat_vf = re.compile(
            r'(font-family:\s*"Filide Font VF";\s*src:\s*url\("data:font/woff2;base64,)([^"]+)(")'
        )
        m_vf = pat_vf.search(html)
        if m_vf:
            vf_bytes = vf_w2.read_bytes()
            html = html[: m_vf.start(2)] + base64.b64encode(vf_bytes).decode("ascii") + html[m_vf.end(2) :]
            refreshed_fonts.append(f"VF:{len(vf_bytes)/1024:.1f}KB")

    # 3b. Refresh embedded subsetted CJK preview WOFF2 fonts
    if update_fonts:
        try:
            import brotli  # noqa: F401
        except ImportError:
            print("SKIP embedded WOFF2 refresh (brotli not installed)")
        else:
            for family, ttf_path, vf_path in CJK_SLOTS:
                use_vf = vf_path is not None and vf_path.exists()
                src_path = vf_path if use_vf else ttf_path
                if not src_path.exists():
                    continue
                pat = re.compile(
                    rf'(font-family:\s*"{re.escape(family)}";\s*src:\s*url\("data:font/woff2;base64,)([^"]+)(")',
                )
                m_f = pat.search(html)
                if not m_f:
                    continue
                old_raw = base64.b64decode(m_f.group(2))
                old_font = TTFont(io.BytesIO(old_raw))
                unicodes = set(old_font.getBestCmap().keys())
                if use_vf:
                    new_b64, size = _subset_cjk_vf_to_woff2_b64(src_path, unicodes)
                    tag = f"{family.split()[-1]}-VF"
                else:
                    new_b64, size = _subset_to_woff2_b64(src_path, unicodes)
                    tag = family.split()[-1]
                html = html[: m_f.start(2)] + new_b64 + html[m_f.end(2) :]
                # Keep @font-face font-weight aligned with VF vs static subset
                fw_target = "300 700" if use_vf else "400"
                html = re.sub(
                    rf'(font-family:\s*"{re.escape(family)}";[^}}]*?font-weight:\s*)([^;]+)(;)',
                    rf'\g<1>{fw_target}\g<3>',
                    html,
                    count=1,
                    flags=re.S,
                )
                loc_key = family.split()[-1].lower()
                # Preserve full subset char list even when VF embeds CJK-only
                subset_chars[loc_key] = "".join(chr(cp) for cp in sorted(unicodes))
                refreshed_fonts.append(f"{tag}:{size/1024:.1f}KB")
            m_cs = re.search(r"const CJK_SUBSET_CHARS = (\{.*?\});", html, flags=re.S)
            if m_cs and subset_chars:
                html = (
                    html[: m_cs.start()]
                    + "const CJK_SUBSET_CHARS = "
                    + json.dumps(subset_chars, ensure_ascii=False)
                    + ";"
                    + html[m_cs.end() :]
                )

    HTML_PATH.write_text(html, encoding="utf-8")
    print(
        f"Synced {HTML_PATH.name}: {total} glyphs "
        f"(+{added}, ~{updated}, -{removed})"
        + (f"; WOFF2 refreshed [{', '.join(refreshed_fonts)}]" if refreshed_fonts else "")
    )


if __name__ == "__main__":
    sync_specimen(update_fonts=True)
