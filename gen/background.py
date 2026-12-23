"""A static background: color indices, which palette each 16x16 block
uses, and the four background palettes themselves."""
from __future__ import annotations
from typing import List, NamedTuple
import numpy as np

H, W = 240, 256
BLOCK = 16  # attribute block, one palette each
BACKDROP = 0x0F  # color 0 of every palette


class Background(NamedTuple):
    pixels: np.ndarray  # (240, 256) uint8 color index
    palettes: np.ndarray  # (15, 16) palette per 16x16 block
    colors: List[int]  # 16 bytes: four palettes of four colors
