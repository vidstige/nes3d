import numpy as np
from background import background, squares
from nametable import nametable
from palette import PALETTE


def displayed(bg) -> np.ndarray:
    """The palette byte each background pixel shows."""
    pal = np.kron(bg.palettes, np.ones((16, 16), int))
    return np.array(PALETTE)[4 * pal + bg.pixels]


def test_names_reassemble_background():
    bg = background()
    nt = nametable(bg)
    tiles = np.array(nt.tiles)[nt.names]
    assert (tiles.transpose(0, 2, 1, 3).reshape(240, 256) == bg.pixels).all()


def test_swapped_palettes_show_the_checkerboard():
    gray = np.array(PALETTE[1:3])
    assert (displayed(background()) == gray[squares()]).all()


def test_swapping_grays_saves_tiles():
    sq = squares()
    plain = {sq[r:r + 8, c:c + 8].tobytes()
             for r in range(0, 240, 8) for c in range(0, 256, 8)}
    assert len(nametable(background()).tiles) < len(plain)


def test_backdrop_survives_sprite_palette_mirror():
    # $3F10 mirrors $3F00, so writing the sprite palettes rewrites it
    assert PALETTE[16] == PALETTE[0]
