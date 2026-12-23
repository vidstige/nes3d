"""Quantizes shaded images to the four sprite levels.

Level 0 is transparent and marks the background. Levels 1 to 3 are the
sprite colors, darkest first, with thresholds placed so that each level
covers about the same area over the whole animation.
"""
from __future__ import annotations
from typing import List
import numpy as np
from raster import Image

Levels = np.ndarray  # (h, w) uint8 in 0..3


def thresholds(images: List[Image], n: int = 3) -> np.ndarray:
    covered = np.concatenate([im[im > 0] for im in images])
    return np.quantile(covered, np.arange(1, n) / n)


def quantize(im: Image, t: np.ndarray) -> Levels:
    return np.where(im > 0, 1 + np.searchsorted(t, im), 0).astype(np.uint8)
