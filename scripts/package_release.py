#!/usr/bin/env python3
"""Package Filide Font release assets into 17 separate ZIPs (6 VF + 11 static) + .sha256.

Every ZIP archive includes LICENSE. VF fonts are packaged separately from static
multi-weight ZIPs so users only download what they need.

  1. base:
     - FilideFont-VF.zip       (FilideFont-VF.ttf + FilideFont-VF.woff2 + LICENSE)
     - FilideFont.zip          (10 static TTFs + 10 WOFF2s + LICENSE)
     - FilideFontNF-VF.zip     (FilideFontNF-VF.ttf + LICENSE)
     - FilideFont-NF.zip       (10 static TTFs (5 upright + 5 italic) + LICENSE)
     - FilideFont-NFM.zip      (10 static TTFs (5 upright + 5 italic) + LICENSE, 1:1 base-only)
  2. sc:
     - FilideFontSC-VF.zip     (FilideFontSC-VF.ttf + LICENSE)
     - FilideFont-SC.zip       (10 static TTFs (5 upright + 5 italic) + LICENSE)
     - FilideFontNF-SC-VF.zip  (FilideFontNF-SC-VF.ttf + LICENSE)
     - FilideFont-NF-SC.zip    (10 static TTFs (5 upright + 5 italic) + LICENSE)
  3. tc:
     - FilideFontTC-VF.zip     (FilideFontTC-VF.ttf + LICENSE)
     - FilideFont-TC.zip       (10 static TTFs (5 upright + 5 italic) + LICENSE)
     - FilideFontNF-TC-VF.zip  (FilideFontNF-TC-VF.ttf + LICENSE)
     - FilideFont-NF-TC.zip    (10 static TTFs (5 upright + 5 italic) + LICENSE)
  4. jp (no native VF upstream):
     - FilideFont-JP.zip       (10 static TTFs (5 upright + 5 italic) + LICENSE)
     - FilideFont-NF-JP.zip    (10 static TTFs (5 upright + 5 italic) + LICENSE)
  5. kr (no native VF upstream):
     - FilideFont-KR.zip       (10 static TTFs (5 upright + 5 italic) + LICENSE)
     - FilideFont-NF-KR.zip    (10 static TTFs (5 upright + 5 italic) + LICENSE)
"""
import argparse
import hashlib
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
OUT_DIR = DIST / "release"
LICENSE_FILE = ROOT / "LICENSE"

STATIC_10TIER = [
    "Light", "Regular", "Medium", "SemiBold", "Bold",
    "LightItalic", "Italic", "MediumItalic", "SemiBoldItalic", "BoldItalic",
]


def _write_sha256(path: Path) -> None:
    sha = hashlib.sha256(path.read_bytes()).hexdigest()
    sha_path = OUT_DIR / f"{path.name}.sha256"
    sha_path.write_text(f"{sha}  {path.name}\n", encoding="utf-8")
    mb = path.stat().st_size / (1024 * 1024)
    print(f"[ok] {path.name} ({mb:.2f} MB)  sha256={sha[:12]}...")


def _pack_zip(zip_name: str, files: list[Path]) -> Path | None:
    existing = [p for p in files if p.exists()]
    missing = [p for p in files if not p.exists()]
    for m in missing:
        print(f"[warn] Missing for {zip_name}: {m}")
    if not existing:
        print(f"[skip] {zip_name} (no matching files)")
        return None

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    zip_path = OUT_DIR / zip_name
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for fp in existing:
            zf.write(fp, arcname=fp.name)
        if LICENSE_FILE.exists():
            zf.write(LICENSE_FILE, arcname="LICENSE")

    _write_sha256(zip_path)
    return zip_path


def _cjk_group_specs(locale: str, prefix: str, has_vf: bool) -> list[tuple[str, list[Path]]]:
    upper = locale.upper()
    cjk_dir = DIST / locale
    nf_dir = DIST / f"nf-{locale}"

    zips: list[tuple[str, list[Path]]] = []
    if has_vf:
        zips.append((f"{prefix}-VF.zip", [cjk_dir / f"{prefix}-VF.ttf"]))
        zips.append((f"FilideFontNF-{upper}-VF.zip", [nf_dir / f"FilideFontNF-{upper}-VF.ttf"]))

    zips.append((f"FilideFont-{upper}.zip", [cjk_dir / f"{prefix}-{w}.ttf" for w in STATIC_10TIER]))
    zips.append((f"FilideFont-NF-{upper}.zip", [nf_dir / f"FilideFontNF-{upper}-{w}.ttf" for w in STATIC_10TIER]))
    return zips


def build_group_specs(group: str) -> list[tuple[str, list[Path]]]:
    specs: dict[str, list[tuple[str, list[Path]]]] = {
        "base": [
            ("FilideFont-VF.zip", [DIST / "FilideFont-VF.ttf", DIST / "FilideFont-VF.woff2"]),
            (
                "FilideFont.zip",
                [
                    *sorted((DIST / "weights" / "ttf").glob("*.ttf")),
                    *sorted((DIST / "weights" / "woff2").glob("*.woff2")),
                ],
            ),
            ("FilideFontNF-VF.zip", [DIST / "nf" / "FilideFontNF-VF.ttf"]),
            ("FilideFont-NF.zip", [DIST / "nf" / f"FilideFontNF-{w}.ttf" for w in STATIC_10TIER]),
            ("FilideFont-NFM.zip", [DIST / "nfm" / f"FilideFontNFM-{w}.ttf" for w in STATIC_10TIER]),
        ],
        "sc": _cjk_group_specs("sc", "FilideFontSC", has_vf=True),
        "tc": _cjk_group_specs("tc", "FilideFontTC", has_vf=True),
        "jp": _cjk_group_specs("jp", "FilideFontJP", has_vf=False),
        "kr": _cjk_group_specs("kr", "FilideFontKR", has_vf=False),
    }
    if group == "all":
        out: list[tuple[str, list[Path]]] = []
        for k in ["base", "sc", "tc", "jp", "kr"]:
            out.extend(specs[k])
        return out
    return specs[group]


def main() -> None:
    ap = argparse.ArgumentParser(description="Package Filide Font release ZIPs (6 VF + 11 static) + .sha256")
    ap.add_argument(
        "--group",
        choices=["base", "sc", "tc", "jp", "kr", "all"],
        default="all",
        help="Which release group to package (default: all)",
    )
    args = ap.parse_args()

    for zip_name, files in build_group_specs(args.group):
        _pack_zip(zip_name, files)


if __name__ == "__main__":
    main()
