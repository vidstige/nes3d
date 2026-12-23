import numpy as np
from animation import Orbit, frames


def fake_render(a: float) -> np.ndarray:
    return np.random.default_rng(int(a * 1000)).random((8, 8))


def test_second_half_mirrors_first_half_left_right():
    o = Orbit(frames=10, period=1.0, hmirror=True, vmirror=False)
    fs = frames(o, fake_render)
    assert all((fs[k] == fs[10 - k][:, ::-1]).all() for k in range(6, 10))


def test_vmirror_frames_are_their_own_top_bottom_mirror():
    o = Orbit(frames=4, period=1.0, hmirror=False, vmirror=True)
    assert all((f == f[::-1]).all() for f in frames(o, fake_render))


def test_without_mirrors_every_frame_is_rendered():
    o = Orbit(frames=4, period=1.0, hmirror=False, vmirror=False)
    fs = frames(o, fake_render)
    assert len({f.tobytes() for f in fs}) == 4
