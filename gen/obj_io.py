"""Reads Wavefront OBJ files: vertices and triangular faces only."""
from __future__ import annotations
import numpy as np
from mesh import Mesh


def load_obj(path: str) -> Mesh:
    vertices, faces = [], []
    with open(path) as f:
        for line in f:
            parts = line.split()
            if parts[:1] == ['v']:
                vertices.append([float(x) for x in parts[1:4]])
            if parts[:1] == ['f']:
                faces.append([int(x.split('/')[0]) - 1 for x in parts[1:4]])
    return Mesh(np.array(vertices), np.array(faces))
