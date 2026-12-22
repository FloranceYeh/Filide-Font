"""Loads dynamic preview engine overrides to eliminate TTF vs HTML drift."""

import json
import re
from pathlib import Path


DEFAULT_OVERRIDES_PATH = Path(__file__).with_name("dyn_overrides.json")


def apply_dynamic_overrides(ligs, overrides_path=None):
    """Apply exported SVG path overrides bundled under src/ (defaults to dyn_overrides.json)."""
    ov_path = Path(overrides_path) if overrides_path is not None else DEFAULT_OVERRIDES_PATH
    if not ov_path.exists():
        return 0
    ov_data = json.loads(ov_path.read_text(encoding="utf-8"))
    applied = 0
    for seq, entry in ov_data.items():
        if seq not in ligs:
            continue
        pls = []
        toks = re.findall(r"[MLZ]|-?\d+(?:\.\d+)?", entry.get("d", ""))
        cur = []
        i = 0
        cmd = None
        while i < len(toks):
            t = toks[i]
            if t in ("M", "L", "Z"):
                cmd = t
                i += 1
                if cmd == "Z" and cur:
                    cur.append(cur[0])
                    pls.append(cur)
                    cur = []
                continue
            x, y = float(toks[i]), float(toks[i + 1])
            i += 2
            if cmd == "M":
                if cur:
                    pls.append(cur)
                cur = [(x, y)]
                cmd = "L"
            elif cmd == "L":
                cur.append((x, y))
        if cur:
            pls.append(cur)
        for dot in entry.get("dots", []):
            cx, cy = float(dot[0]), float(dot[1])
            pls.append([(cx, cy)])
        ligs[seq] = pls
        applied += 1
    return applied
