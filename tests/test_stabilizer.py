from core.events import Hand
from tools.make_replay import make_hand
from vision.stabilizer import HandStabilizer


def hand(x, name):
    return Hand(name, tuple(map(tuple, make_hand(x,.5))), .9)


def test_brief_loss_and_handedness_flip():
    tracker = HandStabilizer()
    first = tracker.update([hand(.4, "Left")], 1)[0]
    assert tracker.update([], 1.1)[0].identity == first.identity
    assert tracker.update([hand(.43, "Right")], 1.15)[0].identity == first.identity
    assert not tracker.update([], 1.6)


def test_two_hands_keep_identity_when_order_changes():
    tracker = HandStabilizer()
    a,b = tracker.update([hand(.25,"L"), hand(.75,"R")], 1)
    result = tracker.update([hand(.74,"L"), hand(.26,"R")], 1.03)
    assert result[0].identity == a.identity
    assert result[1].identity == b.identity
