"""Static rippled checkerboard in two grays.

A checkerboard seen through a sine warp: columns sway with height and
rows with width, like rippled cloth. Each 16x16 attribute block may
swap the two grays through its palette, so a block and its inverse
share tiles; blocks pick whichever orientation adds fewer new tiles.
"""
from __future__ import annotations
from typing import NamedTuple
import numpy as np

H, W = 240, 256
BLOCK = 16  # attribute block, one palette each
CELL = 32  # checker square
PERIOD = 128  # ripple wavelength
AMPLITUDE = 8


class Background(NamedTuple):
    pixels: np.ndarray  # (240, 256) uint8 color index
    palettes: np.ndarray  # (15, 16) palette per 16x16 block


def squares() -> np.ndarray:
    """Which of the two grays each pixel shows, 0 or 1."""
    y, x = np.mgrid[0:H, 0:W] + 0.5
    k = 2 * np.pi / PERIOD
    u = (x + AMPLITUDE * np.sin(k * y)) // CELL
    v = (y + AMPLITUDE * np.sin(k * x)) // CELL
    return ((u + v) % 2).astype(np.uint8)


def block_tiles(block: np.ndarray) -> set[bytes]:
    return {block[i:i + 8, j:j + 8].tobytes()
            for i in (0, 8) for j in (0, 8)}


def orientations(sq: np.ndarray) -> np.ndarray:
    """Per block, 1 where swapping the grays adds fewer new tiles."""
    swap = np.zeros((H // BLOCK, W // BLOCK), np.uint8)
    seen: set[bytes] = set()
    for r, c in np.ndindex(swap.shape):
        b = sq[r * BLOCK:(r + 1) * BLOCK, c * BLOCK:(c + 1) * BLOCK]
        swap[r, c] = len(block_tiles(1 - b) - seen) < len(block_tiles(b) - seen)
        seen |= block_tiles(b ^ swap[r, c])
    return swap


def background() -> Background:
    """Color 1 is the first gray in palette 0 and the second in 1."""
    sq = squares()
    swap = orientations(sq)
    per_pixel = np.kron(swap, np.ones((BLOCK, BLOCK), np.uint8))
    return Background(1 + (sq ^ per_pixel), swap)
