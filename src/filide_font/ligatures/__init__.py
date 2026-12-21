"""Static ligature aggregator with dynamic engine override sync."""

from .base import build_base_ligatures
from .extras import build_extra_ligatures
from .extended import build_extended_ligatures
from .overrides import apply_dynamic_overrides


def build_all_ligatures(glyphs, overrides_path=None):
    """Build all static ligatures and optionally apply dynamic JS overrides."""
    ligs = build_base_ligatures(glyphs)
    build_extra_ligatures(glyphs, ligs)
    build_extended_ligatures(glyphs, ligs)
    applied = 0
    if overrides_path is not None:
        applied = apply_dynamic_overrides(ligs, overrides_path)
    return ligs, applied
