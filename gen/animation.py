"""Orbit animations built from a canonical subset of frames by mirroring.

The camera orbits the y axis. If the plane x = 0 is a mirror plane of
the model, the frame at angle -a is the frame at a flipped left-right.
Together with the period this makes frame k the flip of frame
(frames - k), so only the first half needs rendering. If y = 0 is a
mirror plane too, every frame is its own top-bottom mirror and only the
top half is rendered. Building frames this way makes the symmetry exact,
which the tile encoders then turn into flipped sprites.
"""
from __future__ import annotations
from typing import Callable, List, NamedTuple
import numpy as np
from raster import Image


class Orbit(NamedTuple):
    frames: int  # frames per period
    period: float  # radians the camera turns per period
    hmirror: bool  # x = 0 is a mirror plane of the model
    vmirror: bool  # y = 0 is a mirror plane of the model


def angle(orbit: Orbit, k: int) -> float:
    return orbit.period * k / orbit.frames


def vsymmetric(im: Image) -> Image:
    top = im[:len(im) // 2]
    return np.vstack([top, top[::-1]])


def frames(orbit: Orbit, render: Callable[[float], Image]) -> List[Image]:
    n = orbit.frames // 2 + 1 if orbit.hmirror else orbit.frames
    canonical = [render(angle(orbit, k)) for k in range(n)]
    if orbit.vmirror:
        canonical = [vsymmetric(im) for im in canonical]
    return [
        canonical[k] if k < n else canonical[orbit.frames - k][:, ::-1]
        for k in range(orbit.frames)
    ]
