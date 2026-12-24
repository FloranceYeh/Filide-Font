"""Glyph aggregator: 95 printable ASCII + Latin-1 Supplement + non-CJK symbols + Console UI."""

from . import letters_upper, letters_lower, digits, symbols, latin_ext, cyrillic, symbols_ext, console_ui, programming_ext, v23_ext, fullwidth


def build_all_glyphs():
    """Return dict mapping character -> list of polylines / ('FILL', pts)."""
    glyphs = {" ": []}
    for mod in (letters_upper, letters_lower, digits, symbols):
        glyphs.update(mod.build())
    glyphs.update(latin_ext.build(glyphs))
    glyphs.update(cyrillic.build(glyphs))
    glyphs.update(symbols_ext.build(glyphs))
    glyphs.update(console_ui.build())
    glyphs.update(programming_ext.build(glyphs))
    glyphs.update(v23_ext.build(glyphs))
    glyphs.update(fullwidth.build(glyphs))
    return glyphs
from .italic_cursive import build_italic_cursive
