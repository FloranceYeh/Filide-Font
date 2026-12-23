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
    ("Filide Font SC", DIST / "sc" / "FilideFontSC-Regular.ttf"),
    ("Filide Font TC", DIST / "tc" / "FilideFontTC-Regular.ttf"),
    ("Filide Font JP", DIST / "jp" / "FilideFontJP-Regular.ttf"),
    ("Filide Font KR", DIST / "kr" / "FilideFontKR-Regular.ttf"),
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
                "w": 2 if _is_fullwidth(cp) else 1,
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

    # 3. Refresh embedded subsetted CJK preview WOFF2 fonts
    refreshed_fonts = []
    if update_fonts:
        try:
            import brotli  # noqa: F401
        except ImportError:
            print("SKIP embedded WOFF2 refresh (brotli not installed)")
        else:
            for family, ttf_path in CJK_SLOTS:
                if not ttf_path.exists():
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
                new_b64, size = _subset_to_woff2_b64(ttf_path, unicodes)
                html = html[: m_f.start(2)] + new_b64 + html[m_f.end(2) :]
                refreshed_fonts.append(f"{family.split()[-1]}:{size/1024:.1f}KB")

    HTML_PATH.write_text(html, encoding="utf-8")
    print(
        f"Synced {HTML_PATH.name}: {total} glyphs "
        f"(+{added}, ~{updated}, -{removed})"
        + (f"; WOFF2 refreshed [{', '.join(refreshed_fonts)}]" if refreshed_fonts else "")
    )


if __name__ == "__main__":
    sync_specimen(update_fonts=True)
