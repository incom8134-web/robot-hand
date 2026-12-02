"""Runtime settings. Everything has a safe default for a first run in demo mode."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


@dataclass(frozen=True)
class Settings:
    host: str = "127.0.0.1"          # this computer only; never 0.0.0.0 without a reason
    port: int = 8000
    control_hz: float = 50.0         # control loop rate
    broadcast_hz: float = 25.0       # how often the panel receives a state message
    camera_index: int | None = None  # None = demo tracking, no camera
    camera_backend: str | None = None  # None = OpenCV default; 'dshow' or 'msmf' on Windows
    hand_model: Path = ROOT / "models" / "hand_landmarker.task"
    frontend_dir: Path = ROOT / "frontend"
    # Hands that start connected in demo mode. The physical robot is a right hand.
    demo_connected: tuple[str, ...] = ("right",)
