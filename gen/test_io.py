import numpy as np
from chr_io import write_chr
from lookup_io import attributes, write_lookup
from tiles import Placement


def tile(value: int) -> np.ndarray:
    t = np.zeros((16, 8), np.uint8)
    t[0, 0] = value
    return t


def test_top_left_pixel_sets_high_bit_of_each_plane():
    low, _ = write_chr([tile(3)])
    assert low[0] == 0x80 and low[8] == 0x80
    assert not any(low[1:8]) and not any(low[9:])


def test_odd_tiles_go_to_second_pattern_table():
    low, high = write_chr([tile(1), tile(2)])
    assert low[0] == 0x80 and low[8] == 0
    assert high[0] == 0 and high[8] == 0x80


def test_tile_halves_are_consecutive_8x8_tiles():
    t = np.zeros((16, 8), np.uint8)
    t[8, 0] = 1
    low, _ = write_chr([t])
    assert low[16] == 0x80 and not any(low[:16])


def test_vertical_flip_is_bit_7_and_horizontal_bit_6():
    assert attributes(Placement(0, False, True)) == 0x80
    assert attributes(Placement(0, True, False)) == 0x40


def test_lookup_interleaves_tile_and_attributes():
    frame = [Placement(5, True, True)] * 32
    assert write_lookup([frame])[:2] == bytes([5, 0xC0])
