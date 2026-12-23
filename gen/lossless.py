"""Encodes a spinning icosahedron without loss.

Spinning around a 5-fold axis repeats every 72 degrees, and the mirror
planes through that axis make the second half of each period the
mirror image of the first. Shades are dithered before mirroring, so
mirrored frames stay exact flips. Uses as many frames per period as fit
beside the studio background's tiles. Usage: lossless.py OUT_DIR
"""
from __future__ import annotations
import os
import sys
import numpy as np
import dedup
from animation import Orbit, frames
from assets_io import write_assets
from chr_io import sprite_budget
from dedup import Encoding
from mesh import Mesh, transformed, unit
from nametable import nametable
from obj_io import load_obj
from raster import render
from rotation import orbit, rotation
from shades import dither, thresholds
from studio import studio

MAX_FRAMES = 60
BAND = 0.04  # shade range around each threshold that is dithered


def five_fold_up(mesh: Mesh) -> Mesh:
    """Turns vertex 0, which lies in the plane x = 0, onto the y axis.
    That plane stays a mirror plane."""
    _, y, z = mesh.vertices[0]
    return transformed(mesh, rotation([1, 0, 0], -np.arctan2(z, y)))


def encode(mesh: Mesh, n: int) -> Encoding:
    o = Orbit(frames=n, period=2 * np.pi / 5, hmirror=True, vmirror=False)
    shade = lambda a: render(mesh, orbit(a), 64, 31)
    t = thresholds(frames(o, shade))
    return dedup.encode(frames(o, lambda a: dither(shade(a), t, BAND)))


def main(out_dir: str):
    path = os.path.join(os.path.dirname(__file__), 'icosaedron.obj')
    mesh = five_fold_up(unit(load_obj(path)))
    nt = nametable(studio())
    budget = sprite_budget(len(nt.tiles))
    encodings = (encode(mesh, n) for n in range(MAX_FRAMES, 0, -2))
    tiles, placements = next(e for e in encodings if len(e[0]) <= budget)
    print('{} frames, {} tiles, {} background tiles'.format(
        len(placements), len(tiles), len(nt.tiles)))
    write_assets(out_dir, (tiles, placements), nt, delay=1)


main(sys.argv[1])
