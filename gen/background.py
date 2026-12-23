"""Static synthwave background: dithered sky, striped sun, neon grid.

Pixels are color indices 0..3 into the palette their 16x16 block
picks. Every distinct 8x8 tile costs a slot the sprites could have
used, so shapes follow the tile grid where they can: the sky changes
only per tile row, grid lines start at the vanishing point on a tile
corner and so repeat every tile row, and the sun is the only curve.
"""
from __future__ import annotations
from typing import NamedTuple
import numpy as np

H, W = 240, 256
HORIZON = 160  # on an attribute row boundary
SUN_RADIUS = 64  # its bounds then fall on attribute blocks
SKY_HIGH, SKY_LOW, SUN, FLOOR = range(4)  # palettes
BAYER = np.array([[0, 2], [3, 1]]) / 4

# (palette, color, dither color, dither density) per tile row
SKY = [
    (SKY_HIGH, 0, 1, 0), (SKY_HIGH, 0, 1, .25),
    (SKY_HIGH, 0, 1, .5), (SKY_HIGH, 0, 1, .75),
    (SKY_HIGH, 1, 2, 0), (SKY_HIGH, 1, 2, .25),
    (SKY_HIGH, 1, 2, .5), (SKY_HIGH, 1, 2, .75),
    (SKY_HIGH, 2, 2, 0), (SKY_HIGH, 2, 2, 0),
    (SKY_LOW, 1, 2, .5), (SKY_LOW, 1, 2, .75),
] + [(SKY_LOW, 2, 2, 0)] * 8

# sun: dither density of color 2 over color 3 per tile row from the top
SUN_ROWS = {12: 0, 13: 0, 14: .25, 15: .5, 16: .75, 17: 1, 18: 1, 19: 1}
SUN_GAPS = [(132, 134), (140, 143), (148, 152), (156, 160)]
GRID_SLOPES = [0, 1, 2]  # pixels sideways per pixel down
GRID_ROWS = [164, 168, 176, 192, 224]  # doubling distance from the horizon
# (tile column, tile row, star), on solid sky only so the tiles repeat
STARS = [
    (3, 4, 'sparkle'), (11, 4, 'dot'), (19, 4, 'plus'), (28, 4, 'dot'),
    (6, 8, 'dot'), (14, 8, 'plus'), (23, 9, 'sparkle'), (30, 8, 'dot'),
    (1, 12, 'dot'), (5, 15, 'plus'), (26, 13, 'dot'), (29, 16, 'plus'),
    (2, 18, 'dot'), (25, 18, 'dot'),
]
STAR_SHAPES = {
    'dot': [(4, 4)],
    'plus': [(4, 4), (3, 4), (5, 4), (4, 3), (4, 5)],
    'sparkle': [(4, 4), (3, 4), (5, 4), (4, 3), (4, 5),
                (2, 4), (6, 4), (4, 2), (4, 6)],
}


class Background(NamedTuple):
    pixels: np.ndarray  # (240, 256) uint8 color index
    palettes: np.ndarray  # (15, 16) palette per 16x16 block


def dither(h: int, w: int, a: int, b: int, density: float) -> np.ndarray:
    t = np.tile(BAYER, (h // 2, w // 2))
    return np.where(t < density, b, a).astype(np.uint8)


def sky(px: np.ndarray, pal: np.ndarray):
    for r, (p, a, b, d) in enumerate(SKY):
        px[r * 8:(r + 1) * 8] = dither(8, W, a, b, d)
        pal[r // 2] = p
    for c, r, star in STARS:
        for dx, dy in STAR_SHAPES[star]:
            px[r * 8 + dy, c * 8 + dx] = 3


def sun(px: np.ndarray, pal: np.ndarray):
    y, x = np.mgrid[:HORIZON, :W] + 0.5
    inside = (x - W / 2) ** 2 + (y - HORIZON) ** 2 < SUN_RADIUS ** 2
    color = np.full((HORIZON, W), 1, np.uint8)
    for r, d in SUN_ROWS.items():
        color[r * 8:(r + 1) * 8] = dither(8, W, 3, 2, d)
    for y0, y1 in SUN_GAPS:
        color[y0:y1] = 1
    blocks = slice((HORIZON - SUN_RADIUS) // 16, HORIZON // 16)
    cols = slice((W // 2 - SUN_RADIUS) // 16, (W // 2 + SUN_RADIUS + 15) // 16)
    pal[blocks, cols] = SUN
    region = px[blocks.start * 16:HORIZON, cols.start * 16:cols.stop * 16]
    region[:] = 1  # the sky color behind the sun
    px[:HORIZON][inside] = color[inside]


def grid(px: np.ndarray, pal: np.ndarray):
    floor = px[HORIZON:]
    floor[:] = 0
    pal[HORIZON // 16:] = FLOOR
    for dy in range(H - HORIZON):
        for k in GRID_SLOPES:
            x0 = W // 2 + int(k * dy)
            x1 = W // 2 + int(k * (dy + 1))
            right = np.arange(x0, max(x1, x0 + 1))
            right = right[right < W]
            floor[dy, right] = 2
            floor[dy, W - 1 - right] = 2
    for y in GRID_ROWS:
        px[y] = 2
    px[HORIZON] = 3


def background() -> Background:
    px = np.zeros((H, W), np.uint8)
    pal = np.zeros((H // 16, W // 16), np.uint8)
    sky(px, pal)
    sun(px, pal)
    grid(px, pal)
    return Background(px, pal)
