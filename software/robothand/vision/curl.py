"""Turn 21 hand landmarks into five finger curl values (0 = open, 1 = closed).

Landmark order is MediaPipe's: 0 wrist; thumb 1-4; index 5-8; middle 9-12; ring 13-16;
pinky 17-20, each finger listed from knuckle to tip. Works on any (x, y, z) points, so
it is unit-tested with synthetic hands and does not need a camera.

The scale constants are first guesses. Tune them if a closed fist does not read near 1
or an open hand near 0, and before the numbers are trusted to drive real servos.
"""
from __future__ import annotations

import math
from typing import Sequence

from ..models import clamp01

Point = Sequence[float]

_FINGER_BASES = (5, 9, 13, 17)          # index, middle, ring, pinky knuckles
FULL_FIST_BEND = math.radians(250)      # summed bend of knuckle + two joints in a fist
THUMB_FULL_BEND = math.radians(95)      # summed bend of the thumb's two joints


def _sub(a: Point, b: Point) -> tuple[float, float, float]:
    return (a[0] - b[0], a[1] - b[1], (a[2] if len(a) > 2 else 0.0) - (b[2] if len(b) > 2 else 0.0))


def _bend(a: Point, b: Point, c: Point) -> float:
    """Angle in radians between direction a->b and b->c. 0 = straight on."""
    u, v = _sub(b, a), _sub(c, b)
    nu = math.sqrt(sum(x * x for x in u))
    nv = math.sqrt(sum(x * x for x in v))
    if nu < 1e-9 or nv < 1e-9:
        return 0.0
    cos = sum(x * y for x, y in zip(u, v)) / (nu * nv)
    return math.acos(max(-1.0, min(1.0, cos)))


def finger_curl(lm: Sequence[Point], base: int) -> float:
    wrist, mcp, pip, dip, tip = lm[0], lm[base], lm[base + 1], lm[base + 2], lm[base + 3]
    total = _bend(wrist, mcp, pip) + _bend(mcp, pip, dip) + _bend(pip, dip, tip)
    return clamp01(total / FULL_FIST_BEND)


def thumb_curl(lm: Sequence[Point]) -> float:
    total = _bend(lm[1], lm[2], lm[3]) + _bend(lm[2], lm[3], lm[4])
    return clamp01(total / THUMB_FULL_BEND)


def hand_curl(lm: Sequence[Point]) -> list[float]:
    """Five curl values in finger order: thumb, index, middle, ring, pinky."""
    if len(lm) != 21:
        raise ValueError(f"expected 21 landmarks, got {len(lm)}")
    return [thumb_curl(lm)] + [finger_curl(lm, b) for b in _FINGER_BASES]
