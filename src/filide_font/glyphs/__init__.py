"""ASCII glyph aggregator (95 printable characters)."""

from . import letters_upper, letters_lower, digits, symbols


def build_all_glyphs():
    """Return dict mapping ASCII character -> list of polylines."""
    glyphs = {" ": []}
    for mod in (letters_upper, letters_lower, digits, symbols):
        glyphs.update(mod.build())
    return glyphs
