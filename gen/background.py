"""Static studio sweep: a seamless wall to floor backdrop in grays.

Light is a function of height only: the wall brightens from the dark
top toward the object, the floor is lit just in front of it and falls
off toward the viewer. Each pixel row orders dithers between the two
nearest gray levels, so every tile row is one tile repeated and the
whole screen costs at most one tile per tile row.
"""
from __future__ import annotations
from typing import NamedTuple
import numpy as np

H, W = 240, 256
BAYER = np.array([
    [0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5],
]) / 16
# (height, light) knots of the profile; light is in gray levels 0..3
PROFILE = [
    (0, 0.0), (32, 0.0), (128, 0.625), (168, 0.625), (184, 1.0),
    (200, 1.0), (240, 0.25),
]


class Background(NamedTuple):
    pixels: np.ndarray  # (240, 256) uint8 color index
    palettes: np.ndarray  # (15, 16) palette per 16x16 block


def light() -> np.ndarray:
    """Light per pixel row, quantized to the 16 dither steps."""
    y, level = zip(*PROFILE)
    return np.round(np.interp(np.arange(H) + 0.5, y, level) * 16) / 16


def background() -> Background:
    l = light()[:, None]
    t = np.tile(BAYER, (H // 4, W // 4))
    px = (np.floor(l) + (l - np.floor(l) > t)).astype(np.uint8)
    return Background(px, np.zeros((H // 16, W // 16), np.uint8))
