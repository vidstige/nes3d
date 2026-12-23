"""Lossless tile encoding: identical tiles, up to flips, share an entry."""
from __future__ import annotations
from typing import Dict, List, Tuple
from shades import Levels
from tiles import FLIPS, Placement, Tile, cells, flipped

Encoding = Tuple[List[Tile], List[List[Placement]]]


def place(t: Tile, tiles: List[Tile], index: Dict[bytes, int]) -> Placement:
    for h, v in FLIPS:
        i = index.get(flipped(t, h, v).tobytes())
        if i is not None:
            return Placement(i, h, v)
    index[t.tobytes()] = len(tiles)
    tiles.append(t)
    return Placement(len(tiles) - 1, False, False)


def encode(frames: List[Levels]) -> Encoding:
    tiles: List[Tile] = []
    index: Dict[bytes, int] = {}
    placements = [[place(t, tiles, index) for t in cells(f)] for f in frames]
    return tiles, placements
