import math
from games.pointer import Pointer


def test_pointer_rejects_single_jump_and_limits_speed():
    p = Pointer()
    p.observe((100, 100), "a", 1)
    p.observe((700, 100), "a", 1.03)
    assert p.advance(.016, .55) == (100, 100)
    p.observe((710, 100), "a", 1.06)
    moved = p.advance(.016, .55)
    assert 0 < math.dist(moved, (100,100)) <= 2400*.016 + .001


def test_pointer_dead_zone():
    p = Pointer()
    p.observe((100, 100), "a", 1)
    p.observe((102, 101), "a", 1.03)
    assert p.advance(.016, .55) == (100, 100)
