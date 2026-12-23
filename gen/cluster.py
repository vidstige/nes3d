"""Lossy tile encoding: Lloyd iterations under a tile budget.

Error is squared luminance difference, summed over every sprite shown.
Starting from the distinct tiles of the lossless encoding, weighted by
how often each is shown, every iteration

1. assigns each distinct tile to the dictionary tile and flip closest
   to it, and
2. sets each dictionary pixel to the level whose luminance is nearest
   the weighted mean of the aligned tiles assigned to it. The error is
   a sum over pixels, so this minimizes each tile's error exactly.

Neither step increases the error, so it converges to a local optimum.
"""
from __future__ import annotations
from typing import List, NamedTuple
import numpy as np
import dedup
from dedup import Encoding
from shades import Levels
from tiles import FLIPS, Placement, Tile, flipped


class Assignment(NamedTuple):
    flip: np.ndarray  # index into FLIPS, per distinct tile
    tile: np.ndarray  # dictionary index, per distinct tile
    error: np.ndarray  # squared error, per distinct tile


def variants(tiles: List[Tile], lum: np.ndarray) -> np.ndarray:
    """(4, n, 128) luminance of every flip of every tile."""
    return np.array([
        [lum[flipped(t, h, v)].ravel() for t in tiles] for h, v in FLIPS
    ])


def assign(x: np.ndarray, v: np.ndarray) -> Assignment:
    """Closest flip and tile in variants v for each row of x."""
    d = (x * x).sum(1)[None, :, None] - 2 * x @ v.transpose(0, 2, 1) \
        + (v * v).sum(2)[:, None, :]
    d = d.transpose(1, 0, 2).reshape(len(x), -1)
    best = d.argmin(1)
    k = v.shape[1]
    return Assignment(best // k, best % k, np.maximum(d.min(1), 0))


def kmeanspp(x4: np.ndarray, weights: np.ndarray, k: int,
         rng: np.random.Generator) -> List[int]:
    """k-means++ over the distinct tiles, distances allowing flips."""
    chosen = [int(weights.argmax())]
    d = np.full(len(weights), np.inf)
    for _ in range(k - 1):
        d = np.minimum(d, assign(x4[0], x4[:, chosen[-1:]]).error)
        p = weights * d
        chosen.append(int(rng.choice(len(p), p=p / p.sum())))
    return chosen


def mean_tile(tiles: List[Tile], weights: np.ndarray, members: np.ndarray,
              flips: np.ndarray, lum: np.ndarray) -> Tile:
    aligned = np.array([
        lum[flipped(tiles[u], *FLIPS[f])] for u, f in zip(members, flips)
    ])
    w = weights[members]
    mean = np.tensordot(w, aligned, axes=1) / w.sum()
    return np.abs(mean[..., None] - lum).argmin(-1).astype(np.uint8)


def update(tiles: List[Tile], weights: np.ndarray, a: Assignment,
           k: int, lum: np.ndarray) -> List[Tile]:
    """Best dictionary for assignment a. An empty entry takes the tile
    with the largest weighted error."""
    worst = list(np.argsort(weights * a.error))
    dictionary = []
    for i in range(k):
        m = np.flatnonzero(a.tile == i)
        f = a.flip[m]
        if len(m) == 0:
            m, f = np.array([worst.pop()]), np.zeros(1, int)
        dictionary.append(mean_tile(tiles, weights, m, f, lum))
    return dictionary


def lloyd(tiles: List[Tile], weights: np.ndarray, k: int, lum: np.ndarray,
          iterations: int, rng: np.random.Generator):
    """Returns the dictionary, assignment and total error per iteration."""
    x4 = variants(tiles, lum)
    dictionary = [tiles[i] for i in kmeanspp(x4, weights, k, rng)]
    errors = []
    a = assign(x4[0], variants(dictionary, lum))
    for _ in range(iterations):
        errors.append(float(weights @ a.error))
        dictionary = update(tiles, weights, a, k, lum)
        b = assign(x4[0], variants(dictionary, lum))
        done = np.array_equal(a.tile, b.tile) and np.array_equal(a.flip, b.flip)
        a = b
        if done:
            break
    errors.append(float(weights @ a.error))
    return dictionary, a, errors


def compose(p: Placement, a: Assignment) -> Placement:
    """p shows distinct tile p.tile, which a maps to a flipped dictionary
    tile. Flips commute, so the two combine by xor."""
    h, v = FLIPS[a.flip[p.tile]]
    return Placement(int(a.tile[p.tile]), p.hflip ^ h, p.vflip ^ v)


def encode(frames: List[Levels], budget: int, lum: np.ndarray,
           iterations: int = 100, seed: int = 0) -> Encoding:
    """lum maps the four levels to luminance."""
    tiles, placements = dedup.encode(frames)
    if len(tiles) <= budget:
        return tiles, placements
    weights = np.bincount([p.tile for f in placements for p in f]).astype(float)
    rng = np.random.default_rng(seed)
    dictionary, a, _ = lloyd(tiles, weights, budget, lum, iterations, rng)
    return dictionary, [[compose(p, a) for p in f] for f in placements]
