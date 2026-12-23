"""Flat shaded orthographic rasterizer with a depth buffer.

The light sits at the camera, so a face's shade is the z component of
its view space normal. Pixels are sampled at their centers and the
view space origin maps to the image center, which keeps the raster of
a mirror symmetric scene mirror symmetric up to rounding.
"""
from __future__ import annotations
import numpy as np
from mesh import Mesh, face_normals

Image = np.ndarray  # (h, w) float: 0 is background, else shade in (0, 1]


def edge(ax, ay, bx, by, px, py):
    return (bx - ax) * (py - ay) - (by - ay) * (px - ax)


def render(mesh: Mesh, view: np.ndarray, size: int, scale: float) -> Image:
    """scale is pixels per view space unit."""
    v = mesh.vertices @ view.T
    normals = face_normals(mesh) @ view.T
    # pixel (row, col) center in view space
    x = (np.arange(size) + 0.5 - size / 2) / scale
    y = (size / 2 - np.arange(size) - 0.5) / scale
    shade = np.zeros((size, size))
    depth = np.full((size, size), -np.inf)
    for face, n in zip(mesh.faces, normals):
        (ax, ay, az), (bx, by, bz), (cx, cy, cz) = v[face]
        c0 = max(int(np.floor(min(ax, bx, cx) * scale + size / 2)), 0)
        c1 = min(int(np.ceil(max(ax, bx, cx) * scale + size / 2)), size)
        r0 = max(int(np.floor(size / 2 - max(ay, by, cy) * scale)), 0)
        r1 = min(int(np.ceil(size / 2 - min(ay, by, cy) * scale)), size)
        px, py = np.meshgrid(x[c0:c1], y[r0:r1])
        area = edge(ax, ay, bx, by, cx, cy)
        if area <= 0:  # edge on, despite rounding
            continue
        w0 = edge(bx, by, cx, cy, px, py) / area
        w1 = edge(cx, cy, ax, ay, px, py) / area
        w2 = edge(ax, ay, bx, by, px, py) / area
        z = w0 * az + w1 * bz + w2 * cz
        d = depth[r0:r1, c0:c1]
        hit = (w0 >= 0) & (w1 >= 0) & (w2 >= 0) & (z > d)
        d[hit] = z[hit]
        shade[r0:r1, c0:c1][hit] = n[2]
    return shade
