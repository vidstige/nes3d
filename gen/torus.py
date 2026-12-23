"""Torus mesh around the z axis."""
from __future__ import annotations
import numpy as np
from mesh import Mesh


def torus(major: float, minor: float, n: int, m: int) -> Mesh:
    """n segments around the ring, m around the tube."""
    u = 2 * np.pi * np.arange(n) / n
    v = 2 * np.pi * np.arange(m) / m
    U, V = np.meshgrid(u, v, indexing='ij')
    rho = major + minor * np.cos(V)
    vertices = np.stack([
        rho * np.cos(U), rho * np.sin(U), minor * np.sin(V),
    ], axis=-1).reshape(-1, 3)
    i, j = np.meshgrid(np.arange(n), np.arange(m), indexing='ij')
    a = i * m + j
    b = (i + 1) % n * m + j
    c = (i + 1) % n * m + (j + 1) % m
    d = i * m + (j + 1) % m
    faces = np.concatenate([
        np.stack([a, b, c], -1).reshape(-1, 3),
        np.stack([a, c, d], -1).reshape(-1, 3),
    ])
    return Mesh(vertices, faces)
