"""Encodes a spinning torus with at most 256 tiles.

The torus axis is tilted toward the camera within the plane x = 0,
which keeps that plane a mirror plane, so the second half of the turn
mirrors the first. Usage: lossy.py OUT_DIR
"""
from __future__ import annotations
import sys
import numpy as np
import cluster
from animation import Orbit, frames
from assets_io import write_assets
from mesh import transformed, unit
from raster import render
from rotation import orbit, rotation
from shades import quantize, thresholds
from tiles import assemble
from torus import torus

ORBIT = Orbit(frames=96, period=2 * np.pi, hmirror=True, vmirror=False)
TILT = np.radians(30)
# Luminance of the levels: transparent shows the light background.
LUMINANCE = np.array([1.0, 0.25, 0.5, 0.75])


def main(out_dir: str):
    mesh = unit(torus(1, 0.4, 32, 16))
    mesh = transformed(mesh, rotation([1, 0, 0], TILT))
    images = frames(ORBIT, lambda a: render(mesh, orbit(a), 64, 31))
    t = thresholds(images)
    levels = [quantize(im, t) for im in images]
    tiles, placements = cluster.encode(levels, 256, LUMINANCE)
    wrong = np.mean([assemble(tiles, p) != f
                     for p, f in zip(placements, levels)])
    print('{} frames, {} tiles, {:.2%} pixels off'.format(
        len(placements), len(tiles), wrong))
    write_assets(out_dir, (tiles, placements), delay=1)


main(sys.argv[1])
