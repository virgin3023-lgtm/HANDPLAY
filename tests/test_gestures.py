from core.events import Frame, Hand, Kind
from vision.gestures import GestureEngine
from tools.make_replay import make_hand


def frame(t, x=.5, y=.5, pinch=False):
    return Frame(t, (Hand("Right", tuple(map(tuple, make_hand(x,y,pinch))), .99),))


def kinds(events):
    return [e.kind for e in events]


def test_detection_pose_pinch_and_loss():
    engine = GestureEngine()
    assert kinds(engine.process(frame(1))) == [Kind.HAND_DETECTED, Kind.HAND_OPEN]
    assert Kind.PINCH in kinds(engine.process(frame(1.05, pinch=True)))
    assert Kind.PINCH not in kinds(engine.process(frame(1.1, pinch=True)))
    assert Kind.HAND_OPEN in kinds(engine.process(frame(1.15)))
    assert not engine.process(Frame(1.3, ()))
    assert kinds(engine.process(Frame(1.6, ()))) == [Kind.HAND_LOST]
    assert Kind.HAND_DETECTED in kinds(engine.process(frame(1.7)))


def test_motion_direction_and_cooldown():
    engine = GestureEngine(smoothing=0)
    events = []
    for i in range(8):
        events += engine.process(frame(1+i*.04, x=.25+i*.045))
    assert Kind.MOVE_RIGHT in kinds(events)
    assert Kind.SWIPE_RIGHT in kinds(events)
    assert kinds(events).count(Kind.SWIPE_RIGHT) == 1
    assert all(0 <= e.confidence <= 1 for e in events)


def test_filter_and_jump_rejection():
    engine = GestureEngine(smoothing=.7)
    engine.process(frame(1, .2))
    engine.process(frame(1.03, .9))
    assert engine.tracks["Right"].x < .3
    assert engine.rejections == 1


def test_smoothing_applies_to_ordinary_motion():
    engine = GestureEngine(smoothing=.7)
    engine.process(frame(1, .4))
    engine.process(frame(1 + 1/30, .5))
    assert .4 < engine.tracks["Right"].x < .5
    assert engine.rejections == 0


def test_multiple_hands_independent():
    a = frame(1).hands[0]
    b = Hand("Left", a.points, .9)
    events = GestureEngine().process(Frame(1, (a,b)))
    assert kinds(events).count(Kind.HAND_DETECTED) == 2
