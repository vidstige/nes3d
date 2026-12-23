import numpy as np
import pytest
from background import BACKDROP
from nametable import nametable
from ripple import ripple, squares
from studio import studio


def displayed(bg) -> np.ndarray:
    """The palette byte each background pixel shows."""
    pal = np.kron(bg.palettes, np.ones((16, 16), int))
    return np.array(bg.colors)[4 * pal + bg.pixels]


@pytest.mark.parametrize('make', [studio, ripple])
def test_names_reassemble_background(make):
    bg = make()
    nt = nametable(bg)
    tiles = np.array(nt.tiles)[nt.names]
    assert (tiles.transpose(0, 2, 1, 3).reshape(240, 256) == bg.pixels).all()


@pytest.mark.parametrize('make', [studio, ripple])
def test_every_palette_starts_with_backdrop(make):
    # $3F10 mirrors $3F00 and color 0 of each palette shows the backdrop
    assert make().colors[::4] == [BACKDROP] * 4


def test_studio_tile_rows_repeat_one_tile():
    nt = nametable(studio())
    assert (nt.names == nt.names[:, :1]).all()


def test_ripple_swapped_palettes_show_the_checkerboard():
    bg = ripple()
    assert (displayed(bg) == np.array(bg.colors[1:3])[squares()]).all()


def test_ripple_swapping_grays_saves_tiles():
    sq = squares()
    plain = {sq[r:r + 8, c:c + 8].tobytes()
             for r in range(0, 240, 8) for c in range(0, 256, 8)}
    assert len(nametable(ripple()).tiles) < len(plain)
