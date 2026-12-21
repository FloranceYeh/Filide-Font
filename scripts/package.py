#!/usr/bin/env python3
"""Package FilideFont source and built font into dist/FilideFont-package.zip."""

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
        for fname in INCLUDE_FILES:
            fp = ROOT / fname
            if fp.exists():
                zf.write(fp, fname)
        built_ttf = DIST / "FilideFont-Regular.ttf"
        if built_ttf.exists():
            zf.write(built_ttf, "FilideFont-Regular.ttf")
        for dname in INCLUDE_DIRS:
            dp = ROOT / dname
            if not dp.exists():
                continue
            for p in sorted(dp.rglob("*")):
                if p.is_file() and "__pycache__" not in p.parts:
                    zf.write(p, p.relative_to(ROOT).as_posix())
    print(f"Packaged dist/{OUT_ZIP.name}: {OUT_ZIP.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
