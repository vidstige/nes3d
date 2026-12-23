import numpy as np
from shades import dither, quantize

T = np.array([0.4, 0.7])


def flat(shade: float) -> np.ndarray:
    return np.full((8, 8), shade)


def test_dither_matches_quantize_away_from_thresholds():
    for s in (0.0, 0.2, 0.55, 0.9):
        assert (dither(flat(s), T, 0.1) == quantize(flat(s), T)).all()


def test_dither_mixes_levels_evenly_at_a_threshold():
    assert np.mean(dither(flat(0.4), T, 0.1) == 2) == 0.5


def test_dither_shifts_toward_the_upper_level_past_a_threshold():
    assert np.mean(dither(flat(0.42), T, 0.1) == 2) == 0.75
