"""Encodes a spinning icosahedron without loss.

Spinning around a 5-fold axis repeats every 72 degrees, and the mirror
planes through that axis make the second half of each period the
mirror image of the first. Uses as many frames per period as fit
beside the background's tiles. Usage: lossless.py OUT_DIR
"""
from __future__ import annotations
import os
import sys
import numpy as np
import dedup
from animation import Orbit, frames
from assets_io import write_assets
from background import background
from chr_io import sprite_budget
from dedup import Encoding
from mesh import Mesh, transformed, unit
from nametable import nametable
from obj_io import load_obj
from raster import render
from rotation import orbit, rotation
from shades import quantize, thresholds

MAX_FRAMES = 60


def five_fold_up(mesh: Mesh) -> Mesh:
    """Turns vertex 0, which lies in the plane x = 0, onto the y axis.
    That plane stays a mirror plane."""
    _, y, z = mesh.vertices[0]
    return transformed(mesh, rotation([1, 0, 0], -np.arctan2(z, y)))


def encode(mesh: Mesh, n: int) -> Encoding:
    o = Orbit(frames=n, period=2 * np.pi / 5, hmirror=True, vmirror=False)
    images = frames(o, lambda a: render(mesh, orbit(a), 64, 31))
    t = thresholds(images)
    return dedup.encode([quantize(im, t) for im in images])


def main(out_dir: str):
    path = os.path.join(os.path.dirname(__file__), 'icosaedron.obj')
    mesh = five_fold_up(unit(load_obj(path)))
    nt = nametable(background())
    budget = sprite_budget(len(nt.tiles))
    encodings = (encode(mesh, n) for n in range(MAX_FRAMES, 0, -2))
    tiles, placements = next(e for e in encodings if len(e[0]) <= budget)
    print('{} frames, {} tiles, {} background tiles'.format(
        len(placements), len(tiles), len(nt.tiles)))
    write_assets(out_dir, (tiles, placements), nt, delay=1)


main(sys.argv[1])
