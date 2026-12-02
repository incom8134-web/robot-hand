import pytest

from robothand.controller import CommandError, Controller
from robothand.devices import SimulatedHand
from robothand.vision import DemoTracker


class FixedSource(DemoTracker):
    def __init__(self, values):
        super().__init__()
        self.values = values

    def targets(self, hand):
        return self.values.get(hand)


def make(values=None):
    devs = {"left": SimulatedHand(connected=False, seed=1), "right": SimulatedHand(connected=True, seed=1)}
    return Controller(devs, FixedSource(values or {}))


def settle(c, seconds=6):
    for _ in range(int(seconds / 0.05)):
        c.tick(0.05)


def test_tracking_drives_connected_hand_only():
    c = make({"left": [1] * 5, "right": [1] * 5})
    settle(c)
    snap = c.snapshot()["hands"]
    assert snap["right"]["fingers"][1]["act"] > 0.8
    assert snap["left"]["fingers"][1]["act"] == 0


def test_gesture_turns_tracking_off_and_skips_disconnected():
    c = make()
    c.apply({"type": "gesture", "name": "rock"})
    assert c.channels["right"].tracking is False
    assert c.channels["left"].tracking is True      # untouched: not connected
    settle(c)
    assert c.snapshot()["hands"]["right"]["fingers"][2]["act"] > 0.8


def test_stop_releases_torque_and_sets_fault():
    c = make()
    c.apply({"type": "stop"})
    snap = c.snapshot()
    assert snap["hands"]["right"]["torque"] is False
    assert snap["system"]["fault"] == "user_stop"


def test_zero_clears_fault_and_opens():
    c = make()
    c.apply({"type": "gesture", "name": "rock"})
    settle(c)
    c.apply({"type": "stop"})
    c.apply({"type": "zero"})
    snap = c.snapshot()
    assert snap["system"]["fault"] is None
    assert all(f["act"] == 0 for f in snap["hands"]["right"]["fingers"])


def test_bad_commands_raise():
    c = make()
    for bad in ({"type": "nope"}, {"type": "gesture", "name": "wave"}, {"type": "torque", "hand": "tail", "on": True}):
        with pytest.raises(CommandError):
            c.apply(bad)


def test_unknown_hand_name_rejected_at_construction():
    with pytest.raises(ValueError):
        Controller({"middle": SimulatedHand()}, DemoTracker())


def test_serial_device_refuses_cleanly():
    from robothand.devices import SerialHand
    c = Controller({"right": SerialHand("COM3")}, DemoTracker())
    with pytest.raises(CommandError):
        c.apply({"type": "connect", "hand": "right", "on": True})
