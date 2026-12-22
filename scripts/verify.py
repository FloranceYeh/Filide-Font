"""Automated QA verification for Filide Font builds and specimen HTML.

Usage:
    python3 scripts/verify.py
"""

import json
import re
import sys
from pathlib import Path

from fontTools.ttLib import TTFont
import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parents[1] / 'src'))
from filide_font.constants import is_fullwidth

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
SPECIMEN = ROOT / "filide-font-specimen.html"
VERSION_FILE = ROOT / "VERSION"

sys.path.insert(0, str(ROOT / "src"))
from filide_font.constants import VERSION, VERSION_FLOAT, FONT_VERSION_STR  # noqa: E402


def fail(errors, msg):
    errors.append(msg)
    print(f"[FAIL] {msg}")


def ok(msg):
    print(f"[ OK ] {msg}")


def main():
    errors = []
    ver_parts = VERSION.split(".")
    ver_id = f"{VERSION}.0" if len(ver_parts) == 2 else VERSION

    # 1. Inspect TTF builds
    ttf_names = [
        ("FilideFont-Regular.ttf", f"FilideFont-Regular-{ver_id}"),
        ("FilideFont-Italic.ttf", f"FilideFont-Italic-{ver_id}"),
        ("FilideFont-VF.ttf", f"FilideFontVF-{ver_id}"),
    ]
    g_counts, c_counts = set(), set()
    for fname, expected_n3 in ttf_names:
        path = DIST / fname
        if not path.exists():
            fail(errors, f"Missing {path.relative_to(ROOT)}")
            continue
        ft = TTFont(str(path))
        rev = ft["head"].fontRevision
        n3 = ft["name"].getDebugName(3)
        n5 = ft["name"].getDebugName(5)
        if abs(rev - VERSION_FLOAT) > 1e-4:
            fail(errors, f"{fname}: fontRevision={rev:.3f} != {VERSION_FLOAT:.3f}")
        if n3 != expected_n3:
            fail(errors, f"{fname}: name3={n3!r} != {expected_n3!r}")
        if n5 != FONT_VERSION_STR:
            fail(errors, f"{fname}: name5={n5!r} != {FONT_VERSION_STR!r}")
        gorder = ft.getGlyphOrder()
        cmap = ft.getBestCmap()
        g_counts.add(len(gorder))
        c_counts.add(len(cmap))

        # Check advance widths: non-ligatures must be 600
        def _exp_adv(gname):
            if gname.startswith("uni") and "." not in gname:
                cp = int(gname[3:], 16)
                if is_fullwidth(cp):
                    return 1200
            return 600
        bad_adv = [
            g for g in gorder
            if g != ".notdef" and not g.startswith("liga_") and ft["hmtx"][g][0] != _exp_adv(g)
        ]
        if bad_adv:
            fail(errors, f"{fname}: non-600 advance widths found: {bad_adv[:10]}")
        bad_liga = [
            g for g in gorder
            if g.startswith("liga_") and (ft["hmtx"][g][0] <= 0 or ft["hmtx"][g][0] % 600 != 0)
        ]
        if bad_liga:
            fail(errors, f"{fname}: non-multiple-of-600 ligature widths: {bad_liga[:10]}")

        if fname.endswith("-VF.ttf"):
            gvar = ft["gvar"]
            missing_gvar = [g for g in gorder if g not in gvar.variations and g not in (".notdef", "space")]
            if missing_gvar:
                fail(errors, f"{fname}: missing gvar entries: {missing_gvar[:10]}")
            else:
                ok(f"{fname}: gvar coverage 100% ({len(gvar.variations)}/{len(gorder)})")

        ok(f"{fname}: v{ver_id}, {len(gorder)} glyphs, {len(cmap)} cmap")

    # VF carries 20 extra .cursive alternate glyphs for rvrn FeatureVariations (slnt -10..-5).
    g_ok = (len(g_counts) == 1) or (len(g_counts) == 2 and max(g_counts) - min(g_counts) == 20)
    if not g_ok or len(c_counts) > 1:
        fail(errors, f"TTF glyph/cmap counts mismatch across builds: glyphs={g_counts}, cmap={c_counts}")

    # 2. Check WOFF2 exports
    for fname, _ in ttf_names:
        w2 = (DIST / fname).with_suffix(".woff2")
        if not w2.exists():
            fail(errors, f"Missing {w2.relative_to(ROOT)}")
            continue
        magic = w2.read_bytes()[:4]
        if magic != b"wOF2":
            fail(errors, f"{w2.name}: invalid magic {magic!r}")
        else:
            ok(f"{w2.name}: valid wOF2 ({w2.stat().st_size / 1024:.1f} KB)")

    # 3. Check core Unicode block completeness + JSON sync
    gjson_path = DIST / "glyphs_data.json"
    if not gjson_path.exists():
        fail(errors, "Missing dist/glyphs_data.json")
        gdata = {}
    else:
        gdata = json.loads(gjson_path.read_text(encoding="utf-8"))
        for block_name, start, end in [
            ("Box Drawing", 0x2500, 0x2580),
            ("Block Elements", 0x2580, 0x25A0),
            ("Braille Patterns", 0x2800, 0x2900),
        ]:
            missing = [hex(cp) for cp in range(start, end) if chr(cp) not in gdata]
            total = end - start
            if missing:
                fail(errors, f"{block_name}: missing {len(missing)}/{total}: {missing[:8]}")
            else:
                ok(f"{block_name}: {total}/{total} complete")

    # 4. Check specimen HTML sync & metadata
    if not SPECIMEN.exists():
        fail(errors, "Missing filide-font-specimen.html")
    else:
        html = SPECIMEN.read_text(encoding="utf-8")
        m_g = re.search(r"const GLYPHS = (\{.*\});", html)
        if not m_g:
            fail(errors, "Specimen HTML missing `const GLYPHS = {...};`")
        else:
            sg = json.loads(m_g.group(1))
            if set(sg.keys()) != set(gdata.keys()):
                diff_only_json = sorted(set(gdata) - set(sg))
                diff_only_html = sorted(set(sg) - set(gdata))
                fail(errors, f"GLYPHS key mismatch: only_json={len(diff_only_json)}, only_html={len(diff_only_html)}")
            missing_meta = [ch for ch, v in sg.items() if v.get("code") is None or not v.get("hex")]
            if missing_meta:
                fail(errors, f"Specimen GLYPHS missing code/hex: {len(missing_meta)}")
            drifted = [
                ch for ch in gdata
                if ch in sg and (sg[ch].get("d") != gdata[ch].get("d") or sg[ch].get("fills") != gdata[ch].get("fills"))
            ]
            if drifted:
                fail(errors, f"Specimen GLYPHS out of sync with JSON ({len(drifted)}): {[hex(ord(c)) for c in drifted[:8]]}")
            if not missing_meta and not drifted and set(sg.keys()) == set(gdata.keys()):
                ok(f"filide-font-specimen.html GLYPHS synced ({len(sg)} chars, 0 missing meta)")

        m_l = re.search(r"const LIGATURES = (\{.*\});", html)
        if not m_l:
            fail(errors, "Specimen HTML missing `const LIGATURES = {...};`")
        else:
            sl = json.loads(m_l.group(1))
            bad_lig = [k for k, v in sl.items() if v.get("len") is None or v.get("w") is None]
            if bad_lig:
                fail(errors, f"Specimen LIGATURES missing len/w: {bad_lig[:8]}")
            else:
                ok(f"filide-font-specimen.html LIGATURES synced ({len(sl)} ligatures)")

    # 5. Check static weights folders (dist/weights/ttf & dist/weights/woff2)
    expected_weights = [
        ("Light", 300),
        ("Regular", 400),
        ("Medium", 500),
        ("SemiBold", 600),
        ("Bold", 700),
        ("LightItalic", 300),
        ("Italic", 400),
        ("BoldItalic", 700),
    ]
    w_ttf_dir = DIST / "weights" / "ttf"
    w_w2_dir = DIST / "weights" / "woff2"
    w_ok = 0
    for stem, expected_cls in expected_weights:
        tf = w_ttf_dir / f"FilideFont-{stem}.ttf"
        wf = w_w2_dir / f"FilideFont-{stem}.woff2"
        if not tf.exists():
            fail(errors, f"Missing static TTF: {tf.relative_to(ROOT)}")
            continue
        ft = TTFont(str(tf))
        cls_val = ft["OS/2"].usWeightClass if "OS/2" in ft else None
        if cls_val != expected_cls:
            fail(errors, f"{tf.name}: usWeightClass={cls_val} != {expected_cls}")
        if not wf.exists() or wf.read_bytes()[:4] != b"wOF2":
            fail(errors, f"Missing or invalid static WOFF2: {wf.relative_to(ROOT)}")
            continue
        w_ok += 1
    if w_ok == len(expected_weights):
        ok(f"Static weights complete: {w_ok}/{len(expected_weights)} TTF + WOFF2")

    if errors:
        print(f"\nVerification FAILED with {len(errors)} error(s).")
        sys.exit(1)
    print("\nAll checks passed.")


if __name__ == "__main__":
    main()
