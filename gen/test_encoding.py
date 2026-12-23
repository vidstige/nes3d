import numpy as np
import dedup
from tiles import assemble, cells


def random_frames(n: int, seed: int = 0, levels: int = 4):
    rng = np.random.default_rng(seed)
    return [rng.integers(0, levels, (64, 64)).astype(np.uint8)
            for _ in range(n)]


def blocky_frames(n: int, seed: int = 0):
    """Frames made of a few distinct tiles, flipped at random."""
    rng = np.random.default_rng(seed)
    pool = rng.integers(0, 4, (12, 16, 8)).astype(np.uint8)
    def frame():
        picks = [pool[rng.integers(12)][::rng.choice([-1, 1]),
                                        ::rng.choice([-1, 1])]
                 for _ in range(32)]
        return np.vstack([np.hstack(picks[r * 8:r * 8 + 8])
                          for r in range(4)])
    return [frame() for _ in range(n)]


def decoded(encoding):
    tiles, placements = encoding
    return [assemble(tiles, p) for p in placements]


def test_cells_and_assemble_round_trip():
    f = random_frames(1)[0]
    tiles = cells(f)
    placements = [dedup.Placement(i, False, False) for i in range(32)]
    assert (assemble(tiles, placements) == f).all()


def test_flipped_copies_share_one_tile():
    tiles, _ = dedup.encode(blocky_frames(4))
    assert len(tiles) <= 12


def test_lossless_encoding_reproduces_frames():
    fs = blocky_frames(4) + random_frames(2)
    assert all((a == b).all() for a, b in zip(decoded(dedup.encode(fs)), fs))
