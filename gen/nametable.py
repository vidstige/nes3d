"""Cuts a background into distinct 8x8 tiles and a 32x30 name grid.

Background tiles cannot be flipped, so only identical tiles merge.
"""
from __future__ import annotations
from typing import Dict, List, NamedTuple
import numpy as np
from background import Background


class Nametable(NamedTuple):
    tiles: List[np.ndarray]  # distinct (8, 8) tiles
    names: np.ndarray  # (30, 32) index into tiles
    palettes: np.ndarray  # (15, 16) palette per 16x16 block
    colors: List[int]  # the four background palettes


def nametable(bg: Background) -> Nametable:
    tiles: List[np.ndarray] = []
    index: Dict[bytes, int] = {}
    rows, cols = bg.pixels.shape[0] // 8, bg.pixels.shape[1] // 8
    names = np.zeros((rows, cols), int)
    for r in range(rows):
        for c in range(cols):
            t = bg.pixels[r * 8:(r + 1) * 8, c * 8:(c + 1) * 8]
            key = t.tobytes()
            if key not in index:
                index[key] = len(tiles)
                tiles.append(t)
            names[r, c] = index[key]
    return Nametable(tiles, names, bg.palettes, bg.colors)
