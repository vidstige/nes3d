"""Writes 8x16 tiles as the two NES pattern tables.

In 8x16 sprite mode, bit 0 of the tile number picks the pattern table
and the rest the pair of 8x8 tiles, so tile i lives in table i & 1 at
pair i >> 1 and the sprite tile number is simply i.
"""
from __future__ import annotations
from typing import List, Tuple
import numpy as np
from tiles import Tile


def tile8(t: np.ndarray) -> bytes:
    """One 8x8 tile: eight bytes of low bits, then eight of high bits."""
    return np.packbits(t & 1, axis=1).tobytes() + \
        np.packbits(t >> 1, axis=1).tobytes()


def pattern_table(tiles: List[Tile]) -> bytes:
    return b''.join(tile8(t[:8]) + tile8(t[8:]) for t in tiles)


def write_chr(tiles: List[Tile]) -> Tuple[bytes, bytes]:
    if len(tiles) > 256:
        raise ValueError('{} tiles, at most 256 fit'.format(len(tiles)))
    return pattern_table(tiles[0::2]), pattern_table(tiles[1::2])
