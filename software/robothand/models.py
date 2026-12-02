"""Shared vocabulary: the five fingers, the gesture presets and the state objects.

One finger value is a *curl* from 0.0 (fully open) to 1.0 (fully closed). The same
number is used for the command sent to a servo and for the position read back, so
the panel can draw them on one scale. Mapping curl to servo ticks belongs to the
device that talks to real hardware, not here.
"""
from __future__ import annotations

from dataclasses import dataclass, field

FINGER_NAMES = ("thumb", "index", "middle", "ring", "pinky")
# Feetech STS3215 bus IDs, in the same order as FINGER_NAMES (see electronics/version_2).
SERVO_IDS = (1, 2, 3, 4, 5)

GESTURES: dict[str, tuple[float, ...]] = {
    "open": (0.00, 0.00, 0.00, 0.00, 0.00),
    "paper": (0.06, 0.04, 0.04, 0.04, 0.06),
    "rock": (0.86, 0.96, 0.96, 0.96, 0.96),
    "scissors": (0.92, 0.04, 0.04, 0.96, 0.96),
}

HAND_NAMES = ("left", "right")


def clamp01(x: float) -> float:
    return 0.0 if x < 0.0 else 1.0 if x > 1.0 else x


@dataclass
class FingerState:
    cmd: float = 0.0     # commanded curl, 0..1
    act: float = 0.0     # measured curl, 0..1
    load: float = 0.0    # servo current in amperes
    temp: float = 33.0   # servo temperature in degrees C

    def to_dict(self) -> dict:
        return {
            "cmd": round(self.cmd, 4),
            "act": round(self.act, 4),
            "load": round(self.load, 3),
            "temp": round(self.temp, 2),
        }


@dataclass
class HandState:
    connected: bool = False
    torque: bool = True
    fingers: list[FingerState] = field(
        default_factory=lambda: [FingerState() for _ in FINGER_NAMES]
    )

    def to_dict(self) -> dict:
        return {
            "connected": self.connected,
            "torque": self.torque,
            "fingers": [f.to_dict() for f in self.fingers],
        }
