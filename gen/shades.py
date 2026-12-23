"""Quantizes shaded images to the four sprite levels.

Level 0 is transparent and marks the background. Levels 1 to 3 are the
sprite colors, darkest first, with thresholds placed so that each level
covers about the same area over the whole animation. Dithering mixes
neighboring levels near a threshold, so a face fades from one level to
the next as it turns instead of jumping.
"""
from __future__ import annotations
from typing import List
import numpy as np
from raster import Image

Levels = np.ndarray  # (h, w) uint8 in 0..3
BAYER = np.array([[0, 2], [3, 1]]) / 4 + 1 / 8  # 2x2 ordered dither


def thresholds(images: List[Image], n: int = 3) -> np.ndarray:
    covered = np.concatenate([im[im > 0] for im in images])
    return np.quantile(covered, np.arange(1, n) / n)


def quantize(im: Image, t: np.ndarray) -> Levels:
    return np.where(im > 0, 1 + np.searchsorted(t, im), 0).astype(np.uint8)


def dither(im: Image, t: np.ndarray, band: float) -> Levels:
    """Like quantize, but within band / 2 of a threshold the 2x2 pattern
    mixes the two levels in proportion to how far past it the shade is."""
    h, w = im.shape
    pattern = np.tile(BAYER, (h // 2, w // 2))
    past = sum(np.clip((im - x) / band + 0.5, 0, 1) > pattern for x in t)
    return np.where(im > 0, 1 + past, 0).astype(np.uint8)
