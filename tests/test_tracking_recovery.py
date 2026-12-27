from core.events import Frame, Hand
from games.gravity import Gravity
from tools.make_replay import make_hand


def hand(name, x):
    return Hand(name, tuple(map(tuple, make_hand(x, .5))), 1)


def test_short_gap_preserves_cursor_and_long_gap_releases_core():
    game = Gravity()
    game.frame(Frame(1, (hand("a", .5),)))
    position = game.pointer
    game.held = 0
    game.frame(Frame(1.08, ()))
    assert game.pointer == position and game.held == 0
    game.frame(Frame(1.2, ()))
    assert game.pointer is None and game.held is None
    assert game.objects[0]["vx"] == game.objects[0]["vy"] == 0


def test_active_hand_survives_detection_order_changes():
    game = Gravity()
    a, b = hand("a", .4), hand("b", .6)
    game.frame(Frame(1, (a, b)))
    game.frame(Frame(1.03, (b, a)))
    assert game.pointer_hand == "a"
    game.held = 0
    game.frame(Frame(1.06, (b,)))
    assert game.pointer_hand == "b" and game.held is None
