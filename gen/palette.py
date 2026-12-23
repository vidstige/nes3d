"""The 32 palette bytes: a background's four palettes, then the
sprites'. The object is a cyan ramp that stands out from gray."""
from __future__ import annotations
from typing import List
from background import BACKDROP

OBJECT = [BACKDROP, 0x1C, 0x2C, 0x3C]  # teal, cyan, pale cyan


def write_palette(background: List[int]) -> bytes:
    return bytes(background + OBJECT + [BACKDROP] * 12)
