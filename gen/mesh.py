"""Triangle meshes: transforms and face normals."""
from __future__ import annotations
from typing import NamedTuple
import numpy as np


class Mesh(NamedTuple):
    vertices: np.ndarray  # (n, 3) float
    faces: np.ndarray  # (m, 3) int, counter-clockwise seen from outside


def face_normals(mesh: Mesh) -> np.ndarray:
    a, b, c = (mesh.vertices[mesh.faces[:, i]] for i in range(3))
    n = np.cross(b - a, c - a)
    return n / np.linalg.norm(n, axis=1, keepdims=True)


def transformed(mesh: Mesh, m: np.ndarray) -> Mesh:
    return Mesh(mesh.vertices @ m.T, mesh.faces)


def unit(mesh: Mesh) -> Mesh:
    """Scales the mesh to circumradius one around the origin."""
    r = np.linalg.norm(mesh.vertices, axis=1).max()
    return Mesh(mesh.vertices / r, mesh.faces)
