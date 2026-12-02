"""What the controller needs from a hand, whether simulated or real."""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Sequence

from ..models import HandState


class HandDevice(ABC):
    """One robot hand: five servos reached through one connection."""

    #: True if the numbers are invented. The panel shows a visible notice for these.
    simulated: bool = False

    @property
    @abstractmethod
    def connected(self) -> bool: ...

    @property
    @abstractmethod
    def state(self) -> HandState:
        """The most recent state, without advancing or polling the device."""

    @abstractmethod
    def connect(self) -> None: ...

    @abstractmethod
    def disconnect(self) -> None: ...

    @abstractmethod
    def set_targets(self, curl: Sequence[float]) -> None:
        """Command all five fingers. Values are curl 0..1 in finger order."""

    @abstractmethod
    def set_torque(self, on: bool) -> None:
        """Turn servo torque on or off. Off lets the fingers go slack."""

    @abstractmethod
    def update(self, dt: float) -> HandState:
        """Advance or poll the device by dt seconds and return the latest state."""
