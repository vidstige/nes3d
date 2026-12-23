"""Writes a nametable: 960 tile numbers, then 64 attribute bytes.

An attribute byte covers 32x32 pixels, two bits per 16x16 block:
top left, top right, bottom left, bottom right from the low bits up.
"""
from __future__ import annotations
import numpy as np
from nametable import Nametable


def attribute(p: np.ndarray, by: int, bx: int) -> int:
    rows, cols = p.shape
    def at(r, c):
        return int(p[r, c]) if r < rows and c < cols else 0
    return (at(2 * by, 2 * bx) | at(2 * by, 2 * bx + 1) << 2
            | at(2 * by + 1, 2 * bx) << 4 | at(2 * by + 1, 2 * bx + 1) << 6)


def write_nametable(nt: Nametable, base: int) -> bytes:
    names = bytes((base + nt.names).ravel().tolist())
    attributes = bytes(attribute(nt.palettes, by, bx)
                       for by in range(8) for bx in range(8))
    return names + attributes
