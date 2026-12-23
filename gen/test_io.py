import numpy as np
from chr_io import SLOTS, sprite_budget, tile_number, write_chr
from lookup_io import attributes, write_lookup
from nametable import Nametable
from nametable_io import write_nametable
from tiles import Placement


def tile(value: int) -> np.ndarray:
    t = np.zeros((16, 8), np.uint8)
    t[0, 0] = value
    return t


def blank(n: int):
    return [np.zeros((16, 8), np.uint8)] * n


def test_top_left_pixel_sets_high_bit_of_each_plane():
    first, _ = write_chr([tile(3)], [])
    assert first[0] == 0x80 and first[8] == 0x80
    assert not any(first[1:8]) and not any(first[9:])


def test_tile_halves_are_consecutive_8x8_tiles():
    t = np.zeros((16, 8), np.uint8)
    t[8, 0] = 1
    first, _ = write_chr([t], [])
    assert first[16] == 0x80 and not any(first[:16])


def test_sprites_fill_first_table_before_second():
    first, second = write_chr(blank(128) + [tile(1)], [])
    assert not any(first) and second[0] == 0x80
    assert tile_number(127) == 254 and tile_number(128) == 1


def test_background_tiles_end_second_table():
    bg = [np.full((8, 8), 1, np.uint8)]
    _, second = write_chr(blank(130), bg)
    assert len(second) == 16 * SLOTS
    assert second[-16:-8] == bytes([0xFF] * 8)


def test_sprite_budget_leaves_room_for_background():
    assert sprite_budget(0) == 256
    assert sprite_budget(57) == 128 + 99


def test_vertical_flip_is_bit_7_and_horizontal_bit_6():
    assert attributes(Placement(0, False, True)) == 0x80
    assert attributes(Placement(0, True, False)) == 0x40


def test_lookup_interleaves_tile_number_and_attributes():
    frame = [Placement(130, True, True)] * 32
    assert write_lookup([frame])[:2] == bytes([tile_number(130), 0xC0])


def test_attribute_byte_packs_blocks_from_top_left():
    palettes = np.zeros((15, 16), np.uint8)
    palettes[:2, :2] = [[0, 1], [2, 3]]
    nt = Nametable([], np.zeros((30, 32), int), palettes, [])
    data = write_nametable(nt, base=200)
    assert data[0] == 200 and len(data) == 1024
    assert data[960] == 0b11100100
