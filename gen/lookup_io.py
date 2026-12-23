"""Writes per frame sprite tables and the constants nes3d.asm includes.

Each frame is 64 bytes: a tile number and an attribute byte for each of
the 32 sprites, row by row.
"""
from __future__ import annotations
from typing import List
from chr_io import tile_number
from tiles import Placement


def attributes(p: Placement) -> int:
    return p.vflip << 7 | p.hflip << 6


def write_lookup(frames: List[List[Placement]]) -> bytes:
    return bytes(b for f in frames for p in f
                 for b in (tile_number(p.tile), attributes(p)))


def write_inc(frames: int, delay: int, themes: int) -> str:
    return 'FRAMES = {}\nFRAME_DELAY = {}\nTHEMES = {}\n'.format(
        frames, delay, themes)
