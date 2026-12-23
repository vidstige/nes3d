import numpy as np
from background import background
from nametable import nametable
from palette import PALETTE


def test_names_reassemble_background():
    bg = background()
    nt = nametable(bg)
    tiles = np.array(nt.tiles)[nt.names]
    assert (tiles.transpose(0, 2, 1, 3).reshape(240, 256) == bg.pixels).all()


def test_each_tile_row_repeats_one_tile():
    nt = nametable(background())
    assert (nt.names == nt.names[:, :1]).all()


def test_backdrop_survives_sprite_palette_mirror():
    # $3F10 mirrors $3F00, so writing the sprite palettes rewrites it
    assert PALETTE[16] == PALETTE[0]
