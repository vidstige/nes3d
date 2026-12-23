"""Color themes, cycled with the A button.

Each theme is 32 bytes: four background palettes, in the roles
background.py gives them, then four sprite palettes. Only sprite
palette 0 is used, its colors are the object's shades, darkest first.
Color 0 of every palette must be the shared backdrop, since the
sprite palettes' first entries mirror the background's.
"""
from __future__ import annotations
from typing import List

NEON = [
    0x0F, 0x02, 0x03, 0x30,  # sky high: black, indigo, violet, stars
    0x0F, 0x03, 0x04, 0x30,  # sky low: violet, plum
    0x0F, 0x04, 0x25, 0x28,  # sun: plum sky, pink, yellow
    0x0F, 0x02, 0x24, 0x2C,  # floor: magenta grid, cyan horizon
    0x0F, 0x14, 0x2C, 0x3C,  # object: magenta, cyan, pale cyan
] + [0x0F] * 12

PASTEL = [
    0x32, 0x33, 0x34, 0x30,  # sky high: periwinkle, lavender, pink
    0x32, 0x34, 0x35, 0x30,  # sky low: pink, rose
    0x32, 0x35, 0x26, 0x38,  # sun: rose sky, salmon, pale yellow
    0x32, 0x22, 0x22, 0x30,  # floor: periwinkle grid, white horizon
    0x32, 0x13, 0x25, 0x3C,  # object: purple, pink, pale cyan
] + [0x32] * 12

THEMES = [NEON, PASTEL]


def write_palettes(themes: List[List[int]]) -> bytes:
    return bytes(b for t in themes for b in t)
