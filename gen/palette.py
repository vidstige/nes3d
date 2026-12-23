"""The 32 palette bytes: four background palettes, then four sprite
palettes. The background is two dark grays, the second palette with
them swapped, so the object's colors carry the picture.
"""
from __future__ import annotations

BACKDROP = 0x0F
GRAYS = [0x2D, 0x00]  # on a 2C02: #4E4E4E, #666666
PALETTE = [
    BACKDROP, *GRAYS, BACKDROP,
    BACKDROP, *GRAYS[::-1], BACKDROP,
] + [BACKDROP] * 8 + [
    BACKDROP, 0x1C, 0x2C, 0x3C,  # object: teal, cyan, pale cyan
] + [BACKDROP] * 12


def write_palette() -> bytes:
    return bytes(PALETTE)
