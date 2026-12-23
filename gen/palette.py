"""The 32 palette bytes: four background palettes, then four sprite
palettes. Only the first of each is used. The background is grays so
the object's colors, darkest first, carry the picture.
"""
from __future__ import annotations

BACKDROP = 0x0F
PALETTE = [
    # background grays; not $2D, which emulators disagree on placing
    # above or below $00
    BACKDROP, 0x00, 0x10, 0x3D,
] + [BACKDROP] * 12 + [
    BACKDROP, 0x1C, 0x2C, 0x3C,  # object: teal, cyan, pale cyan
] + [BACKDROP] * 12


def write_palette() -> bytes:
    return bytes(PALETTE)
