"""Demo tracking: steps through the gesture presets, like a person moving a hand.

Used when no camera is configured. It makes the panel move so the layout can be
checked, and nothing more.
"""
from __future__ import annotations

import time

from ..models import GESTURES
from .base import TargetSource

CYCLE = ("open", "rock", "scissors", "paper")
PERIOD_S = 2.75
OFFSETS_S = {"right": 1.25, "left": 0.0}   # keeps two hands from moving in lock step


class DemoTracker(TargetSource):
    mode = "demo"

    def __init__(self, clock=time.monotonic) -> None:
        self._clock = clock
        self._t0 = clock()

    def targets(self, hand: str) -> list[float] | None:
        t = self._clock() - self._t0 + OFFSETS_S.get(hand, 0.0)
        name = CYCLE[int(t // PERIOD_S) % len(CYCLE)]
        return list(GESTURES[name])
