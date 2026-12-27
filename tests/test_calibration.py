from core.events import Frame, Hand
from vision.calibration import ControlMapper
from tools.make_replay import make_hand


def test_calibration_centers_and_reaches_edges():
    mapper = ControlMapper()
    mapper.begin()
    hand = Hand("a", tuple(map(tuple, make_hand(.57,.48))), 1)
    for i in range(12):
        mapper.observe(Frame(i*.08, (hand,)))
    assert mapper.ready and not mapper.collecting
    assert mapper.map(*mapper.center) == (.5,.5)
    x,y = mapper.center
    a,b = mapper.map(x+1,y+1)
    assert a == b == 1
