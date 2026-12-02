import math

import pytest

from robothand.vision.curl import hand_curl


def make_hand(curl: float):
    """A synthetic hand in the image plane. curl 0 = flat, 1 = fist (each joint bent)."""
    lm = [[0.0, 0.0, 0.0] for _ in range(21)]
    lm[0] = [0.0, 0.0, 0.0]
    # fingers: knuckles side by side, unit-length segments that bend in the image plane
    bends = [math.radians(80 * curl), math.radians(100 * curl), math.radians(70 * curl)]
    for fi, base in enumerate((5, 9, 13, 17)):
        x = (fi - 1.5) * 0.4
        pos = (x, 3.0)
        lm[base] = [pos[0], pos[1], 0.0]
        ang = math.pi / 2                       # pointing +y
        for k in range(1, 4):
            ang -= bends[k - 1]
            pos = (pos[0] + math.cos(ang), pos[1] + math.sin(ang))
            lm[base + k] = [pos[0], pos[1], 0.0]
    # thumb
    pos, ang = (-1.5, 0.5), math.radians(60)
    lm[1] = [*pos, 0.0]
    tb = [math.radians(50 * curl), math.radians(45 * curl)]
    for k in range(2, 5):
        pos = (pos[0] + math.cos(ang), pos[1] + math.sin(ang))
        lm[k] = [*pos, 0.0]
        if k - 2 < len(tb):
            ang += tb[k - 2]
    return lm


def test_open_hand_is_near_zero():
    assert all(v < 0.05 for v in hand_curl(make_hand(0.0)))


def test_fist_is_near_one():
    assert all(v > 0.9 for v in hand_curl(make_hand(1.0)))


def test_monotonic_in_between():
    steps = [hand_curl(make_hand(c / 10)) for c in range(11)]
    for finger in range(5):
        series = [s[finger] for s in steps]
        assert series == sorted(series)


def test_wrong_landmark_count():
    with pytest.raises(ValueError):
        hand_curl([(0, 0, 0)] * 20)
