import numpy as np
from background import FLOOR, HORIZON, SUN, background
from nametable import nametable
from themes import THEMES


def colors(theme, bg) -> np.ndarray:
    """NES color of every pixel."""
    blocks = np.kron(bg.palettes, np.ones((16, 16), int))
    return np.array(theme)[blocks * 4 + bg.pixels]


def test_names_reassemble_background():
    bg = background()
    nt = nametable(bg)
    tiles = np.array(nt.tiles)[nt.names]
    assert (tiles.transpose(0, 2, 1, 3).reshape(240, 256) == bg.pixels).all()


def test_sky_keeps_its_color_across_the_sun_blocks():
    bg = background()
    rows, cols = np.nonzero(bg.palettes == SUN)
    y = rows.min() * 16 + 2  # above the sun, inside its blocks
    for theme in THEMES:
        c = colors(theme, bg)
        assert c[y, cols.min() * 16] == c[y, cols.min() * 16 - 1]


def test_floor_starts_at_horizon():
    bg = background()
    assert (bg.palettes[HORIZON // 16:] == FLOOR).all()


def test_backdrop_survives_sprite_palette_mirror():
    # $3F10 mirrors $3F00, so writing the sprite palettes rewrites it
    assert all(t[16] == t[0] for t in THEMES)
