"""The controller: owns the hands, runs the control loop, applies panel commands.

All state lives here. The web server only forwards commands in and state out, so the
same controller could later be driven from somewhere other than a browser.
"""
from __future__ import annotations

import asyncio
import logging
import time
from dataclasses import dataclass, field

from .devices.base import HandDevice
from .models import FINGER_NAMES, GESTURES, HAND_NAMES, SERVO_IDS, clamp01
from .vision.base import TargetSource

log = logging.getLogger(__name__)

SUPPLY_VOLTS = 12.0
SUPPLY_DROP_PER_AMP = 0.05   # simulated sag; only meaningful for simulated hands


class CommandError(ValueError):
    """A command from the panel that cannot be carried out. The message is shown to the developer."""


@dataclass
class Channel:
    device: HandDevice
    tracking: bool = True
    target: list[float] = field(default_factory=lambda: [0.0] * len(FINGER_NAMES))


class Controller:
    def __init__(self, devices: dict[str, HandDevice], source: TargetSource, control_hz: float = 50.0) -> None:
        unknown = set(devices) - set(HAND_NAMES)
        if unknown:
            raise ValueError(f"unknown hand names: {sorted(unknown)}")
        self.channels = {name: Channel(dev) for name, dev in devices.items()}
        self.source = source
        self.control_hz = control_hz
        self.fault: str | None = None        # short code, translated by the panel
        self._last = time.monotonic()

    # -- commands (called from the web layer) ------------------------------
    def _channel(self, hand: str) -> Channel:
        try:
            return self.channels[hand]
        except KeyError:
            raise CommandError(f"no such hand: {hand!r}") from None

    def apply(self, msg: dict) -> None:
        kind = msg.get("type")
        if kind == "gesture":
            self.gesture(str(msg.get("name")))
        elif kind == "tracking":
            self.set_tracking(str(msg.get("hand")), bool(msg.get("on")))
        elif kind == "torque":
            self.set_torque(str(msg.get("hand")), bool(msg.get("on")))
        elif kind == "connect":
            self.set_connected(str(msg.get("hand")), bool(msg.get("on")))
        elif kind == "zero":
            self.zero()
        elif kind == "stop":
            self.stop_all()
        else:
            raise CommandError(f"unknown command type: {kind!r}")

    def gesture(self, name: str) -> None:
        if name not in GESTURES:
            raise CommandError(f"unknown gesture: {name!r}")
        for ch in self.channels.values():
            if ch.device.connected:
                ch.tracking = False
                ch.target = list(GESTURES[name])

    def set_tracking(self, hand: str, on: bool) -> None:
        self._channel(hand).tracking = on

    def set_torque(self, hand: str, on: bool) -> None:
        self._channel(hand).device.set_torque(on)

    def set_connected(self, hand: str, on: bool) -> None:
        dev = self._channel(hand).device
        try:
            dev.connect() if on else dev.disconnect()
        except NotImplementedError as exc:
            raise CommandError(str(exc)) from exc

    def zero(self) -> None:
        for ch in self.channels.values():
            if ch.device.connected:
                ch.tracking = False
                ch.target = [0.0] * len(FINGER_NAMES)
                reset = getattr(ch.device, "reset", None)
                if reset:
                    reset()
        self.fault = None

    def stop_all(self) -> None:
        for ch in self.channels.values():
            ch.tracking = False
            ch.device.set_torque(False)
        self.fault = "user_stop"

    # -- control loop -------------------------------------------------------
    def tick(self, dt: float | None = None) -> None:
        now = time.monotonic()
        dt = (now - self._last) if dt is None else dt
        self._last = now
        for name, ch in self.channels.items():
            if ch.tracking and ch.device.connected:
                seen = self.source.targets(name)
                if seen is not None:
                    ch.target = [clamp01(v) for v in seen]
            ch.device.set_targets(ch.target)
            ch.device.update(dt)

    async def run(self, on_tick=None) -> None:
        period = 1.0 / self.control_hz
        nxt = time.monotonic()
        while True:
            try:
                self.tick()
                if on_tick:
                    await on_tick()
            except Exception:                 # a bad tick must not kill the loop
                log.exception("control tick failed")
            nxt += period
            await asyncio.sleep(max(0.0, nxt - time.monotonic()))

    # -- state out ----------------------------------------------------------
    def hello(self) -> dict:
        return {
            "type": "hello",
            "fingers": list(FINGER_NAMES),
            "servo_ids": list(SERVO_IDS),
            "hands": list(self.channels),
            "gestures": list(GESTURES),
            "control_hz": self.control_hz,
            "mode": self.source.mode,
            "simulated": any(c.device.simulated for c in self.channels.values()),
        }

    def snapshot(self) -> dict:
        hands, amps = {}, 0.0
        for name, ch in self.channels.items():
            st = ch.device.state
            d = st.to_dict()
            d["tracking"] = ch.tracking
            hands[name] = d
            amps += sum(f.load for f in st.fingers)
        return {
            "type": "state",
            "hands": hands,
            "system": {
                "volts": round(SUPPLY_VOLTS - amps * SUPPLY_DROP_PER_AMP, 2),
                "amps": round(amps, 3),
                "fault": self.fault,
                "latency_ms": self.source.latency_ms(),
            },
        }
