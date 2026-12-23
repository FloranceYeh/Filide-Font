#!/usr/bin/env python3
"""Package FilideFont into organized folders inside dist/FilideFont-package.zip."""

import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
OUT_ZIP = DIST / "FilideFont-package.zip"

INCLUDE_DIRS = [".github", "src", "scripts", "images"]
INCLUDE_FILES = [
    "VERSION",
    "README.md",
    "LICENSE",
    "requirements.txt",
    ".gitignore",
    "filide-font-specimen.html",
]


def main():
    DIST.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(OUT_ZIP, "w", zipfile.ZIP_DEFLATED) as zf:
        # 1. Variable fonts -> fonts/variable/
        for name in ("FilideFont-VF.ttf", "FilideFont-VF.woff2"):
            fp = DIST / name
            if fp.exists():
                zf.write(fp, f"fonts/variable/{name}")

        # 2. Static TTF weights -> fonts/static/ttf/
        weights_ttf = DIST / "weights" / "ttf"
        if weights_ttf.exists():
            for p in sorted(weights_ttf.glob("*.ttf")):
                zf.write(p, f"fonts/static/ttf/{p.name}")

        # 3. Static WOFF2 weights -> fonts/static/woff2/
        weights_w2 = DIST / "weights" / "woff2"
        if weights_w2.exists():
            for p in sorted(weights_w2.glob("*.woff2")):
                zf.write(p, f"fonts/static/woff2/{p.name}")

        # 4. CJK 2:1 editions -> fonts/cjk/{sc,tc,jp,kr}/
        for variant in ("sc", "tc", "jp", "kr"):
            vdir = DIST / variant
            if not vdir.exists():
                continue
            for ext in ("*.ttf", "*.woff2"):
                for p in sorted(vdir.glob(ext)):
                    zf.write(p, f"fonts/cjk/{variant}/{p.name}")

        # 5. Full CJK 2:1 editions -> fonts/cjk-full/{sc,tc,jp,kr}/
        for variant in ("cjk-sc", "cjk-tc", "cjk-jp", "cjk-kr"):
            vdir = DIST / variant
            if not vdir.exists():
                continue
            for ext in ("*.ttf", "*.woff2"):
                for p in sorted(vdir.glob(ext)):
                    zf.write(p, f"fonts/cjk-full/{variant}/{p.name}")

        # 6. Nerd Fonts editions -> fonts/nf/ and fonts/nfm/
        for variant in ("nf", "nfm"):
            vdir = DIST / variant
            if not vdir.exists():
                continue
            for ext in ("*.ttf", "*.woff2"):
                for p in sorted(vdir.glob(ext)):
                    zf.write(p, f"fonts/{variant}/{p.name}")

        # 7. Source & docs -> source/
        for fname in INCLUDE_FILES:
            fp = ROOT / fname
            if fp.exists():
                zf.write(fp, f"source/{fname}")
        for dname in INCLUDE_DIRS:
            dp = ROOT / dname
            if not dp.exists():
                continue
            for p in sorted(dp.rglob("*")):
                if p.is_file() and "__pycache__" not in p.parts:
                    zf.write(p, f"source/{p.relative_to(ROOT).as_posix()}")

    print(f"Packaged dist/{OUT_ZIP.name}: {OUT_ZIP.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
