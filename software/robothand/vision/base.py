"""A source of finger targets for the hands: a camera, or a demo."""
from __future__ import annotations

from abc import ABC, abstractmethod


class TargetSource(ABC):
    mode: str = "demo"

    def start(self) -> None: ...
    def stop(self) -> None: ...

    @abstractmethod
    def targets(self, hand: str) -> list[float] | None:
        """Latest curl values (0..1, five fingers) for 'left' or 'right', or None
        when that hand is not currently seen."""

    def status(self) -> dict:
        return {"mode": self.mode}

    def latency_ms(self) -> float | None:
        return None

    def jpeg(self) -> bytes | None:
        """Latest camera frame as JPEG, or None when there is no video."""
        return None
