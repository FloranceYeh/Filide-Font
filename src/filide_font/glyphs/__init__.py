"""Glyph aggregator: 95 printable ASCII + Latin-1 Supplement + non-CJK symbols."""

from . import letters_upper, letters_lower, digits, symbols, latin_ext, symbols_ext


def build_all_glyphs():
    """Return dict mapping character -> list of polylines."""
    glyphs = {" ": []}
    for mod in (letters_upper, letters_lower, digits, symbols):
        glyphs.update(mod.build())
    glyphs.update(latin_ext.build(glyphs))
    glyphs.update(symbols_ext.build(glyphs))
    return glyphs
