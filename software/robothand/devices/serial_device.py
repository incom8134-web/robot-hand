"""The real hand over USB serial. NOT IMPLEMENTED.

Why this is a stub: the message format between the PC and the board is not decided yet.
It belongs to the firmware work in ``firmware/`` and has to be agreed there first. The
bring-up sketch only offers a text console (``scan``, ``read 1``, ``arm``, ``jog 1 100``),
which is meant for a person at a serial monitor, not for a control loop at 50 Hz.

What this class has to do once the protocol exists:
  * open the port (CH340C USB serial) with pyserial and keep it open
  * convert curl 0..1 to servo position ticks per finger, using the measured travel of
    each joint (see the open caveats in the README: those limits are not measured yet)
  * send one synchronized write for all five servos per control step
  * read back position, temperature and current for each servo ID 1..5
  * on any read error or timeout, report ``connected = False`` and stop commanding
"""
from __future__ import annotations

from typing import Sequence

from ..models import HandState
from .base import HandDevice


class SerialHand(HandDevice):
    simulated = False

    def __init__(self, port: str, baud: int = 115200) -> None:
        self.port, self.baud = port, baud

    @property
    def connected(self) -> bool:
        return False

    @property
    def state(self) -> HandState:
        return HandState(connected=False)

    def connect(self) -> None:
        raise NotImplementedError("The PC-to-board protocol is not defined yet. See firmware/README.md.")

    def disconnect(self) -> None:
        pass

    def set_targets(self, curl: Sequence[float]) -> None:
        raise NotImplementedError

    def set_torque(self, on: bool) -> None:
        raise NotImplementedError

    def update(self, dt: float) -> HandState:
        raise NotImplementedError
