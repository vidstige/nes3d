"""Cuts 64x64 frames into a 4x8 grid of 8x16 sprite tiles and back.

A placement says which dictionary tile a grid cell shows and how it is
flipped, matching the NES sprite attributes.
"""
from __future__ import annotations
from typing import List, NamedTuple
import numpy as np
from shades import Levels

H, W = 16, 8
ROWS, COLS = 4, 8
Tile = np.ndarray  # (16, 8) uint8 levels
FLIPS = [(False, False), (True, False), (False, True), (True, True)]


class Placement(NamedTuple):
    tile: int
    hflip: bool
    vflip: bool


def flipped(t: Tile, h: bool, v: bool) -> Tile:
    return t[::-1 if v else 1, ::-1 if h else 1]


def cells(frame: Levels) -> List[Tile]:
    return [
        frame[r * H:(r + 1) * H, c * W:(c + 1) * W]
        for r in range(ROWS) for c in range(COLS)
    ]


def assemble(tiles: List[Tile], placements: List[Placement]) -> Levels:
    shown = [flipped(tiles[p.tile], p.hflip, p.vflip) for p in placements]
    return np.vstack([
        np.hstack(shown[r * COLS:(r + 1) * COLS]) for r in range(ROWS)
    ])
