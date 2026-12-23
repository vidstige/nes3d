"""Rotation matrices."""
from __future__ import annotations
import numpy as np


def rotation(axis, angle: float) -> np.ndarray:
    """Right-handed rotation by angle around axis (Rodrigues)."""
    x, y, z = np.asarray(axis, float) / np.linalg.norm(axis)
    k = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
    return np.eye(3) + np.sin(angle) * k + (1 - np.cos(angle)) * k @ k


def orbit(angle: float) -> np.ndarray:
    """World to view rotation for a camera at angle around the y axis,
    looking at the origin with y up. The view looks down -z."""
    return rotation([0, 1, 0], -angle)
