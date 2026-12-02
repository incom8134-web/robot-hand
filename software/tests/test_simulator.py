import pytest

from robothand.devices import SimulatedHand
from robothand.models import GESTURES


def run(hand, seconds):
    for _ in range(int(seconds / 0.05)):
        hand.update(0.05)


def test_follows_target():
    h = SimulatedHand(seed=1)
    h.set_targets(GESTURES["rock"])
    run(h, 6)
    assert all(f.act > 0.8 for f in h.state.fingers)


def test_torque_off_relaxes():
    h = SimulatedHand(seed=1)
    h.set_targets(GESTURES["rock"])
    run(h, 6)
    h.set_torque(False)
    run(h, 8)
    assert all(f.act < 0.2 for f in h.state.fingers)


def test_disconnected_goes_idle():
    h = SimulatedHand(connected=False, seed=1)
    h.set_targets(GESTURES["rock"])
    run(h, 3)
    assert all(f.act == 0 and f.load == 0 for f in h.state.fingers)


def test_rejects_wrong_length():
    with pytest.raises(ValueError):
        SimulatedHand().set_targets([0, 0, 0])


def test_values_stay_in_range():
    h = SimulatedHand(seed=2)
    h.set_targets([5, -3, 0.5, 2, -1])
    run(h, 10)
    for f in h.state.fingers:
        assert 0 <= f.act <= 1 and 0 <= f.cmd <= 1
