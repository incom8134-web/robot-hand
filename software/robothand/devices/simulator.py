"""A made-up hand for developing the panel without hardware.

The behaviour (commanded value eases toward the target, measured value chases the
command, load and temperature follow) is invented for demonstration. It is not a
model of the STS3215 servo and must not be used to judge real limits.
"""
from __future__ import annotations

import random
from typing import Sequence

from ..models import FINGER_NAMES, HandState, clamp01
from .base import HandDevice

STEP = 0.05  # the constants below were tuned for 50 ms steps


class SimulatedHand(HandDevice):
    simulated = True

    def __init__(self, connected: bool = True, seed: int | None = None) -> None:
        self._rng = random.Random(seed)
        self._state = HandState(connected=connected, torque=True)
        for f in self._state.fingers:
            f.temp = 33.0 + self._rng.random() * 2.0
        self._target = [0.0] * len(FINGER_NAMES)

    @property
    def connected(self) -> bool:
        return self._state.connected

    @property
    def state(self) -> HandState:
        return self._state

    def connect(self) -> None:
        self._state.connected = True

    def disconnect(self) -> None:
        self._state.connected = False

    def set_targets(self, curl: Sequence[float]) -> None:
        if len(curl) != len(FINGER_NAMES):
            raise ValueError(f"expected {len(FINGER_NAMES)} values, got {len(curl)}")
        self._target = [clamp01(float(v)) for v in curl]

    def set_torque(self, on: bool) -> None:
        self._state.torque = on

    def reset(self) -> None:
        """Snap everything back to open, as a calibration would."""
        self._target = [0.0] * len(FINGER_NAMES)
        for f in self._state.fingers:
            f.cmd = f.act = 0.0

    def update(self, dt: float) -> HandState:
        steps = max(1, round(dt / STEP))
        for _ in range(steps):
            self._step()
        return self._state

    def _step(self) -> None:
        st, rnd = self._state, self._rng.random
        for f, target in zip(st.fingers, self._target):
            if not st.connected:
                f.cmd += (0 - f.cmd) * 0.08
                f.act += (0 - f.act) * 0.06
                f.load = 0.0
                f.temp = max(31.0, f.temp - 0.03)
                continue
            f.cmd += (target - f.cmd) * 0.10
            if st.torque:
                err = f.cmd - f.act
                f.act = clamp01(f.act + err * 0.16 + (rnd() - 0.5) * 0.004)
                f.load = abs(err) * 4.2 + f.act * 0.45 + 0.05 + rnd() * 0.04
            else:
                f.act += (0 - f.act) * 0.05
                f.load = 0.01 + rnd() * 0.01
            f.temp = max(31.0, f.temp + f.load * 0.055 - (f.temp - 32.0) * 0.004)
