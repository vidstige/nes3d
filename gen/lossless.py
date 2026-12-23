"""Encodes a spinning icosahedron without loss.

Spinning around a 5-fold axis repeats every 72 degrees, and the mirror
planes through that axis make the second half of each period the
mirror image of the first. Usage: lossless.py OUT_DIR
"""
from __future__ import annotations
import os
import sys
import numpy as np
import dedup
from animation import Orbit, frames
from assets_io import write_assets
from mesh import Mesh, transformed, unit
from obj_io import load_obj
from raster import render
from rotation import orbit, rotation
from shades import quantize, thresholds

ORBIT = Orbit(frames=60, period=2 * np.pi / 5, hmirror=True, vmirror=False)


def five_fold_up(mesh: Mesh) -> Mesh:
    """Turns vertex 0, which lies in the plane x = 0, onto the y axis.
    That plane stays a mirror plane."""
    _, y, z = mesh.vertices[0]
    return transformed(mesh, rotation([1, 0, 0], -np.arctan2(z, y)))


def main(out_dir: str):
    path = os.path.join(os.path.dirname(__file__), 'icosaedron.obj')
    mesh = five_fold_up(unit(load_obj(path)))
    images = frames(ORBIT, lambda a: render(mesh, orbit(a), 64, 31))
    t = thresholds(images)
    tiles, placements = dedup.encode([quantize(im, t) for im in images])
    print('{} frames, {} tiles'.format(len(placements), len(tiles)))
    write_assets(out_dir, (tiles, placements), delay=1)


main(sys.argv[1])
