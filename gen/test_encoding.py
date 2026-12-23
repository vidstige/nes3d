import numpy as np
import cluster
import dedup
from tiles import assemble, cells

LUMINANCE = np.array([1.0, 0.25, 0.5, 0.75])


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


def test_cluster_is_lossless_when_tiles_fit_budget():
    fs = blocky_frames(4)
    assert all((a == b).all()
               for a, b in zip(decoded(cluster.encode(fs, 12, LUMINANCE)), fs))


def test_cluster_fits_budget():
    tiles, placements = cluster.encode(random_frames(4), 40, LUMINANCE)
    assert len(tiles) == 40
    assert max(p.tile for f in placements for p in f) < 40


def test_lloyd_error_never_increases():
    tiles, placements = dedup.encode(random_frames(4, levels=2))
    weights = np.bincount([p.tile for f in placements for p in f]) * 1.0
    rng = np.random.default_rng(0)
    *_, errors = cluster.lloyd(tiles, weights, 20, LUMINANCE, 30, rng)
    assert all(b <= a + 1e-9 for a, b in zip(errors, errors[1:]))
    assert errors[-1] < errors[0]


def test_cluster_placements_reproduce_reported_error():
    fs = random_frames(3, levels=2)
    tiles, placements = dedup.encode(fs)
    weights = np.bincount([p.tile for f in placements for p in f]) * 1.0
    rng = np.random.default_rng(1)
    dictionary, a, errors = cluster.lloyd(tiles, weights, 16, LUMINANCE, 30, rng)
    shown = decoded((dictionary,
                     [[cluster.compose(p, a) for p in f] for f in placements]))
    total = sum(((LUMINANCE[s] - LUMINANCE[f]) ** 2).sum()
                for s, f in zip(shown, fs))
    assert np.isclose(total, errors[-1])
