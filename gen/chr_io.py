"""Writes sprite and background tiles as the two NES pattern tables.

In 8x16 sprite mode, bit 0 of a sprite's tile number picks the
pattern table and the rest a pair of 8x8 tiles. Sprite tiles fill the
first table, then the second, whose last slots hold the background's
8x8 tiles.
"""
from __future__ import annotations
from typing import List, Tuple
import numpy as np
from tiles import Tile

SLOTS = 256  # 8x8 tiles per pattern table


def sprite_budget(background_tiles: int) -> int:
    return SLOTS // 2 + (SLOTS - background_tiles) // 2


def tile_number(i: int) -> int:
    half = SLOTS // 2
    return 2 * i if i < half else 2 * (i - half) + 1


def background_base(background_tiles: int) -> int:
    """Slot of the first background tile in the second table."""
    return SLOTS - background_tiles


def tile8(t: np.ndarray) -> bytes:
    """One 8x8 tile: eight bytes of low bits, then eight of high bits."""
    return np.packbits(t & 1, axis=1).tobytes() + \
        np.packbits(t >> 1, axis=1).tobytes()


def sprite_tiles(tiles: List[Tile]) -> bytes:
    return b''.join(tile8(t[:8]) + tile8(t[8:]) for t in tiles)


def write_chr(sprites: List[Tile],
              background: List[np.ndarray]) -> Tuple[bytes, bytes]:
    if len(sprites) > sprite_budget(len(background)):
        raise ValueError('{} sprite tiles, {} fit beside {} background'
                         .format(len(sprites), sprite_budget(len(background)),
                                 len(background)))
    half = SLOTS // 2
    first = sprite_tiles(sprites[:half])
    second = sprite_tiles(sprites[half:])
    padding = bytes(16 * background_base(len(background)) - len(second))
    return first, second + padding + b''.join(map(tile8, background))
