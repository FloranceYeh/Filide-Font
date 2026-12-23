"""Zero-dependency ANSI color helpers for build and QA CLI output.

Respects NO_COLOR, FORCE_COLOR, and TTY detection so redirected logs and CI
stay clean while interactive terminals get crisp semantic highlighting.
"""

import os
import sys

if os.name == "nt":
    os.system("")  # Enable ANSI VT processing on Windows consoles when available


def _colors_enabled() -> bool:
    if os.environ.get("NO_COLOR"):
        return False
    force = os.environ.get("FORCE_COLOR", "")
    if force and force != "0":
        return True
    return hasattr(sys.stdout, "isatty") and sys.stdout.isatty()


def _wrap(text: str, code: str) -> str:
    if not _colors_enabled():
        return text
    return f"\033[{code}m{text}\033[0m"


def tag(label: str) -> str:
    return _wrap(f"[{label}]", "1;36")


def ok_badge() -> str:
    return _wrap("[ OK ]", "1;32")


def fail_badge() -> str:
    return _wrap("[FAIL]", "1;31")


def skip_badge() -> str:
    return _wrap("[SKIP]", "33")


def path(text: str) -> str:
    return _wrap(text, "34")


def dim(text: str) -> str:
    return _wrap(text, "2")


def ok(text: str) -> str:
    return _wrap(text, "32")


def err(text: str) -> str:
    return _wrap(text, "1;31")


def warn(text: str) -> str:
    return _wrap(text, "33")


def saved(label: str, rel_path: str, detail: str = "") -> str:
    suffix = f" {dim(f'({detail})')}" if detail else ""
    return f"{tag(label)} {_wrap('Saved', '32')} {path(rel_path)}{suffix}"
