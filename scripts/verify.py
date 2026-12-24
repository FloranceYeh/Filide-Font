"""Automated QA verification for Filide Font builds and specimen HTML.

Usage:
    python3 scripts/verify.py
"""

import json
import re
import shutil
import subprocess
import sys
import tempfile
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
from filide_font import cli_log  # noqa: E402


def fail(errors, msg):
    errors.append(msg)
    print(f"{cli_log.fail_badge()} {msg}")


def ok(msg):
    print(f"{cli_log.ok_badge()} {msg}")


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

        if "gasp" not in ft or ft["gasp"].version != 1 or ft["gasp"].gaspRange != {0xFFFF: 0x000F}:
            fail(errors, f"{fname}: missing or unexpected gasp table")
        if "OS/2" in ft and (ft["OS/2"].panose.bFamilyType != 2 or ft["OS/2"].panose.bProportion != 9):
            fail(errors, f"{fname}: OS/2 PANOSE is not monospace (2, 9)")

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
            ("Latin Extended-A", 0x0100, 0x0180),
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
            bad_w = [f"U+{ord(ch):04X}={v.get('w')}" for ch, v in sg.items() if v.get("w") not in (None, 12, 24)]
            if bad_w:
                fail(errors, f"Specimen GLYPHS invalid w ({len(bad_w)}): {bad_w[:10]}")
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
        ("Light", 300, False),
        ("Regular", 400, False),
        ("Medium", 500, False),
        ("SemiBold", 600, False),
        ("Bold", 700, False),
        ("LightItalic", 300, True),
        ("Italic", 400, True),
        ("MediumItalic", 500, True),
        ("SemiBoldItalic", 600, True),
        ("BoldItalic", 700, True),
    ]
    w_ttf_dir = DIST / "weights" / "ttf"
    w_w2_dir = DIST / "weights" / "woff2"
    w_ok = 0
    for stem, expected_cls, expect_italic in expected_weights:
        tf = w_ttf_dir / f"FilideFont-{stem}.ttf"
        wf = w_w2_dir / f"FilideFont-{stem}.woff2"
        if not tf.exists():
            fail(errors, f"Missing static TTF: {tf.relative_to(ROOT)}")
            continue
        ft = TTFont(str(tf))
        cls_val = ft["OS/2"].usWeightClass if "OS/2" in ft else None
        if cls_val != expected_cls:
            fail(errors, f"{tf.name}: usWeightClass={cls_val} != {expected_cls}")
        angle = ft["post"].italicAngle if "post" in ft else 0.0
        is_ital_flag = bool(ft["OS/2"].fsSelection & 0x01) if "OS/2" in ft else False
        if expect_italic and (angle >= 0 or not is_ital_flag):
            fail(errors, f"{tf.name}: expected italic metadata (angle={angle}, ITALIC={is_ital_flag})")
        elif not expect_italic and (angle != 0 or is_ital_flag):
            fail(errors, f"{tf.name}: unexpected italic metadata on upright (angle={angle}, ITALIC={is_ital_flag})")
        if not wf.exists() or wf.read_bytes()[:4] != b"wOF2":
            fail(errors, f"Missing or invalid static WOFF2: {wf.relative_to(ROOT)}")
            continue
        w_ok += 1
    if w_ok == len(expected_weights):
        ok(f"Static weights complete: {w_ok}/{len(expected_weights)} TTF + WOFF2")

    # 6. Check CJK / NF / NFM builds if present (gracefully skipped in base-only CI)
    base_ttf = DIST / "FilideFont-Regular.ttf"
    if base_ttf.exists():
        bft = TTFont(str(base_ttf))
        base_upm = bft["head"].unitsPerEm
        base_os2 = bft["OS/2"]
        expected_metrics = (
            base_os2.usWinAscent,
            base_os2.usWinDescent,
            base_os2.sTypoAscender,
            base_os2.sTypoDescender,
            base_os2.xAvgCharWidth,
        )
        cjk_dirs = ["sc", "tc", "jp", "kr", "cjk-sc", "cjk-tc", "cjk-jp", "cjk-kr", "nf", "nfm"]
        checked_extra = 0
        for dname in cjk_dirs:
            dpath = DIST / dname
            if not dpath.is_dir():
                continue
            for tf in sorted(dpath.glob("*.ttf")):
                ft = TTFont(str(tf))
                if ft["head"].unitsPerEm != base_upm:
                    fail(errors, f"{tf.relative_to(ROOT)}: UPM={ft['head'].unitsPerEm} != {base_upm}")
                    continue
                os2 = ft["OS/2"]
                m = (
                    os2.usWinAscent,
                    os2.usWinDescent,
                    os2.sTypoAscender,
                    os2.sTypoDescender,
                    os2.xAvgCharWidth,
                )
                if m != expected_metrics:
                    fail(errors, f"{tf.relative_to(ROOT)}: OS/2 metrics {m} != base {expected_metrics}")
                    continue
                # Sample 2:1 advance width check (600 halfwidth / 1200 fullwidth)
                cmap = ft.getBestCmap() or {}
                bad_sample = []
                for ch, exp_w in [(" ", 600), ("A", 600), ("0", 600), ("字", 1200), ("中", 1200), ("あ", 1200), ("한", 1200)]:
                    g = cmap.get(ord(ch))
                    if g and ft["hmtx"][g][0] != exp_w:
                        bad_sample.append((ch, ft["hmtx"][g][0], exp_w))
                if bad_sample:
                    fail(errors, f"{tf.relative_to(ROOT)}: 2:1 sample width mismatch: {bad_sample}")
                    continue
                # Check companion WOFF2 if present
                w2 = tf.with_suffix(".woff2")
                if w2.exists() and w2.read_bytes()[:4] != b"wOF2":
                    fail(errors, f"{w2.relative_to(ROOT)}: invalid wOF2 magic")
                    continue
                checked_extra += 1
        if checked_extra:
            ok(f"CJK/NF builds verified: {checked_extra} TTF(s) match base UPM/OS2/2:1 widths")

    # 7. Check specimen embedded fonts, CJK_SUBSET_CHARS, and inline JS syntax
    if SPECIMEN.exists():
        html = SPECIMEN.read_text(encoding="utf-8")
        expected_faces = ["Filide Font VF", "Filide Font SC", "Filide Font TC", "Filide Font JP", "Filide Font KR"]
        missing_faces = [f for f in expected_faces if f"font-family: '{f}'" not in html and f'font-family: "{f}"' not in html]
        if missing_faces:
            fail(errors, f"Specimen HTML missing embedded @font-face: {missing_faces}")
        else:
            ok(f"Specimen HTML embedded @font-face complete ({len(expected_faces)}/5)")

        m_sub = re.search(r"const CJK_SUBSET_CHARS = (\{.*\});", html)
        if not m_sub:
            fail(errors, "Specimen HTML missing `const CJK_SUBSET_CHARS = {...};`")
        else:
            try:
                sub = json.loads(m_sub.group(1))
                counts = {k: len(sub.get(k, "")) for k in ("sc", "tc", "jp", "kr")}
                if any(v == 0 for v in counts.values()):
                    fail(errors, f"Specimen CJK_SUBSET_CHARS has empty subset: {counts}")
                else:
                    ok(f"Specimen CJK_SUBSET_CHARS valid ({counts})")
            except json.JSONDecodeError as e:
                fail(errors, f"Specimen CJK_SUBSET_CHARS invalid JSON: {e}")

        if shutil.which("node"):
            scripts = re.findall(r"<script[^>]*>([\s\S]*?)</script>", html)
            js_ok = True
            for i, s in enumerate(scripts):
                with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as f:
                    f.write(s)
                    tmp = f.name
                try:
                    res = subprocess.run(["node", "--check", tmp], capture_output=True, text=True)
                    if res.returncode != 0:
                        fail(errors, f"Specimen <script> #{i} syntax error: {res.stderr.strip()}")
                        js_ok = False
                finally:
                    Path(tmp).unlink(missing_ok=True)
            if js_ok:
                ok(f"Specimen inline JS syntax valid ({len(scripts)} script block(s))")
        else:
            print(f"{cli_log.skip_badge()} node not found; skipping specimen JS syntax check")

    # 8. HarfBuzz OpenType shaping & ligature regression tests
    try:
        import uharfbuzz as hb  # type: ignore
    except ImportError:
        print(f"{cli_log.skip_badge()} uharfbuzz not installed; skipping shaping regression tests")
    else:
        hb_cases = [
            # (filename, text, features, variations, expected_glyph_names)
            ("FilideFont-Regular.ttf", "===", {}, None, ["liga_003D_003D_003D"]),
            ("FilideFont-Regular.ttf", "====>", {}, None, ["equal_start", "equal_mid", "equal_mid", "equal_mid", "greater_e_end"]),
            ("FilideFont-Regular.ttf", "----->", {}, None, ["hyphen_start", "hyphen_mid", "hyphen_mid", "hyphen_mid", "hyphen_mid", "greater_h_end"]),
            ("FilideFont-Regular.ttf", "~~~", {}, None, ["tilde_tile", "tilde_tile", "tilde_tile"]),
            ("FilideFont-Regular.ttf", "~/", {}, None, ["uni007E", "uni002F"]),
            ("FilideFont-Regular.ttf", "->", {}, None, ["liga_002D_003E"]),
            ("FilideFont-Regular.ttf", "->", {"ss04": 1}, None, ["liga_002D_003E"]),
            ("FilideFont-Regular.ttf", "fi", {}, None, ["liga_up_fi"]),
            ("FilideFont-Regular.ttf", "ffi", {}, None, ["liga_up_ffi"]),
            ("FilideFont-Regular.ttf", "fi", {"ss05": 1}, None, ["uni0066", "uni0069"]),
            ("FilideFont-Regular.ttf", "ffi", {"ss05": 1}, None, ["uni0066", "uni0066", "uni0069"]),
            ("FilideFont-Regular.ttf", "ff", {"ss05": 1}, None, ["liga_up_f_tf_start", "liga_up_f_tf_end"]),
            ("FilideFont-Regular.ttf", "fi", {"ss04": 1}, None, ["uni0066", "uni0069"]),
            ("FilideFont-Regular.ttf", "0", {"zero": 1}, None, ["uni0030.zero"]),
            ("FilideFont-Regular.ttf", "ftftf", {}, None, ["liga_up_f_tf_start", "liga_up_t_tf_mid", "liga_up_f_tf_mid", "liga_up_t_tf_mid", "liga_up_f_tf_end"]),
            ("FilideFont-Italic.ttf", "allll", {}, None, ["liga_it_al", "liga_it_ll_open", "liga_it_l_end"]),
            ("FilideFont-Italic.ttf", "fi", {}, None, ["liga_it_fi"]),
            ("FilideFont-Italic.ttf", "fi", {"ss05": 1}, None, ["uni0066", "uni0069"]),
            ("FilideFont-Italic.ttf", "fi", {"ss03": 1}, None, ["liga_up_fi"]),
            ("FilideFont-Italic.ttf", "fi", {"ss03": 1, "ss05": 1}, None, ["uni0066.ss03", "uni0069.ss03"]),
            ("FilideFont-Italic.ttf", "a", {"cv30": 1}, None, ["uni0061.ss03"]),
            ("FilideFont-VF.ttf", "fi", {}, {"wght": 400, "slnt": 0}, ["liga_up_fi"]),
            ("FilideFont-VF.ttf", "fi", {}, {"wght": 400, "slnt": -10}, ["liga_it_fi"]),
            ("FilideFont-VF.ttf", "fi", {"ss05": 1}, {"wght": 400, "slnt": -10}, ["uni0066.cursive", "uni0069.cursive"]),
            ("FilideFont-VF.ttf", "fi", {"ss03": 1, "ss05": 1}, {"wght": 400, "slnt": -10}, ["uni0066.ss03", "uni0069.ss03"]),
            ("FilideFont-VF.ttf", "allll", {}, {"wght": 400, "slnt": -10}, ["liga_it_al", "liga_it_ll_open", "liga_it_l_end"]),
            ("FilideFont-VF.ttf", "a", {}, {"wght": 400, "slnt": -10}, ["uni0061.cursive"]),
            ("FilideFont-VF.ttf", "a", {"ss03": 1}, {"wght": 400, "slnt": -10}, ["uni0061.ss03"]),
        ]
        _hb_cache = {}
        hb_ok = 0
        for fname, text, feats, variations, expected in hb_cases:
            fpath = DIST / fname
            if not fpath.exists():
                continue
            if fname not in _hb_cache:
                blob = hb.Blob.from_file_path(str(fpath))
                face = hb.Face(blob)
                gorder = TTFont(str(fpath)).getGlyphOrder()
                _hb_cache[fname] = (face, gorder)
            face, gorder = _hb_cache[fname]
            font = hb.Font(face)
            if variations:
                font.set_variations(variations)
            buf = hb.Buffer()
            buf.add_str(text)
            buf.guess_segment_properties()
            hb.shape(font, buf, feats)
            got = [gorder[info.codepoint] for info in buf.glyph_infos]
            if got != expected:
                fail(errors, f"HarfBuzz {fname} {text!r} f={feats} v={variations}: got {got}, expected {expected}")
            else:
                hb_ok += 1
        if hb_ok == len(hb_cases):
            ok(f"HarfBuzz shaping regression: {hb_ok}/{len(hb_cases)} passed (Regular, Italic, VF)")

    if errors:
        print(f"\n{cli_log.err(f'Verification FAILED with {len(errors)} error(s).')}")
        sys.exit(1)
    print(f"\n{cli_log.ok('All checks passed.')}")


if __name__ == "__main__":
    main()
